#!/usr/bin/env python3
"""Parse MCP tool names and recognize configured UNITARES server aliases."""

from __future__ import annotations

from collections.abc import Collection
import json
import re
import sys


# MCP server names are case-insensitive at this hook boundary. Keep this list
# explicit: accepting names by substring could pre-approve or mutate calls for
# an unrelated server whose name merely mentions UNITARES.
GOVERNANCE_SERVER_ALIASES = frozenset(
    {
        "unitares-governance",
        "governance",
        "unitares",
        "claude_ai_unitares",
        # Claude scopes plugin-bundled MCP servers as
        # plugin_<plugin-name>_<server-name> in hook payloads.
        "plugin_unitares-governance_unitares-governance",
        "plugin_unitares-governance_unitares",
    }
)
# Codex exposes the configured MCP server name in two equivalent forms at the
# hook boundary. Direct/native tool calls retain the TOML alias, while tools
# invoked through code mode normalize ``-`` to ``_`` in ``tool_name``. Trust
# both exact spellings, and the short server name ``unitares``; do not broaden
# this to substring matching or to the generic Claude aliases above.
CODEX_GOVERNANCE_SERVER_ALIASES = frozenset(
    {"unitares-governance", "unitares_governance", "unitares"}
)
AGY_GOVERNANCE_SERVER_ALIASES = frozenset(
    {"unitares-governance", "unitares_governance", "governance", "unitares"}
)


# The tool-name branch of the first pre-governance-call matcher in
# hooks/codex-hooks.json, which routes these tools for a server of any name.
# Codex searches with it unanchored, so a longer name that starts with one of
# these is routed too. A test keeps the two equal.
CODEX_FIRST_ENTRY_TOOL_BRANCH = (
    "mcp__.*__(onboard|start_session|identity|bind_session|process_agent_update"
    "|sync_state|get_governance_metrics|check_working_state|outcome_event"
    "|record_result|knowledge|search_shared_memory|store_finding|update_finding"
    "|leave_note|dialectic|request_review|observe|calibration|export|config|agent"
    "|self_recovery|archive_orphan_agents|list_tools|describe_tool|health_check"
    "|consult|use_tool)"
)


def codex_first_entry_routes(tool_name: object) -> bool:
    """Whether Codex's first pre-call entry already runs for this tool."""
    return isinstance(tool_name, str) and bool(
        re.search(CODEX_FIRST_ENTRY_TOOL_BRANCH, tool_name)
    )


def governance_server_aliases(host: str | None = None) -> frozenset[str]:
    """Return aliases trusted by a host-specific hook boundary."""
    if host == "codex":
        return CODEX_GOVERNANCE_SERVER_ALIASES
    if host == "agy":
        return AGY_GOVERNANCE_SERVER_ALIASES
    if host in {None, "claude"}:
        return GOVERNANCE_SERVER_ALIASES
    return frozenset()


def parse_mcp_tool_name(tool_name: object) -> tuple[str, str] | None:
    """Return the normalized ``(server, tool)`` segments of an MCP name."""
    if not isinstance(tool_name, str):
        return None

    parts = tool_name.split("__")
    if len(parts) < 3 or parts[0].casefold() != "mcp":
        return None

    server = "__".join(parts[1:-1]).casefold()
    tool = parts[-1].casefold()
    if not server or not tool:
        return None
    return server, tool


def governance_tool_suffix(tool_name: object, *, host: str | None = None) -> str | None:
    """Return the normalized tool suffix for a known UNITARES MCP alias."""
    parsed = parse_mcp_tool_name(tool_name)
    if parsed is None:
        return None
    server, tool = parsed
    if server not in governance_server_aliases(host):
        return None
    return tool


def is_governance_tool(
    tool_name: object,
    *,
    host: str | None = None,
    suffixes: Collection[str] | None = None,
) -> bool:
    """Return whether a name targets UNITARES and optionally an allowed tool."""
    suffix = governance_tool_suffix(tool_name, host=host)
    if suffix is None:
        return False
    if suffixes is None:
        return True
    return suffix in {candidate.casefold() for candidate in suffixes}


def main(argv: list[str]) -> int:
    """``--codex-first-entry-routes``: exit 0 if it does, for a payload on stdin."""
    if argv != ["--codex-first-entry-routes"]:
        return 2
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 1
    tool_name = payload.get("tool_name") if isinstance(payload, dict) else None
    return 0 if codex_first_entry_routes(tool_name) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
