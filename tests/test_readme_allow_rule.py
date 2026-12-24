"""The README's Claude Code allow rule must match the names the plugin ships."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_readme_allow_rule_matches_plugin_and_server_names():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["name"]
    servers = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert len(servers) == 1
    (server,) = servers
    rule = f'"mcp__plugin_{plugin}_{server}__*"'
    assert rule in (ROOT / "README.md").read_text(encoding="utf-8")
