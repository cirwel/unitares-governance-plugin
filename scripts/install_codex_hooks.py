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

DEFAULT_TARGET = Path.home() / ".codex" / "hooks.json"
DEFAULT_CODEX_CONFIG = Path.home() / ".codex" / "config.toml"
PROFILES = ("thin", "full", "off")
THIN_EXCLUDED_SUBCOMMANDS = frozenset({"post-activity", "watcher-context"})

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


def _has_unitares_provenance(command: str, *, plugin_root: Path) -> bool:
    """Require explicit UNITARES path/marker provenance so unrelated run-hook.cmd entries are untouched."""
    root_str = str(plugin_root.resolve())
    return (
        root_str in command
        or "unitares-governance" in command
        or "UNITARES_ORCHESTRATED_OWNER_PID" in command
        or "${PLUGIN_ROOT}" in command
        or "%PLUGIN_ROOT%" in command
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
        tail = _extract_exec_tail(val)
        if not tail:
            continue
        sub_m = _SUBCMD_RE.match(tail)
        if not sub_m or sub_m.group(1) not in known_subcommands:
            continue
        if _has_unitares_provenance(val, plugin_root=plugin_root):
            return True
    return False


def _render_unix_command(command: str, *, plugin_root: Path) -> str:
    """Pin directly to the trusted checkout's hooks/run-hook.cmd using shell-safe quoting.

    Drops the marketplace `${PLUGIN_ROOT%/*}` fallback loop, which has no
    `PLUGIN_ROOT` in user-level `~/.codex/hooks.json`.
    """
    tail = _extract_exec_tail(command)
    if not tail:
        raise ValueError(f"cannot extract run-hook.cmd invocation from command: {command!r}")
    runner = str((plugin_root.resolve() / "hooks" / "run-hook.cmd"))
    return f"exec {shlex.quote(runner)} {tail}"


def _render_windows_command(command: str, *, plugin_root: Path) -> str:
    root_str = str(plugin_root.resolve())
    return command.replace("%PLUGIN_ROOT%", root_str)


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


def merge_codex_hooks(
    existing: dict[str, Any],
    *,
    plugin_root: Path,
    profile: str = "thin",
) -> dict[str, Any]:
    """Return a copy of ``existing`` with UNITARES Codex hooks set to ``profile``.

    Replaces UNITARES groups in-place at their first existing position per event
    when present so unrelated user hook indices stay stable. For ``profile=off``,
    leaves an empty/absent config untouched.
    """
    raw_existing = _validate_existing_hooks_shape(existing)
    known = _known_unitares_subcommands(plugin_root)
    rendered = render_codex_hooks(plugin_root, profile=profile)

    if profile == "off" and not extract_unitares_codex_hooks(existing, plugin_root=plugin_root):
        return copy.deepcopy(existing)

    merged = copy.deepcopy(existing)
    if raw_existing is None:
        merged["hooks"] = {}
    hooks_obj: dict[str, list[Any]] = merged["hooks"]

    all_events = list(dict.fromkeys([*hooks_obj.keys(), *rendered.keys()]))
    for event_name in all_events:
        current_groups = hooks_obj.get(event_name, [])
        new_groups = rendered.get(event_name, [])

        kept: list[Any] = []
        insert_idx: int | None = None
        for group in current_groups:
            if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                kept.append(group)
                continue
            has_u = any(
                _is_unitares_handler(h, plugin_root=plugin_root, known_subcommands=known)
                for h in group["hooks"]
            )
            if has_u and insert_idx is None:
                insert_idx = len(kept)
            non_u = [
                h
                for h in group["hooks"]
                if not _is_unitares_handler(h, plugin_root=plugin_root, known_subcommands=known)
            ]
            if non_u:
                g_copy = copy.deepcopy(group)
                g_copy["hooks"] = non_u
                kept.append(g_copy)

        if new_groups:
            if insert_idx is None:
                kept.extend(new_groups)
            else:
                kept[insert_idx:insert_idx] = new_groups

        if kept:
            hooks_obj[event_name] = kept
        else:
            hooks_obj.pop(event_name, None)

    return merged


def _plugin_bundle_appears_enabled(config_path: Path = DEFAULT_CODEX_CONFIG) -> bool:
    """Best-effort check whether the Codex marketplace plugin appears enabled in config.toml."""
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
    return bool(re.search(r"^\s*enabled\s*=\s*true\b", m.group(1), re.MULTILINE))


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
        default=DEFAULT_TARGET,
        help="Target Codex hooks.json path (default: ~/.codex/hooks.json).",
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
    target = args.target.expanduser()
    write_target = _resolve_write_target(target)
    plugin_root = args.plugin_root.expanduser().resolve()

    if args.check or args.dry_run:
        try:
            existing = _load_target(write_target)
            if args.check:
                actual = extract_unitares_codex_hooks(existing, plugin_root=plugin_root)
                expected = render_codex_hooks(plugin_root, profile=args.profile)
                if actual == expected:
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

    try:
        with _target_lock(write_target):
            existing = _load_target(write_target)
            merged = merge_codex_hooks(existing, plugin_root=plugin_root, profile=args.profile)
            _atomic_write_json(write_target, merged)
    except Exception as exc:
        print(f"install_codex_hooks.py: {exc}", file=sys.stderr)
        return 2

    if args.profile == "off":
        print(f"[codex-hooks] removed UNITARES hooks from {target}")
        if _plugin_bundle_appears_enabled():
            print(
                "[codex-hooks] note: the Codex marketplace plugin 'unitares-governance@unitares-governance' "
                "appears enabled in ~/.codex/config.toml and still ships its own plugin hooks.",
                file=sys.stderr,
            )
    else:
        print(f"[codex-hooks] installed (profile={args.profile}) UNITARES hooks in {target}")
        print("[codex-hooks] next: open `/hooks` in Codex to review and trust updated hook entries.")
        if _plugin_bundle_appears_enabled():
            print(
                "[codex-hooks] warning: 'unitares-governance@unitares-governance' appears enabled in "
                "~/.codex/config.toml; disable the plugin bundle or use only one hook source to avoid "
                "duplicate hook execution.",
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
