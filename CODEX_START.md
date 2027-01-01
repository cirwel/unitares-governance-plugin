# Start in Codex

**Codex is hook-free by default.** Connect to UNITARES once, then ask Codex
to search shared memory or report a milestone. No hook approvals, local hook
scripts, or background polling service are needed for those tools.

**Upgrading from a plugin that registered hooks?** Updating drops its bundled
hooks. Existing user-level hooks stay in place. If you rely on automatic edit
leases, read [Optional Codex hooks](#optional-codex-hooks) before updating.

## Install in Codex

Choose one connection. Registering the same server twice can duplicate tools.

- **MCP only.** With [uv installed](https://docs.astral.sh/uv/getting-started/installation/),
  run `codex mcp add unitares -- uvx unitares`. The first client starts the local server.
- **MCP and skills.** Start [UNITARES](https://github.com/cirwel/unitares#install)
  separately (for example, run `uvx unitares` in a terminal), then add the marketplace.

```bash
codex plugin marketplace add cirwel/unitares-governance-plugin
```

Open `/plugins` in Codex, install and enable **UNITARES Governance**, and
start a new session. The plugin connects to `http://localhost:8767/mcp/`
without authentication. For other endpoints see [Server connections](docs/configuration.md#server-connections).
Codex CLI 0.146.0 is the minimum tested version.

## First session

Try asking Codex, “Check the UNITARES server and search shared memory for
prior work on this project.” Public reads work before a session is bound.
The server can advertise a short list of tools. If `health_check` is missing,
the agent can find it with `list_tools(lite=true)`, inspect it with
`describe_tool`, and run it through `use_tool`.

For a fresh, unbound process using direct MCP or the default plugin, the
agent calls `start_session(force_new=true)` once before writing. It keeps the
returned `client_session_id` in that process and supplies it on later calls,
including `sync_state` at a meaningful milestone. A new message or context
compaction alone does not require a new identity. If a launcher or adapter
supplies a binding or conversation anchor, follow the
[existing binding guidance](#recommended-flow) instead.

Without hooks, the agent can still coordinate using `file_claim` on servers
that provide it. Claims are advisory. They do not block edits.

## Optional Codex hooks

Install hooks only for automatic session context, session ID injection on
supported calls, edit leases for `apply_patch`, or turn-end observations.
Keep the plugin enabled for MCP and skills. The installer writes user hooks
to `$CODEX_HOME/hooks.json` (normally `~/.codex/hooks.json`).

**Migrating from bundled hooks.** Pause edits that depend on leases, update
the plugin, then check `/hooks` in a fresh session. Confirm the old plugin
entries are gone before enabling user hooks. If you already have user hooks,
verify that set instead of adding another. **Even with
`UNITARES_FILE_LEASES_REQUIRED=1`, edit protection needs a running pre-edit
hook.** Without it, a conflicting edit can proceed.

Run the installer from a trusted, stable checkout of this repository on the
machine where Codex executes commands. Keep the checkout in place because
the installed commands reference it directly.

```bash
python3 scripts/install_codex_hooks.py --profile thin
python3 scripts/install_codex_hooks.py --profile thin --check
```

Open `/hooks` in Codex to review and trust the user entries. Before resuming
edits that require leases, verify the pre-edit hook for `apply_patch` is
present and trusted. `--check` verifies the file only. Codex skips untrusted
hooks. See [plugin hook discovery and trust](https://developers.openai.com/plugins/build/plugins#hooks).

- `thin` is the default **when running the installer**. It omits the per-tool
  activity ledger and rollups described in [check-ins](docs/check-ins.md).
- `python3 scripts/install_codex_hooks.py --profile full` adds that activity reporting.
- `python3 scripts/install_codex_hooks.py --profile off` removes UNITARES user
  hooks and preserves unrelated hooks. The installer refuses this when
  leases are required. Review affected entries in `/hooks` after any change.

On Windows, install Git for Windows with Git Bash and Python 3.12+ exposed to
Git Bash as `python3`. The hook wrapper fails visibly when Bash is unavailable;
with `UNITARES_FILE_LEASES_REQUIRED=1`, its PreToolUse path denies edits instead
of silently bypassing required leases.

### Hook behavior

With trusted hooks, `SessionStart` provides session context. `PostToolUse`
updates the identity and check-in cache for matching governance calls.
`PreToolUse` can inject the cached `client_session_id` into supported calls.
`Stop` can record one turn-level observation. The `full` profile also records
completed-tool activity.

The edit contract is also host-specific. Codex reports the canonical
`apply_patch` tool with a patch envelope in `tool_input.command`; it does not
send Claude's scalar `tool_input.file_path`. The adapter leases every path in
that envelope under the invocation's `tool_use_id`, records one local
milestone, and exits. It does not perform a synchronous per-edit governance
check-in. Codex Stop summaries read `last_assistant_message`; tool counts are
left unavailable rather than reported as zero. The synchronous Stop path caps
lazy onboarding at 5 seconds and its check-in at 13 seconds, leaving continuity,
outcome-helper, process, and cache overhead inside the 30-second hook deadline.

Codex's `SessionStart` event with `source: "compact"` continues the current
session, including compaction in the middle of a turn. The hook preserves the
existing binding guidance using the same exact slot lookup as later tool hooks,
including stable Codex fallback fields and a valid HOME mirror after a cwd
change. It does not mint a UUID or infer a lineage edge from compaction alone.
If the binding is missing, recover the session's known `client_session_id`;
another workspace slot is not proof of continuity. Startup, resume, and clear
events do not establish same-process continuity: a genuinely new driver still
onboards fresh and declares a verified predecessor when inheriting its work.
See the [Codex hook lifecycle](https://learn.chatgpt.com/docs/hooks#sessionstart).

## Optional sidecar

This plugin still optimizes for `explicit` agent-authored check-ins. If you
want adapter-like onboarding/check-in behavior from a client that cannot load
the Codex lifecycle hooks, run the sidecar and send governance REST tool calls
through it.

```bash
python3 scripts/identity_sidecar.py --server-url http://localhost:8767 --workspace "$PWD" --slot codex-local
```

Then read `http://127.0.0.1:8768/client-config?slot=codex-local` for the
slot-scoped MCP URL/header snippet to paste into clients that can use a URL MCP
server.

The sidecar wraps REST `/v1/tools/call` and minimal JSON-RPC MCP `/mcp/`
requests, lazily onboards when the slot has no cached `client_session_id`,
injects that session id into attribution-relevant governance calls, and provides
`/turn/checkin`, `/turn/stop`, and `/audit`. It is not a full streamable-MCP/SSE
transport proxy yet.

### Local and Non-Frontier Models

For local model runners, small hosted models, or any client that does not have a
trusted plugin/hook lifecycle, prefer the sidecar over raw direct MCP. Raw
MCP/REST is still the canonical server contract, but the runner should keep
UNITARES identity state out of the model prompt.

Recommended shape:

```text
local model
  -> runner/tool router
    -> sidecar REST or sidecar JSON-RPC MCP
      -> UNITARES server MCP/REST
```

Expose task-level operations to the model, such as `governance_checkin`,
`governance_state`, and `governance_review`. Let the sidecar or runner retain
the slot cache and inject process identity. Use raw direct MCP only when the
runner already has equivalent lifecycle handling or when an operator is
debugging the underlying protocol.

## Recommended Flow

1. Follow [First session](#first-session) for a fresh unbound process. Use the adapter instructions below for a supplied binding or conversation anchor.
2. Retain the current process's `client_session_id` if the agent manages it directly.
3. Do real work
4. Call `sync_state(...)` when there is meaningful agent state to report (usually at most once per assistant turn)
5. Call `identity(client_session_id=...)` (never with no arguments; trust it only when `identity_assurance.caller_proven` is true), `check_working_state()`, and `health_check()` when continuity or governance state looks wrong
6. Follow the bundled `unitares-governance:dialectic-reasoning` skill and call `dialectic(...)` when you need structured review

With Codex lifecycle hooks configured/trusted, the Stop hook emits one automatic
turn-stop interpretation. It is not agent-authored and does not make step 4
mandatory: manual `sync_state(...)` remains the right tool only for meaningful
agent-authored state. Lazy onboarding may also add a synthetic bootstrap row,
which is initialization rather than a real check-in. The repository's
`commands/` directory is a Claude Code surface; Codex plugins do not install
those custom slash commands.

The raw tool flow is:

1. When trusted hooks may supply a conversation anchor or an existing binding, make the first governance call a bare `start_session()` with no `force_new`, and let the hook or sidecar supply any anchor or existing binding. Sessions launched through `u-run` or the sidecar already have a binding the agent does not see and must not replace, so they skip `start_session`. `force_new=true` is only for a deliberate, operator-intended fresh identity as in [First session](#first-session).
2. Fresh process deliberately continuing an exited process's work: `start_session(force_new=true, parent_agent_id=<saved uuid>, spawn_reason="explicit")`. A saved uuid alone is co-location, not lineage
3. Same still-running process: do **not** call `start_session` again; use `sync_state(..., client_session_id=<current session id>)`
4. `sync_state()` when meaningful, usually at most once per assistant turn (`process_agent_update(...)` is the canonical equivalent)
5. Same live owner / proof-owned rebind only: `identity(agent_uuid=..., continuity_token=..., resume=true)`
6. `check_working_state()` for read-only state checks (`get_governance_metrics(...)` is the canonical equivalent)
7. `identity(client_session_id=...)` if continuity looks wrong (never with no arguments)
8. `health_check()` if the system itself may be part of the problem. Details need diagnostic access, normally a bound session with its `client_session_id`; otherwise the reply is a status summary

The automatic onboarding helper never promotes a cached UUID to a parent.
For a known handoff or dispatch, declare `parent_agent_id` and the actual
`spawn_reason` through `start_session`/`onboard`. A cache proves neither.
The startup hint uses the descriptive `new_session` default when a spawner
provides a parent but no usable reason; it does not guess `subagent`.

On servers with the agent-experience envelope enabled, friendly aliases lift
`next_action`, `state_summary`, `risk_summary`, `memory_suggestions`, and
`recovery_hint` when present. Read aliases (`check_working_state`,
`search_shared_memory`) omit the repeated canonical payload and flag
`raw_governance_available` with a hint. A routine `sync_state` proceed and a
plain fresh `start_session` omit it too and are marked
`response_shape: "routine"`. Read a new identity's uuid from `agent_uuid`.
Other responses may carry the payload under `raw_governance`, and
`response_mode="full"` (`verbosity="full"` on `check_working_state`) asks for
it. Treat `memory_suggestions` as optional retrieval prompts and
`recovery_hint` as the first recovery route when a response reports degraded or
paused state. Older compatibility surfaces may return the canonical payload
directly; in that case read the same fields where they already appear. If a
server does not know these aliases yet, use the canonical tool names shown in
parentheses.
When `search_shared_memory()` returns `low_confidence` or a `confidence_note`,
do not treat the surfaced rows as matches; open details or rephrase with better
terms before relying on them.

## Local Continuity Cache

This section applies to optional hook-managed caches. The default Codex plugin needs no local session file.

Preferred cache path:

- `.unitares/session-<slot>.json`

Flat `.unitares/session.json` is a legacy/shared artifact. `scripts/session_cache.py list --workspace "$PWD"` inventories slots, and `scripts/session_cache.py get session --slot=<slot>` reads one slot as lineage context only.

Shared helper:

- `scripts/session_cache.py`

Treat this as local runtime state, never as a source of truth over the server.
Workspace slot caches are lineage hints, not identity proof: their `uuid`,
`agent_id` and `display_name` can name a candidate predecessor, but any
process can write them. Proof of the current session is only the
`client_session_id` returned to this live process by its own
`start_session`/`onboard` response, or the binding a trusted hook injects for
this process: its exact host slot's binding, or the conversation anchor of an
anchored conversation. Never copy a `client_session_id` out of a slot cache
read, another slot, or the inventory. When this process has no known binding,
bind as step 1 of the raw tool flow above says when using hooks. See [First session](#first-session) for hook-free use.

Do not persist `continuity_token` in this cache. v2 slot caches are lineage and
transport-continuity hints only; a token belongs only to the live response that
returned it and to rare same-live-process proof-owned rebinds.

## Minimal Session Pattern

Typical session:

- start or declare lineage with `start_session(...)`
- do meaningful work
- make an agent-authored check-in only when meaningful
- when hooks are active, let Stop record its own observation without echoing it
- diagnose only when needed

Do not treat every file edit, tool call, or user message as a governance start.

## What to Watch

- `uuid`: identity anchor, not ownership proof
- `continuity_token`: short-lived ownership proof for same-owner rebinding, not indefinite cross-process resume
- `client_session_id`: in-session transport continuity metadata
- `parent_agent_id`: lineage declaration for a fresh process continuing prior work
- `session_resolution_source`: if this falls back to a weak source, inspect `identity(client_session_id=...)` and start a fresh session only when the process contract calls for one
- `identity_assurance`: strong is better than implicit

Use the local audit when continuity looks suspicious:

```bash
python3 scripts/audit_identity_contract.py --workspace "$PWD" --log-tail 200
```

It checks the neutral cache and check-in log for token-at-rest violations, empty
identity stubs, weak resolution sources, and floor/failure log statuses.

To assemble a read-only handoff brief for an exited predecessor before declaring `parent_agent_id`:

```bash
python3 scripts/reconstruct_predecessor.py --workspace "$PWD"
```

Run `scripts/reconstruct_predecessor.py --workspace "$PWD" --json` (or pass `--agent-id <uuid>`, `--slot <slot>`, or `--exclude-slot <current-slot>` once your fresh session has already written its own cache slot) to inspect `host_session` transcript pointers, recent check-ins and `git=` workspace breadcrumbs, existing successor warnings, open/superseded findings, dialectic reviews, and graded outcomes in one pass.

## Codex Skills And Tools

- `unitares-governance:governance-lifecycle` skill plus `start_session(...)` for onboarding and declared lineage
- `sync_state(...)` for meaningful milestones
- `identity(client_session_id=...)`, `check_working_state()`, and `health_check()` for diagnosis
- `unitares-governance:dialectic-reasoning` skill plus `dialectic(...)` for structured review

## Claude Note

Claude hooks remain supported in this repo, but they are an adapter convenience, not the canonical UNITARES workflow. The server is the source of truth; the client should stay thin.
