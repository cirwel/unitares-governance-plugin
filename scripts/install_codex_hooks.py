#!/usr/bin/env python3
"""Install, slim, verify, or remove UNITARES Codex user hooks in ~/.codex/hooks.json.

Codex executes command hooks synchronously. Outside adopters who want UNITARES
session continuity without high-frequency per-tool/per-prompt synchronous hooks
can install the ``thin`` profile (default), or choose ``full`` (complete
``hooks/codex-hooks.json``) or ``off`` (remove all UNITARES-managed entries
while preserving non-UNITARES user hooks).

Important: run EITHER the Codex marketplace plugin hooks OR user-level
``~/.codex/hooks.json``, not both simultaneously, or hooks will fire twice.

Profiles:
  * ``thin`` (default): Drops high-tax synchronous ``post-activity`` (on ``.*``)
    and ``watcher-context`` (on ``SessionStart`` / ``UserPromptSubmit``) while
    preserving session continuity, governance call injection, edit leases, and
    turn-end Stop summaries.
  * ``full``: Installs every handler from ``hooks/codex-hooks.json``.
  * ``off``: Removes all UNITARES-managed Codex hook entries from the target
    file, leaving unrelated user hooks intact.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shlex
import stat
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

try:
    import fcntl
except ImportError:  # pragma: no cover - native Windows
    fcntl = None  # type: ignore[assignment]

PROFILES = ("thin", "full", "off")
THIN_EXCLUDED_SUBCOMMANDS = frozenset({"post-activity", "watcher-context"})
MANAGED_ENV_MARKER = "UNITARES_HOOK_MANAGED=1"


def _codex_home() -> Path:
    raw = os.environ.get("CODEX_HOME", "").strip()
    return Path(raw).expanduser() if raw else Path.home() / ".codex"


def _default_target() -> Path:
    return _codex_home() / "hooks.json"


def _file_leases_required() -> bool:
    return os.environ.get("UNITARES_FILE_LEASES_REQUIRED", "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }

_EXEC_TAIL_RE = re.compile(
    r"(?:run-hook\.cmd|\$_unitares_runner)[\"']?\s+([a-z0-9-]+(?:\s+.*)?--host\s+codex(?:\s+.*)?)$"
)
_SUBCMD_RE = re.compile(r"^([a-z0-9-]+)\b")


def _known_unitares_subcommands(plugin_root: Path) -> frozenset[str]:
    manifest_path = plugin_root / "hooks" / "codex-hooks.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    raw_hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(raw_hooks, dict):
        return frozenset()
    found: set[str] = set()
    for groups in raw_hooks.values():
        if not isinstance(groups, list):
            continue
        for group in groups:
            if not isinstance(group, dict):
                continue
            for handler in group.get("hooks") or []:
                if not isinstance(handler, dict):
                    continue
                cmd = handler.get("command")
                if isinstance(cmd, str):
                    tail = _extract_exec_tail(cmd)
                    if tail:
                        m = _SUBCMD_RE.match(tail)
                        if m:
                            found.add(m.group(1))
    return frozenset(found)


def _extract_exec_tail(command: str) -> str | None:
    match = _EXEC_TAIL_RE.search(command.strip())
    return match.group(1).strip() if match else None


def _runner_is_unitares_checkout(runner_path: Path, *, plugin_root: Path) -> bool:
    """Verify an absolute ``runner_path`` is this checkout's runner or another real UNITARES run-hook.cmd."""
    if not runner_path.is_absolute():
        return False
    expected_runner = (plugin_root.resolve() / "hooks" / "run-hook.cmd")
    try:
        resolved = runner_path.resolve()
    except OSError:
        resolved = runner_path
    if resolved == expected_runner:
        return True
    if runner_path.name != "run-hook.cmd":
        return False
    try:
        if not resolved.is_file():
            return False
        head = resolved.read_text(encoding="utf-8", errors="ignore")[:8192]
    except OSError:
        return False
    return "UNITARES_ORCHESTRATED_OWNER_PID" in head or "UNITARES_CODEX_ENTRY_SERVER" in head


def _is_legacy_marketplace_template(command: str) -> bool:
    """Recognize the bundled hooks/codex-hooks.json marketplace fallback template."""
    return (
        command.lstrip().startswith('_unitares_runner=')
        and '/usr/bin/grep -q UNITARES_' in command
        and 'hooks/run-hook.cmd' in command
    )


def _extract_pinned_unix_runner(command: str) -> tuple[Path, str] | None:
    """Parse ``exec <runner> <subcmd> ... --host codex`` and return ``(runner_path, subcmd)``."""
    try:
        tokens = shlex.split(command)
    except ValueError:
        return None
    if len(tokens) < 4 or tokens[0] != "exec":
        return None
    runner = Path(tokens[1])
    subcmd = tokens[2]
    has_codex_host = any(
        tokens[i] == "--host" and i + 1 < len(tokens) and tokens[i + 1] == "codex"
        for i in range(3, len(tokens))
    )
    if not has_codex_host:
        return None
    return runner, subcmd


def _extract_pinned_windows_runner(command: str) -> tuple[Path, str] | None:
    """Parse ``"<path>\\hooks\\run-hook.cmd" <subcmd> ... --host codex``."""
    m = re.match(
        r'^\s*"([^"]+\\hooks\\run-hook\.cmd)"\s+([a-z0-9-]+)\b.*--host\s+codex(?:\s|$)',
        command,
        re.IGNORECASE,
    )
    if not m:
        return None
    return Path(m.group(1)), m.group(2)


def _has_explicit_managed_marker(command: str) -> bool:
    stripped = command.lstrip()
    return (
        stripped.startswith(f"{MANAGED_ENV_MARKER} ")
        or stripped.startswith(f"set {MANAGED_ENV_MARKER}&&")
    )


def _is_unitares_handler(
    handler: Any,
    *,
    plugin_root: Path,
    known_subcommands: frozenset[str],
) -> bool:
    if not isinstance(handler, dict):
        return False
    for key in ("command", "commandWindows"):
        val = handler.get(key)
        if not isinstance(val, str):
            continue
        # Explicit installer marker is authoritative regardless of quoting or retired subcommands.
        if _has_explicit_managed_marker(val):
            return True
        if key == "command":
            if _is_legacy_marketplace_template(val):
                tail = _extract_exec_tail(val)
                sub_m = _SUBCMD_RE.match(tail) if tail else None
                if sub_m and sub_m.group(1) in known_subcommands:
                    return True
                continue
            parsed = _extract_pinned_unix_runner(val)
            if parsed is not None:
                runner_path, subcmd = parsed
                if subcmd in known_subcommands and _runner_is_unitares_checkout(
                    runner_path, plugin_root=plugin_root
                ):
                    return True
        else:
            parsed_win = _extract_pinned_windows_runner(val)
            if parsed_win is not None:
                runner_path, subcmd = parsed_win
                expected_win = str(plugin_root.resolve()) + "\\hooks\\run-hook.cmd"
                if subcmd in known_subcommands and (
                    str(runner_path) == expected_win
                    or _runner_is_unitares_checkout(runner_path, plugin_root=plugin_root)
                ):
                    return True
    return False


def _has_pre_edit_handler(rendered: dict[str, list[dict[str, Any]]]) -> bool:
    for group in rendered.get("PreToolUse") or []:
        if not isinstance(group, dict):
            continue
        matcher = group.get("matcher")
        if not isinstance(matcher, str):
            continue
        try:
            if not re.search(matcher, "apply_patch"):
                continue
        except (re.error, OverflowError):
            continue
        for handler in group.get("hooks") or []:
            if not isinstance(handler, dict):
                continue
            cmd = handler.get("command")
            if isinstance(cmd, str):
                tail = _extract_exec_tail(cmd)
                sub_m = _SUBCMD_RE.match(tail) if tail else None
                if sub_m and sub_m.group(1) == "pre-edit":
                    return True
    return False


def _validate_runner_exists(plugin_root: Path) -> None:
    runner = plugin_root.resolve() / "hooks" / "run-hook.cmd"
    if not runner.is_file():
        raise FileNotFoundError(
            f"plugin runner not found at {runner} (pass a complete --plugin-root checkout)"
        )


def _render_unix_command(command: str, *, plugin_root: Path) -> str:
    """Pin directly to the trusted checkout's hooks/run-hook.cmd using shell-safe quoting.

    Drops the marketplace `${PLUGIN_ROOT%/*}` fallback loop (which has no
    `PLUGIN_ROOT` in user-level `~/.codex/hooks.json`) and prefixes an explicit
    `UNITARES_HOOK_MANAGED=1` env assignment so ownership survives moving the
    checkout to any directory name without adding an extra shell process layer.
    """
    tail = _extract_exec_tail(command)
    if not tail:
        raise ValueError(f"cannot extract run-hook.cmd invocation from command: {command!r}")
    runner = str((plugin_root.resolve() / "hooks" / "run-hook.cmd"))
    return f"{MANAGED_ENV_MARKER} exec {shlex.quote(runner)} {tail}"


def _render_windows_command(command: str, *, plugin_root: Path) -> str:
    root_str = str(plugin_root.resolve())
    rendered = command.replace("%PLUGIN_ROOT%", root_str)
    if MANAGED_ENV_MARKER in rendered:
        return rendered
    return f"set {MANAGED_ENV_MARKER}&& {rendered}"


def render_codex_hooks(
    plugin_root: Path,
    *,
    profile: str = "thin",
) -> dict[str, list[dict[str, Any]]]:
    """Load hooks/codex-hooks.json and return rendered event groups for ``profile``."""
    if profile not in PROFILES:
        raise ValueError(f"unsupported profile {profile!r}; expected one of {PROFILES}")
    if profile == "off":
        return {}

    manifest_path = plugin_root / "hooks" / "codex-hooks.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    raw_hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(raw_hooks, dict):
        raise ValueError(f"{manifest_path} missing top-level 'hooks' object")

    excluded = THIN_EXCLUDED_SUBCOMMANDS if profile == "thin" else frozenset()
    rendered: dict[str, list[dict[str, Any]]] = {}
    for event_name, groups in raw_hooks.items():
        if not isinstance(groups, list):
            continue
        out_groups: list[dict[str, Any]] = []
        for group in groups:
            if not isinstance(group, dict):
                continue
            handlers = group.get("hooks")
            if not isinstance(handlers, list):
                continue
            kept_handlers: list[dict[str, Any]] = []
            for handler in handlers:
                if not isinstance(handler, dict):
                    continue
                cmd = handler.get("command")
                tail = _extract_exec_tail(cmd) if isinstance(cmd, str) else None
                sub_m = _SUBCMD_RE.match(tail) if tail else None
                subcmd = sub_m.group(1) if sub_m else None
                if subcmd in excluded:
                    continue
                h_copy = copy.deepcopy(handler)
                if isinstance(h_copy.get("command"), str):
                    h_copy["command"] = _render_unix_command(h_copy["command"], plugin_root=plugin_root)
                if isinstance(h_copy.get("commandWindows"), str):
                    h_copy["commandWindows"] = _render_windows_command(
                        h_copy["commandWindows"], plugin_root=plugin_root
                    )
                kept_handlers.append(h_copy)
            if kept_handlers:
                g_copy = copy.deepcopy(group)
                g_copy["hooks"] = kept_handlers
                out_groups.append(g_copy)
        if out_groups:
            rendered[event_name] = out_groups
    return rendered


def _validate_existing_hooks_shape(existing: dict[str, Any]) -> dict[str, list[Any]] | None:
    if "hooks" not in existing:
        return None
    raw_hooks = existing["hooks"]
    if not isinstance(raw_hooks, dict):
        raise ValueError("existing hooks.json field 'hooks' must be a JSON object")
    for event_name, groups in raw_hooks.items():
        if not isinstance(groups, list):
            raise ValueError(f"existing hooks.json event {event_name!r} must be a JSON list")
    return raw_hooks


def _canonicalize_hooks_for_check(
    hooks: dict[str, list[dict[str, Any]]],
) -> dict[str, list[str]]:
    """Order-independent per-event group signature (preserves intra-group handler order)."""
    return {
        event: sorted(json.dumps(g, sort_keys=True) for g in groups)
        for event, groups in hooks.items()
        if groups
    }


def extract_unitares_codex_hooks(
    existing: dict[str, Any],
    *,
    plugin_root: Path,
) -> dict[str, list[dict[str, Any]]]:
    """Extract only UNITARES-managed hook groups from ``existing`` for drift checks."""
    raw_hooks = _validate_existing_hooks_shape(existing)
    if not raw_hooks:
        return {}
    known = _known_unitares_subcommands(plugin_root)
    extracted: dict[str, list[dict[str, Any]]] = {}
    for event_name, groups in raw_hooks.items():
        event_groups: list[dict[str, Any]] = []
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                continue
            u_handlers = [
                copy.deepcopy(h)
                for h in group["hooks"]
                if _is_unitares_handler(h, plugin_root=plugin_root, known_subcommands=known)
            ]
            if u_handlers:
                g_copy = copy.deepcopy(group)
                g_copy["hooks"] = u_handlers
                event_groups.append(g_copy)
        if event_groups:
            extracted[event_name] = event_groups
    return extracted


def _group_match_key(group: dict[str, Any]) -> str | None:
    matcher = group.get("matcher")
    return matcher if isinstance(matcher, str) else None


def _merge_codex_hooks_with_report(
    existing: dict[str, Any],
    *,
    plugin_root: Path,
    profile: str = "thin",
) -> tuple[dict[str, Any], list[str]]:
    """Return ``(merged, shifted_events)``.

    Preserves unrelated user groups verbatim (including empty groups/events),
    updates matched UNITARES groups in place when possible, appends new
    UNITARES groups at the end so pre-existing user hook indices never shift,
    and reports any events where removing a preceding UNITARES group shifted a
    subsequent user group's index (Codex keys persisted hook trust by index).
    """
    raw_existing = _validate_existing_hooks_shape(existing)
    known = _known_unitares_subcommands(plugin_root)
    rendered = render_codex_hooks(plugin_root, profile=profile)

    if profile == "off" and not extract_unitares_codex_hooks(existing, plugin_root=plugin_root):
        return copy.deepcopy(existing), []

    merged = copy.deepcopy(existing)
    if raw_existing is None:
        merged["hooks"] = {}
    hooks_obj: dict[str, list[Any]] = merged["hooks"]
    shifted_events: list[str] = []

    all_events = list(dict.fromkeys([*hooks_obj.keys(), *rendered.keys()]))
    for event_name in all_events:
        current_groups = hooks_obj.get(event_name, [])
        new_groups = copy.deepcopy(rendered.get(event_name, []))
        had_event = event_name in hooks_obj

        # Map matcher -> queue of new UNITARES groups for in-place slot replacement.
        new_by_matcher: dict[str | None, list[dict[str, Any]]] = {}
        for ng in new_groups:
            new_by_matcher.setdefault(_group_match_key(ng), []).append(ng)
        consumed: list[int] = []
        new_id_to_idx = {id(ng): i for i, ng in enumerate(new_groups)}

        kept: list[Any] = []
        removed_any_u = False
        user_positions_before: list[tuple[int, int, str]] = []
        user_positions_after: list[tuple[int, int, str]] = []

        for orig_idx, group in enumerate(current_groups):
            if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                sig = json.dumps(group, sort_keys=True)
                user_positions_before.append((orig_idx, -1, sig))
                user_positions_after.append((len(kept), -1, sig))
                kept.append(group)
                continue

            has_u = any(
                _is_unitares_handler(h, plugin_root=plugin_root, known_subcommands=known)
                for h in group["hooks"]
            )
            if not has_u:
                # Preserve unrelated user groups verbatim, even if hooks == [].
                new_g_idx = len(kept)
                if not group["hooks"]:
                    sig = json.dumps(group, sort_keys=True)
                    user_positions_before.append((orig_idx, -1, sig))
                    user_positions_after.append((new_g_idx, -1, sig))
                else:
                    for h_idx, h in enumerate(group["hooks"]):
                        sig = json.dumps(h, sort_keys=True)
                        user_positions_before.append((orig_idx, h_idx, sig))
                        user_positions_after.append((new_g_idx, h_idx, sig))
                kept.append(copy.deepcopy(group))
                continue

            removed_any_u = True
            non_u_indexed = [
                (h_idx, h)
                for h_idx, h in enumerate(group["hooks"])
                if not _is_unitares_handler(h, plugin_root=plugin_root, known_subcommands=known)
            ]
            mkey = _group_match_key(group)
            bucket = new_by_matcher.get(mkey)
            if non_u_indexed:
                # Mixed group: preserve user handlers in place; record exact (group, handler)
                # indices before & after so removing a preceding UNITARES handler triggers a warning.
                new_g_idx = len(kept)
                non_u: list[Any] = []
                for new_h_idx, (orig_h_idx, h) in enumerate(non_u_indexed):
                    sig = json.dumps(h, sort_keys=True)
                    user_positions_before.append((orig_idx, orig_h_idx, sig))
                    user_positions_after.append((new_g_idx, new_h_idx, sig))
                    non_u.append(h)
                g_copy = copy.deepcopy(group)
                g_copy["hooks"] = non_u
                kept.append(g_copy)
            elif bucket:
                # Pure UNITARES group with matching replacement: replace in place so
                # subsequent user group indices do not shift.
                replacement = bucket.pop(0)
                consumed.append(new_id_to_idx[id(replacement)])
                kept.append(replacement)

        consumed_set = set(consumed)
        remaining_new = [ng for i, ng in enumerate(new_groups) if i not in consumed_set]
        if remaining_new:
            kept.extend(remaining_new)

        if user_positions_before != user_positions_after:
            shifted_events.append(event_name)

        if kept or (had_event and not removed_any_u):
            hooks_obj[event_name] = kept
        else:
            hooks_obj.pop(event_name, None)

    return merged, shifted_events


def merge_codex_hooks(
    existing: dict[str, Any],
    *,
    plugin_root: Path,
    profile: str = "thin",
) -> dict[str, Any]:
    """Return a copy of ``existing`` with UNITARES Codex hooks set to ``profile``."""
    merged, _ = _merge_codex_hooks_with_report(
        existing,
        plugin_root=plugin_root,
        profile=profile,
    )
    return merged


def _plugin_bundle_appears_enabled(config_path: Path | None = None) -> bool:
    """Best-effort check whether the Codex marketplace plugin appears enabled in config.toml."""
    if config_path is None:
        config_path = _codex_home() / "config.toml"
    try:
        text = config_path.read_text(encoding="utf-8")
    except OSError:
        return False
    m = re.search(
        r'\[plugins\."unitares-governance@unitares-governance"\](.*?)(?:\n\[|\Z)',
        text,
        re.DOTALL,
    )
    if not m:
        return False
    # Codex treats a plugin table without explicit `enabled = false` as enabled.
    return not bool(re.search(r"^\s*enabled\s*=\s*false\b", m.group(1), re.MULTILINE))


def _load_target(target: Path) -> dict[str, Any]:
    if not target.exists():
        return {}
    raw = target.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"{target} must contain a JSON object")
    return data


def _resolve_write_target(target: Path) -> Path:
    if target.is_symlink():
        return target.resolve()
    return target


@contextmanager
def _target_lock(target: Path) -> Iterator[None]:
    target.parent.mkdir(parents=True, exist_ok=True)
    if fcntl is None:
        yield
        return
    lock_path = target.parent / f".{target.name}.lock"
    fd = os.open(
        str(lock_path),
        os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0),
        0o600,
    )
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


def _atomic_write_json(target: Path, data: dict[str, Any]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    existing_mode: int | None = None
    try:
        existing_mode = stat.S_IMODE(target.stat().st_mode)
    except OSError:
        existing_mode = None
    rendered = json.dumps(data, indent=2) + "\n"
    fd, tmp_path = tempfile.mkstemp(
        dir=str(target.parent), prefix=f".{target.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(rendered)
            handle.flush()
            os.fsync(handle.fileno())
        if existing_mode is not None:
            os.chmod(tmp_path, existing_mode)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def build_parser() -> argparse.ArgumentParser:
    default_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Target Codex hooks.json path (default: $CODEX_HOME/hooks.json or ~/.codex/hooks.json).",
    )
    parser.add_argument(
        "--plugin-root",
        type=Path,
        default=default_root,
        help="Path to the unitares-governance-plugin checkout.",
    )
    parser.add_argument(
        "--profile",
        choices=PROFILES,
        default="thin",
        help="Hook profile: thin (default, drops post-activity & watcher-context), full, or off.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow --profile off even while UNITARES_FILE_LEASES_REQUIRED=1 is set.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 0 if target's UNITARES hooks already match the requested profile, else 1.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print merged JSON to stdout without modifying the target file.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    target = (args.target.expanduser() if args.target is not None else _default_target())
    write_target = _resolve_write_target(target)
    plugin_root = args.plugin_root.expanduser().resolve()
    config_path = target.parent / "config.toml"

    if not args.check and args.profile == "off" and _file_leases_required() and not args.force:
        print(
            "install_codex_hooks.py: refusing --profile off while UNITARES_FILE_LEASES_REQUIRED=1 "
            "(removing Codex hooks drops pre-edit lease enforcement; unset UNITARES_FILE_LEASES_REQUIRED "
            "or pass --force to uninstall).",
            file=sys.stderr,
        )
        return 2

    if args.profile != "off":
        try:
            _validate_runner_exists(plugin_root)
        except Exception as exc:
            print(f"install_codex_hooks.py: {exc}", file=sys.stderr)
            return 1 if args.check else 2

    if args.profile != "off" and _file_leases_required():
        try:
            rendered_check = render_codex_hooks(plugin_root, profile=args.profile)
        except Exception as exc:
            print(f"install_codex_hooks.py: {exc}", file=sys.stderr)
            return 2
        if not _has_pre_edit_handler(rendered_check):
            print(
                f"install_codex_hooks.py: refusing --profile {args.profile} while "
                "UNITARES_FILE_LEASES_REQUIRED=1 (rendered hooks contain no pre-edit lease enforcement handler).",
                file=sys.stderr,
            )
            return 1 if args.check else 2

    if args.check or args.dry_run:
        try:
            existing = _load_target(write_target)
            if args.check:
                actual = extract_unitares_codex_hooks(existing, plugin_root=plugin_root)
                expected = render_codex_hooks(plugin_root, profile=args.profile)
                if _canonicalize_hooks_for_check(actual) == _canonicalize_hooks_for_check(expected):
                    print(f"[codex-hooks] OK — {target} matches profile={args.profile}")
                    return 0
                print(
                    f"[codex-hooks] drift — {target} UNITARES hooks do not match profile={args.profile}",
                    file=sys.stderr,
                )
                return 1
            merged = merge_codex_hooks(existing, plugin_root=plugin_root, profile=args.profile)
        except Exception as exc:
            print(f"install_codex_hooks.py: {exc}", file=sys.stderr)
            return 2

        print(json.dumps(merged, indent=2))
        return 0

    if args.profile == "off" and not write_target.exists():
        print(f"[codex-hooks] no hooks file at {target} (already off)")
        return 0

    shifted_events: list[str] = []
    changed = False
    try:
        with _target_lock(write_target):
            existing = _load_target(write_target)
            merged, shifted_events = _merge_codex_hooks_with_report(
                existing,
                plugin_root=plugin_root,
                profile=args.profile,
            )
            if merged != existing:
                _atomic_write_json(write_target, merged)
                changed = True
    except Exception as exc:
        print(f"install_codex_hooks.py: {exc}", file=sys.stderr)
        return 2

    if args.profile == "off":
        if changed:
            print(f"[codex-hooks] removed UNITARES hooks from {target}")
        else:
            print(f"[codex-hooks] no UNITARES hooks found in {target} (unchanged)")
        if shifted_events:
            print(
                f"[codex-hooks] warning: unrelated user hook indices shifted in {', '.join(shifted_events)}; "
                "open `/hooks` in Codex to verify and re-trust remaining user hooks.",
                file=sys.stderr,
            )
        if _plugin_bundle_appears_enabled(config_path):
            print(
                f"[codex-hooks] note: the Codex marketplace plugin 'unitares-governance@unitares-governance' "
                f"appears enabled in {config_path} and still ships its own plugin hooks.",
                file=sys.stderr,
            )
    else:
        print(f"[codex-hooks] installed (profile={args.profile}) UNITARES hooks in {target}")
        if shifted_events:
            print(
                f"[codex-hooks] warning: unrelated user hook indices shifted in {', '.join(shifted_events)}; "
                "open `/hooks` in Codex to re-trust affected user hooks.",
                file=sys.stderr,
            )
        print("[codex-hooks] next: open `/hooks` in Codex to review and trust updated hook entries.")
        if _plugin_bundle_appears_enabled(config_path):
            print(
                f"[codex-hooks] warning: 'unitares-governance@unitares-governance' appears enabled in "
                f"{config_path}; disable the plugin bundle or use only one hook source to avoid "
                "duplicate hook execution (note: if you disable the marketplace bundle, ensure a "
                "standalone unitares-governance MCP server is registered in config.toml so governance "
                "tools stay connected).",
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
