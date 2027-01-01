#!/usr/bin/env python3
"""Keep the optional unitares-hooks plugin in step with hooks/claude-hooks.json.

The plugin's hook list is the Claude Code template with each command sent
through the plugin's own runner/run-hook, which finds the installed
unitares-governance plugin and runs its hook. Its version is a hash of the
plugin's files, so Claude Code refreshes its cached copy exactly when one of
them changes and no release step has to remember it.

    python3 scripts/dev/render-claude-hooks-plugin.py          # write
    python3 scripts/dev/render-claude-hooks-plugin.py --check  # verify only
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "hooks" / "claude-hooks.json"
PLUGIN = ROOT / "plugins" / "unitares-hooks"
HOOKS = PLUGIN / "hooks" / "hooks.json"
MANIFEST = PLUGIN / ".claude-plugin" / "plugin.json"
FROM = 'exec "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" '
TO = 'exec "${CLAUDE_PLUGIN_ROOT}/runner/run-hook" '
BASE_VERSION = "0.1.0"


def render_hooks() -> str:
    template = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    for groups in template["hooks"].values():
        for group in groups:
            for handler in group["hooks"]:
                command = handler["command"]
                if not command.startswith(FROM) or "CLAUDE_PLUGIN_ROOT" in command[len(FROM):]:
                    raise SystemExit(f"Unexpected command in {TEMPLATE.relative_to(ROOT)}: {command}")
                handler["command"] = TO + command[len(FROM):]
    return json.dumps(template, indent=2) + "\n"


def content_version(hooks_text: str) -> str:
    """Hash every file Claude Code reads from the plugin, the manifest without its version included."""
    digest = hashlib.sha256()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.pop("version", None)
    files = {
        "hooks/hooks.json": hooks_text.encode("utf-8"),
        ".claude-plugin/plugin.json": json.dumps(manifest, sort_keys=True).encode("utf-8"),
    }
    for path in sorted((PLUGIN / "runner").iterdir()):
        if path.is_file() and path.suffix != ".pyc":
            files[f"runner/{path.name}"] = path.read_bytes()
    for name in sorted(files):
        digest.update(name.encode("utf-8") + b"\0" + files[name] + b"\0")
    return f"{BASE_VERSION}+{digest.hexdigest()[:12]}"


def render_manifest(version: str) -> str:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest["version"] = version
    return json.dumps(manifest, indent=2) + "\n"


def main(argv: list[str]) -> int:
    check = argv[1:] == ["--check"]
    if argv[1:] not in ([], ["--check"]):
        print(__doc__, file=sys.stderr)
        return 2
    hooks_text = render_hooks()
    manifest_text = render_manifest(content_version(hooks_text))
    stale = [p for p, text in ((HOOKS, hooks_text), (MANIFEST, manifest_text))
             if not p.is_file() or p.read_text(encoding="utf-8") != text]
    if check:
        for path in stale:
            print(f"{path.relative_to(ROOT)} is out of date; run python3 scripts/dev/render-claude-hooks-plugin.py",
                  file=sys.stderr)
        return 1 if stale else 0
    HOOKS.parent.mkdir(parents=True, exist_ok=True)
    HOOKS.write_text(hooks_text, encoding="utf-8")
    MANIFEST.write_text(manifest_text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
