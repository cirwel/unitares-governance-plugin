# Check-In and Host-Evidence Triggers

All clients start hook-free. Call `sync_state` directly at meaningful
milestones. Automatic events below require the [Claude Code hooks plugin or launcher](../README.md#optional-claude-code-hooks),
[optional Codex hooks](../CODEX_START.md#optional-codex-hooks) or
[optional Antigravity hooks](../README.md#optional-antigravity-hooks).
Codex per-tool activity and rollups require the `full` profile.

The adapters emit canonical `process_agent_update` calls at semantic trigger
points. `session-start` is deliberately read-only: it checks server
reachability, points the agent at the `governance-fundamentals` and
`governance-lifecycle` skills (both hosts load them on demand), and prompts the
agent to call `start_session(force_new=true)` / `onboard(force_new=true)` itself
only when no identity is cached for this fresh process. If automatic onboarding
is enabled and no identity is bound, `post-stop` can onboard a slot-scoped identity
before emitting `turn_stop`; if that fails, it records an identity-free floor
observation instead. Once a process is bound, later turns continue via
`client_session_id` and `sync_state()` rather than fresh onboarding.

An agent calls `sync_state()` at meaningful milestones. At Stop, the optional Codex hooks may add
one automatic `substrate_interpretation` for the completed turn. If lazy
onboarding was needed, initialization may also create a synthetic bootstrap
row. Only `sync_state()` with `epistemic_class=agent_report` is an agent-authored
check-in; neither the Stop summary nor bootstrap is agent speech. An identity
with only those automatic rows must not be presented as a continuously running
agent.

| Trigger | Hook script | Frequency | `metadata.event` |
|---|---|---|---|
| Claude turn ends | `post-stop` | per Claude turn | `turn_stop` |
| Codex turn ends | `post-stop` | per Codex turn | `turn_stop` |
| Edit threshold crossed | `post-edit` | every N edits or T seconds | `auto_edit` |

Codex has distinct signal classes. They should not be counted as if they
were the same measurement:

| Signal | Producer | Storage path | What it measures |
|---|---|---|---|
| Explicit `sync_state` | agent, usually zero or one per turn | identity-bound state row (`agent_report` default) | agent-authored proprioceptive state |
| `turn_stop` | Stop hook, once per completed turn | identity-bound state row (`substrate_interpretation`) | automatic host interpretation of the completed turn (includes lock-free `git=<branch>@<sha>(...)` workspace state when inside a git repo) |
| Bootstrap | lazy onboarding / explicit initial state | synthetic identity-bound state row | initialization only; excluded from real-check-in counts |
| PostToolUse activity | PostToolUse hook | local `~/.unitares/codex-activity/` ledger | completed-tool events received for one Codex slot |
| Bounded activity rollup | detached per-slot worker | identity-bound `audit.events` host observation | a counter/time-window summary of completed-tool receipts |
| Optional host heartbeat | detached per-slot worker | identity-bound `audit.events` host observation | only that the hook's parent PID was observed alive |

The `turn_stop` git breadcrumb probes with `GIT_OPTIONAL_LOCKS=0`, `-c core.fsmonitor=false -c core.untrackedCache=false -c protocol.ext.allow=never`, and `--ignore-submodules=all`, stripping inherited `GIT_*` overrides so it targets only the host workspace (`CLAUDE_PROJECT_DIR`/`$PWD` for Claude, `$PWD` for Codex, declared `workspacePaths` only for Antigravity). It reports `(+A,-B,conflict=U,dirty=N|clean)` status tokens, sanitizes branch names (remember branch names travel to the governance server in bound check-ins), is omitted from identity-free `/v1/substrate/observe` floor observations, and can be disabled with `UNITARES_STOP_GIT_PROBE=0`.

The full profile includes the local activity observer. SessionStart does not launch its
worker. The synchronous PostToolUse hook does no network I/O: after a completed
tool event, it updates the ledger, ensures one detached worker exists for the
slot, and returns. The worker emits an activity rollup after 25
completed tools or 30 active minutes, no more often than every 10 minutes. The
rollup writes only its factual counter window to the legacy runtime-named audit
sink. It never calls `process_agent_update`, increments governance check-in
counts, writes EISV, or proves that the agent is currently sampling.

Hook-parent heartbeats are disabled by default. Codex desktop can use one
long-lived app-server PID as the parent of hooks from multiple chats, so that
PID is not a per-chat or per-agent runtime witness. Operators may opt in with
`UNITARES_CODEX_HOST_HEARTBEATS=on`; those rows are explicitly scoped as
`hook_parent_process_liveness`, never extend an identity session, and never
mark an agent or slot active. A synchronous hook cannot truthfully identify a
model that is currently sampling or a tool that has not yet completed.

The worker is per-slot, PID-start guarded, detached from hook latency, uses a
neutral home working directory, and polls no more than once every five minutes
by default. It stops at SessionEnd, when the hook-parent PID exits, or after one
hour without a completed-tool receipt. That idle bound prevents a shared host
PID from keeping orphaned slot workers alive indefinitely. The synchronous
PostToolUse path uses a cached worker-token verification window instead of
spawning `ps` for every completed tool.

Host observations also carry the Codex model as descriptive context and an
execution-mode pair: `execution_mode` plus `execution_mode_source`. Codex's
documented hook payload does not currently identify scheduled tasks, and model
names such as `gpt-5.4` are not launch-mode proof. The worker therefore emits
`unknown` / `unspecified` unless an execution-specific environment sets
`UNITARES_CODEX_EXECUTION_MODE=interactive|automation|ephemeral`, or a future
hook payload provides an explicit mode. An environment classification is
labeled `explicit_env`; a host-provided classification is labeled
`hook_payload`.

Neither host signal writes to `/v1/substrate/observe`; that endpoint remains the
coverage-gap floor for sessions that never onboarded. Disable the whole bridge
with `UNITARES_CODEX_LIVENESS=off` or only network scheduling with
`UNITARES_CODEX_RUNTIME_OBSERVATIONS=off`. Tune the thresholds through
`UNITARES_CODEX_ROLLUP_TOOLS`, `UNITARES_CODEX_ROLLUP_SECS`,
`UNITARES_CODEX_ROLLUP_COOLDOWN_S`, and
`UNITARES_CODEX_RUNTIME_IDLE_EXIT_S`. Heartbeat opt-in uses
`UNITARES_CODEX_HOST_HEARTBEATS` and `UNITARES_CODEX_HEARTBEAT_SECS`.

This hook path is a diagnostic bridge for the packaged Codex client. If a
custom orchestrator owns Codex App Server or the Codex SDK, prefer its native
turn/item event stream and post the same identity-bound host observations to
`/v1/runtime/observe`. The route name is retained for compatibility; it is not
a claim that the observation represents continuous agent runtime.

At Stop, Codex also forwards counts from structured `item_completed` records
in the hook-named rollout, after matching its session metadata to this slot.
Command exit codes and MCP error flags supply outcomes; printed tool text does
not. Nested commands and MCP calls in code mode are counted once, without also
counting their `response_item` wrapper. Unsupported older rollouts produce no
reading. Unknown terminal statuses are counted in `tool_unknown_status_delta`,
and incomplete coverage sets `window_truncated`; neither is reported as success.
Only counts and provenance leave the machine. The cursor advances before
delivery, so retries cannot double-count a window but a failed delivery loses
that window. `UNITARES_TOOL_OUTCOMES=off` disables this collection. These
unscored host observations remain separate from EISV and prediction outcomes.
Delivery follows the main check-in and uses a two-second HTTP timeout on Codex.
The initial metadata line is bounded to 1 MiB and the event window to 8 MiB;
an unreadable session header or absent first-turn boundary produces no reading.
Items flushed after Stop are collected at the next Stop; without one, that
final tail is unavailable.

Identity-bearing emissions share one helper (`scripts/checkin.py`) that:
- Applies secret-pattern redaction to `response_text` before POST
- Truncates `response_text` to 512 chars
- Logs one status line per attempt to `~/.unitares/checkins.log`
- Returns fire-and-forget: never raises or makes hook failure user-visible

Codex identity tools may arrive at the hook boundary as `mcp__unitares__...`,
`mcp__unitares-governance__...` or `mcp__unitares_governance__...` (Codex can
rewrite `-` to `_`), depending on the configured server name. All three exact
names are captured into the same slot-scoped cache, so a later Stop hook reuses the
explicit identity instead of lazily minting a second one.

`session-end` is deliberately not a third check-in trigger. Claude gives
plugin-provided SessionEnd hooks a shared 1.5-second budget, so that hook only
attempts bounded lease cleanup: it releases this session's file leases and,
when the slot cache holds a `client_session_id`, makes one bounded
`agent(action="release_presence")` request so a successor can declare this
session as parent right away. That request sends no check-in. The preceding
`post-stop` call owns final governance delivery; an abrupt shutdown can leave
a lease only until its short TTL expires.

## Kill switch

`UNITARES_CHECKINS=off` in the environment suppresses every plugin-emitted
check-in, identity-free substrate observation, and identity-bound host
observation.

For a single check-in trigger, use the configuration your host loads.
The optional Claude Code launcher reads `hooks/claude-hooks.json`; the
`unitares-hooks` plugin always carries the whole list.
If you installed [optional Codex hooks](../CODEX_START.md#optional-codex-hooks),
remove only the unwanted UNITARES trigger from `$CODEX_HOME/hooks.json`
(normally `~/.codex/hooks.json`). Review affected entries in `/hooks` afterward.
The installer copies definitions from `hooks/codex-hooks.json`. Editing that
template alone leaves installed hooks unchanged. Reinstalling a profile
restores its triggers.

## Diagnosing check-in behavior

```bash
tail -f ~/.unitares/checkins.log
```

Expected line format:
```
2026-04-17T02:45:12Z | slot=abc12345 | event=turn_stop | uuid=86ae619f | status=sent | latency_ms=42
```

Statuses: `sent` (accepted by governance), `fail` (POST failed — see `err=...`),
`floor_sent`/`floor_fail` (identity-free Stop floor observation),
`skip_kill_switch` (suppressed by `UNITARES_CHECKINS=off`), and `error`
(client-side exception; caller passed garbage values). Lines with
`event=anchor_bind` say what the Stop hook did with an orchestrated thread
anchor: `anchor_resumed`, `anchor_minted`, `anchor_bound`, `anchor_bind_fail`
or `anchor_unbound` ([orchestrators](./orchestrators.md#when-nothing-binds-it)).

## Protective audit

Run the local identity-contract audit when check-ins look wrong, before shipping
adapter changes, or from a lightweight monitor:

```bash
python3 scripts/audit_identity_contract.py --workspace "$PWD" --log-tail 200
```

The audit checks slot-scoped session caches and the hook diagnostic log without
contacting the governance server. Hard failures include non-empty
`continuity_token` at rest, unreadable session JSON, and session caches with no
`uuid` or `client_session_id`. Warnings include flat legacy `session.json`, weak
`session_resolution_source` values such as `ip_ua_fingerprint`, and log statuses
like `floor_sent`, `floor_fail`, `fail`, or `error`. Use `--log-tail N` or
`--since 24h` for operational monitoring, `--json` for monitor output, and
`--fail-on-warning` when warnings should break CI.

## Strict thread-anchor canary

Before changing the Discord/dispatch thread identity path or advancing a
`STRICT_IDENTITY_REQUIRED` rollout, run the thread-anchor contract canary:

```bash
python3 scripts/dev/strict_thread_anchor_contract.py --json
```

That local mode checks the plugin envelope only: a thread
`UNITARES_CLIENT_SESSION_ID` is forwarded only when the orchestrated marker is
present, and a bare anchor falls back to fresh minting. To probe a live strict
governance server, add `--live`:

```bash
python3 scripts/dev/strict_thread_anchor_contract.py \
  --live \
  --server-url "http://127.0.0.1:8767" \
  --json
```

Live mode writes a unique canary identity. It asserts the full boundary: a bare
`agent:/thread-*` resume miss returns `lineage_declaration_required`, while
`orchestrated=true` first-binds and a second turn resumes the same UUID.

## HTTP authentication

Set `UNITARES_HTTP_API_TOKEN` when the governance REST surface requires a
Bearer token. Check-ins, skill fetches, onboarding, the identity sidecar, and
identity-free floor observations forward the non-empty value in the
`Authorization` header. The bundled Claude MCP transport never sends it. Current Claude hook payloads identify that plugin server as
`plugin_unitares-governance_unitares`. Codex hook payloads use the
bare `unitares` alias, or `unitares-governance` (`unitares_governance` in
code-mode calls) for a server registered under the older name.

The bundled Codex transport is deliberately unauthenticated localhost and has
no `bearer_token_env_var`. For hosted or authenticated governance, disable the
bundled entry and add a separate authenticated server under the exact bare
alias:

```toml
# ~/.codex/config.toml
[plugins."unitares-governance@unitares-governance".mcp_servers.unitares]
enabled = false
```

```bash
codex mcp add unitares \
  --url "${UNITARES_SERVER_URL%/}/mcp/" \
  --bearer-token-env-var UNITARES_HTTP_API_TOKEN
```

Then add `tool_timeout_sec = 600` to that server's
`[mcp_servers.unitares]` table in `~/.codex/config.toml`; see
[Tool-call time limits](configuration.md#tool-call-time-limits).

For hosted governance, set the client variable to one token accepted by the
server's `UNITARES_MCP_BEARER_TOKENS` allowlist; do not expose the full
server-side allowlist to clients. Leaving the variable unset preserves the
unauthenticated local behavior for REST helpers and Claude; it is also the
expected state for Codex's bundled localhost transport.

## Upgrading Claude Code

After updating the plugin, start a fresh session. Earlier versions could load
hooks automatically. To keep automatic triggers, turn on the [optional hooks](../README.md#optional-claude-code-hooks).
If you used `UNITARES_SERVER_URL` to change the bundled connection, follow
[Server connections](configuration.md#server-connections) before making calls.
