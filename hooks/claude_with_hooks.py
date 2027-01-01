"""Start one Claude Code session with the optional UNITARES hook template."""

import json
import os
from pathlib import Path
import shlex
import sys


def settings(hook_dir: Path) -> str:
    runner = hook_dir / "run-hook.cmd"
    if not runner.is_file() or not os.access(runner, os.X_OK):
        raise SystemExit(f"Missing executable hook runner: {runner}")
    hooks = json.loads((hook_dir / "claude-hooks.json").read_text(encoding="utf-8"))["hooks"]
    # Inline settings have no Claude plugin root. Resolve the trusted checkout
    # once, without interpolating it into an unquoted shell command.
    prefix = 'exec "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" '
    for groups in hooks.values():
        for group in groups:
            for handler in group["hooks"]:
                command = handler["command"]
                if not command.startswith(prefix) or "CLAUDE_PLUGIN_ROOT" in command[len(prefix):]:
                    raise SystemExit("Unexpected command in claude-hooks.json")
                handler["command"] = f"exec {shlex.quote(str(runner))} {command[len(prefix):]}"
    return json.dumps({"hooks": hooks}, separators=(",", ":"))


if __name__ == "__main__":
    args = sys.argv[1:]
    options = args[:args.index("--")] if "--" in args else args
    if any(arg == "--settings" or arg.startswith("--settings=") for arg in options):
        raise SystemExit("This launcher supplies --settings. Start claude directly for custom settings.")
    config = settings(Path(__file__).resolve().parent)
    try:
        os.execvp("claude", ["claude", "--settings", config, *args])
    except FileNotFoundError:
        raise SystemExit("Claude Code executable not found on PATH.") from None
