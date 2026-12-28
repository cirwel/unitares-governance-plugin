#!/usr/bin/env python3
"""Install, slim, verify, or remove UNITARES Codex user hooks in ~/.codex/hooks.json.

Codex runs command hooks synchronously. Outside adopters who want UNITARES
session continuity without high-frequency per-tool/per-prompt synchronous hooks
can install the ``thin`` profile (default), or choose ``full`` (complete
``hooks/codex-hooks.json``) or ``off`` (remove all UNITARES-managed entries
while preserving non-UNITARES user hooks).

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
import fcntl
import json
import os
import re
import stat
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

DEFAULT_TARGET = Path.home() / ".codex" / "hooks.json"
PROFILES = ("thin", "full", "off")
THIN_EXCLUDED_SUBCOMMANDS = frozenset({"post-activity", "watcher-context"})

_RUN_HOOK_RE = re.compile(
    r"(?:run-hook\.cmd|\$_unitares_runner)[\"']?\s+([a-z0-9-]+)\b.*--host\s+codex\b"
)


def _extract_unitares_subcommand(command: str) -> str | None:
    match = _RUN_HOOK_RE.search(command)
    return match.group(1) if match else None


def _is_unitares_handler(handler: Any) -> bool:
    if not isinstance(handler, dict):
        return False
    for key in ("command", "commandWindows"):
        val = handler.get(key)
        if isinstance(val, str) and _extract_unitares_subcommand(val) is not None:
            return True
    return False


def _render_command(
    command: str,
    *,
    plugin_root: Path,
    keep_plugin_root_var: bool,
) -> str:
    if keep_plugin_root_var:
        return command
    root_str = str(plugin_root.resolve())
    return (
        command.replace("${PLUGIN_ROOT:-.}", root_str)
        .replace("${PLUGIN_ROOT}", root_str)
        .replace("%PLUGIN_ROOT%", root_str)
    )


def render_codex_hooks(
    plugin_root: Path,
    *,
    profile: str = "thin",
    keep_plugin_root_var: bool = False,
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
                subcmd = _extract_unitares_subcommand(cmd) if isinstance(cmd, str) else None
                if subcmd in excluded:
                    continue
                h_copy = copy.deepcopy(handler)
                for key in ("command", "commandWindows"):
                    if isinstance(h_copy.get(key), str):
                        h_copy[key] = _render_command(
                            h_copy[key],
                            plugin_root=plugin_root,
                            keep_plugin_root_var=keep_plugin_root_var,
                        )
                kept_handlers.append(h_copy)
            if kept_handlers:
                g_copy = copy.deepcopy(group)
                g_copy["hooks"] = kept_handlers
                out_groups.append(g_copy)
        if out_groups:
            rendered[event_name] = out_groups
    return rendered


def strip_unitares_codex_hooks(existing: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of ``existing`` with all UNITARES-managed Codex handlers removed."""
    cleaned = copy.deepcopy(existing)
    raw_hooks = cleaned.get("hooks")
    if not isinstance(raw_hooks, dict):
        return cleaned

    new_hooks: dict[str, list[dict[str, Any]]] = {}
    for event_name, groups in raw_hooks.items():
        if not isinstance(groups, list):
            new_hooks[event_name] = groups
            continue
        kept_groups: list[dict[str, Any]] = []
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                kept_groups.append(group)
                continue
            kept_handlers = [h for h in group["hooks"] if not _is_unitares_handler(h)]
            if kept_handlers:
                g_copy = copy.deepcopy(group)
                g_copy["hooks"] = kept_handlers
                kept_groups.append(g_copy)
        if kept_groups:
            new_hooks[event_name] = kept_groups
    cleaned["hooks"] = new_hooks
    return cleaned


def merge_codex_hooks(
    existing: dict[str, Any],
    *,
    plugin_root: Path,
    profile: str = "thin",
    keep_plugin_root_var: bool = False,
) -> dict[str, Any]:
    """Return a copy of ``existing`` with UNITARES Codex hooks set to ``profile``."""
    base = strip_unitares_codex_hooks(existing)
    if not isinstance(base.get("hooks"), dict):
        base["hooks"] = {}
    rendered = render_codex_hooks(
        plugin_root,
        profile=profile,
        keep_plugin_root_var=keep_plugin_root_var,
    )
    for event_name, groups in rendered.items():
        current = base["hooks"].get(event_name)
        if not isinstance(current, list):
            base["hooks"][event_name] = list(groups)
        else:
            base["hooks"][event_name] = [*current, *groups]
    return base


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
        "--keep-plugin-root-var",
        action="store_true",
        help="Keep ${PLUGIN_ROOT} instead of substituting the absolute plugin root.",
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
            merged = merge_codex_hooks(
                existing,
                plugin_root=plugin_root,
                profile=args.profile,
                keep_plugin_root_var=args.keep_plugin_root_var,
            )
        except Exception as exc:
            print(f"install_codex_hooks.py: {exc}", file=sys.stderr)
            return 2

        if args.check:
            if existing == merged:
                print(f"[codex-hooks] OK — {target} matches profile={args.profile}")
                return 0
            print(
                f"[codex-hooks] drift — {target} does not match profile={args.profile}",
                file=sys.stderr,
            )
            return 1

        print(json.dumps(merged, indent=2))
        return 0

    try:
        with _target_lock(write_target):
            existing = _load_target(write_target)
            merged = merge_codex_hooks(
                existing,
                plugin_root=plugin_root,
                profile=args.profile,
                keep_plugin_root_var=args.keep_plugin_root_var,
            )
            _atomic_write_json(write_target, merged)
    except Exception as exc:
        print(f"install_codex_hooks.py: {exc}", file=sys.stderr)
        return 2

    action = "removed" if args.profile == "off" else f"installed (profile={args.profile})"
    print(f"[codex-hooks] {action} UNITARES hooks in {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
