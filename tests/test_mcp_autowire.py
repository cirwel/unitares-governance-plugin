"""Claude discovers .mcp.json without a plugin hook or a user-edited config."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_mcp() -> dict:
    return json.loads((ROOT / ".mcp.json").read_text())


def test_mcp_json_is_valid_and_declares_governance_http_server():
    cfg = _load_mcp()
    server = cfg["mcpServers"]["unitares"]
    # Claude Code's `.mcp.json` schema uses "http" (not "url"/"sse") for a
    # remote streamable-HTTP server.
    assert server["type"] == "http"
    assert "url" in server


def test_hook_free_transport_is_fixed_to_loopback_like_codex():
    # No PreToolUse hook guards agent-supplied session proof by default.
    # An environment variable must never redirect it over cleartext HTTP.
    server = _load_mcp()["mcpServers"]["unitares"]
    codex = json.loads((ROOT / ".codex-mcp.json").read_text())["unitares"]
    assert server["url"] == codex["url"] == "http://localhost:8767/mcp/"
    assert set(_load_mcp()["mcpServers"]) == {"unitares"}


def test_claude_mcp_timeout_outlasts_the_slowest_governance_tool():
    # Claude Code aborts an HTTP MCP call after 300 s without a reply or a
    # progress notification, unless the server entry sets `timeout` (ms), which
    # is then both the hard limit and the floor of that idle window. With the
    # server's default budgets, consult and delegate_inference may each run
    # 480 s, so an Antigravity consult that took 5.5 min was abandoned 30 s
    # before its answer. An operator who raises a server budget past ten
    # minutes must raise this too (docs/configuration.md).
    timeout_ms = _load_mcp()["mcpServers"]["unitares"]["timeout"]
    assert isinstance(timeout_ms, int)
    assert timeout_ms > 480 * 1000
    assert timeout_ms == 600_000


def test_claude_mcp_bundled_transport_never_sends_a_bearer():
    server = _load_mcp()["mcpServers"]["unitares"]
    assert "headers" not in server


@pytest.mark.parametrize(
    "manifest",
    [".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", ".codex-plugin/plugin.json"],
)
def test_manifest_versions_agree(manifest):
    # A plugin change is only picked up if the version string changes (Claude
    # Code caches by version — the #69/#70 stale-build incident). Keep the
    # canonical manifests in lockstep so a bump can't be half-applied.
    canonical = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"]
    data = json.loads((ROOT / manifest).read_text())
    version = data["version"] if "version" in data else data["plugins"][0]["version"]
    assert version == canonical
