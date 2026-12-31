"""Print the root of the unitares-governance plugin these hooks run.

This plugin carries only a hook list. The hook scripts ship with the
unitares-governance plugin, so each hook asks this helper where that plugin is
and runs its copy. When the plugin cannot be found it prints nothing and
exits 3.

Two layouts are recognized:

* A checkout of the repository, where this plugin sits at
  ``plugins/unitares-hooks`` (``claude --plugin-dir`` or a test).
* A Claude Code install, where this plugin sits at
  ``<plugins root>/cache/<marketplace>/unitares-hooks/<version>``. The
  ``installed_plugins.json`` record in the plugins root names the version of
  ``unitares-governance@<marketplace>`` that Claude Code loads.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

MAIN_PLUGIN = "unitares-governance"
# Not 1: an uncaught exception or the macOS python3 stub also exits 1.
NOT_FOUND = 3
RUNNER = Path("hooks") / "run-hook.cmd"


def _is_main_plugin(root: Path) -> bool:
    try:
        manifest = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(manifest, dict) and manifest.get("name") == MAIN_PLUGIN and (root / RUNNER).is_file()


def _same_path(a: str, b: str) -> bool:
    try:
        return Path(a).resolve() == Path(b).resolve()
    except OSError:
        return False


def from_checkout(self_root: Path) -> Path | None:
    root = self_root.parent.parent
    if self_root.parent.name == "plugins" and _is_main_plugin(root):
        return root
    return None


def from_install(self_root: Path, project_dir: str | None) -> Path | None:
    # <plugins root>/cache/<marketplace>/<plugin>/<version>
    parents = self_root.parents
    if len(parents) < 4 or parents[2].name != "cache":
        return None
    plugins_root, marketplace = parents[3], parents[1].name
    cache = (plugins_root / "cache" / marketplace / MAIN_PLUGIN).resolve()
    try:
        record = json.loads((plugins_root / "installed_plugins.json").read_text(encoding="utf-8"))
        entries = record["plugins"].get(f"{MAIN_PLUGIN}@{marketplace}") or []
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    if not isinstance(entries, list):
        return None
    entries = [e for e in entries if isinstance(e, dict) and isinstance(e.get("installPath"), str)]
    # A local or project install applies only inside its own project, and
    # Claude Code ranks local above project above user.
    ranked = [e for scope in ("local", "project") for e in entries if e.get("scope") == scope
              and project_dir and isinstance(e.get("projectPath"), str)
              and _same_path(e["projectPath"], project_dir)]
    ranked += [e for e in entries if e.get("scope") == "user"]
    for entry in ranked:
        root = Path(entry["installPath"])
        try:
            inside = root.resolve().parent == cache
        except OSError:
            continue
        # The record is trusted only to pick a version of this marketplace's
        # unitares-governance plugin, never to point somewhere else.
        if inside and _is_main_plugin(root):
            return root
    return None


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: find_main_plugin.py <this plugin's root>", file=sys.stderr)
        return 2
    # Keep the layout as given: resolving it would follow a linked cache to
    # another volume, where the plugins root is no longer three levels up.
    self_root = Path(os.path.abspath(argv[1]))
    root = from_checkout(self_root) or from_install(self_root, os.environ.get("CLAUDE_PROJECT_DIR"))
    if root is None:
        return NOT_FOUND
    print(root)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
