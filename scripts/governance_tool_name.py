#!/usr/bin/env python3
"""Parse MCP tool names and recognize configured UNITARES server aliases."""

from __future__ import annotations

from collections.abc import Collection
import os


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
# both exact spellings; do not broaden this to substring matching or to the
# generic Claude aliases above.
CODEX_GOVERNANCE_SERVER_ALIASES = frozenset(
    {"unitares-governance", "unitares_governance"}
)
# Codex runs a hook entry only after the user approves it. The server name
# ``unitares`` has entries of its own in hooks/codex-hooks.json, and only those
# trust it: run-hook.cmd sets this variable from their ``--server unitares``
# and clears it for every other entry. So an approval given for the names above
# never extends to a server named ``unitares``, and one call has one owner.
CODEX_ENTRY_SERVER_ENV = "UNITARES_CODEX_ENTRY_SERVER"
CODEX_SHORT_SERVER_ALIASES = frozenset({"unitares"})
AGY_GOVERNANCE_SERVER_ALIASES = frozenset(
    {"unitares-governance", "unitares_governance", "governance", "unitares"}
)


def governance_server_aliases(host: str | None = None) -> frozenset[str]:
    """Return aliases trusted by a host-specific hook boundary."""
    if host == "codex":
        if os.environ.get(CODEX_ENTRY_SERVER_ENV) == "unitares":
            return CODEX_SHORT_SERVER_ALIASES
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
