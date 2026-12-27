# Adapter Notes

How each client connects to a running UNITARES governance server. Adapters are a
convenience layer — the server is the source of truth and the client stays thin.
For env-var configuration see the [Configuration section of the README](../README.md#configuration).

## Boundary with `unitares-host-adapter`

This repo owns Claude/Codex plugin packaging, hook scripts, shared guidance, and
the generic identity sidecar. The Hermes-native lifecycle binding does **not**
live here; it lives in [`unitares-host-adapter`](https://github.com/CIRWEL/unitares-host-adapter)
as `unitares_host_adapter.bindings.hermes` and is loaded by a thin Hermes user
plugin at `~/.hermes/plugins/unitares`.

A direct Hermes MCP server entry is a third surface: it exposes callable
UNITARES tools, but it does not add lazy onboarding or automatic turn check-ins
unless the Hermes plugin/host-adapter layer is also enabled.

## Host Hook Contract

Hook intent is shared; wire payloads and execution policy are not. Every
host-dependent hook command must receive its host explicitly. Hook code must
normalize that host's payload before invoking shared lease, cache, or
governance behavior. It must never infer the host from whichever fields happen
to be present.

| Concern | Claude Code | Codex |
| --- | --- | --- |
| Manifest | `hooks/claude-hooks.json` | `hooks/codex-hooks.json` |
| Session-end matcher | Claude wildcard | Codex reason `other` |
| Edit matcher | `Edit\|Write\|MultiEdit` | canonical `^apply_patch$` |
| Edit input | scalar `tool_input.file_path` (or legacy `path`) | patch envelope in `tool_input.command` |
| Edit identity | required `tool_use_id`; uncorrelatable legacy events do not lease | required `tool_use_id`; subagents can share the parent `session_id` |
| Governance rewrite | known Claude/legacy aliases; `updatedInput` without a permission decision; slot-authority foreign-proof denial across `INJECT_SUFFIXES` (exempting host-marked subagent events: `agent_id` / `UNITARES_ORCHESTRATED_SUBAGENT=1`, and deliberate live-slot child/co-resident `client_session_id` proofs recorded by `post-identity`) | canonical `unitares-governance` alias only; rewrite plus required allow only for anchored lifecycle, check-in, and read-only diagnostics, with the same slot-authority foreign-proof denial across `INJECT_SUFFIXES` (shared-`session_id` children or live-slot deliberate mints without `agent_id` / `UNITARES_ORCHESTRATED_SUBAGENT=1` first mint via `spawn_reason` in `subagent`/`dispatch`/`dialectic_reviewer`/`explicit`/`compaction` or `parent_agent_id` so `post-identity` records their `client_session_id`; unrecorded foreign `client_session_id` or `continuity_token` values are denied) |
| Configuration precedence | explicit environment, then `defaults.env` fallback | explicit environment, then `defaults.env` fallback |
| Post-edit policy | synchronous lease release alongside asynchronous local milestone plus optional watcher/auto-checkin | synchronous and bounded; lease cleanup plus local milestone only |
| Long-turn liveness | Stop and edit-threshold lifecycle signals | every completed PostToolUse receipt updates a local, identity-free slot ledger |
| Identity response | asynchronous; commits only against the exact PreToolUse cache-generation snapshot | synchronous; uses the same tool-scoped generation guard |
| Workspace briefing | dirty sibling worktrees, opt-out available | skipped to preserve the synchronous SessionStart budget |
| Session end | sub-second best-effort lease cleanup; Stop owns governance delivery | bounded lease cleanup only; Stop owns governance delivery |
| Stop response | `last_assistant_message`; tool count is unavailable | `last_assistant_message`; tool count is unavailable |
| Stop network budget | asynchronous; 10s onboard and 20s check-in defaults | synchronous; onboard capped at 5s and check-in capped at 13s inside the 30s hook |
| Lazy identity defaults | `claude-<workspace>`, model type `claude-code` | `codex-<workspace>`, model type `codex` |

`scripts/edit_hook_event.py` owns edit normalization. A Codex patch may name
multiple add/update/delete/move paths; all are leased as one batch, while the
milestone counter advances once for the tool invocation. Lease state and
holder identity are scoped by `tool_use_id`, because concurrent tools can share
a host session id. Missing-ID edit events fail open by default (or block when
leases are configured as required) and never release session-wide lease state.
`scripts/stop_hook_event.py` owns Stop summary
normalization and never fabricates a tool count for either current host
payload. Legacy Claude `final_text`/`tool_calls` input remains accepted for
older installations. Antigravity Stop identity recovery and `test_outcomes.py`
require owner-only non-group/world-writable (`mode & 0o022 == 0`) app-data
transcript files; when a host runs under `umask 002` with a shared primary
group, recovery fails closed as inconclusive (suppressing auto-onboarding to
avoid minting a duplicate identity over an unreadable transcript) and records a
diagnostic in `~/.unitares/checkins.log` (or `UNITARES_CHECKIN_LOG`).

Claude may run network-bearing post hooks asynchronously. Codex does not
currently support async command handlers, so synchronous edit hooks have a
six-second manifest timeout and stricter internal deadlines. Turn-level Codex
governance remains the Stop hook's responsibility, not PostToolUse's. The broad
Codex PostToolUse activity hook is a deliberately narrower sensor: it performs
only a bounded local ledger update and never writes to an agent trajectory or
to the identity-free dark-session floor.

That provenance boundary is ontological, not just operational. An explicit
`sync_state` is agent-authored proprioceptive state. A Stop summary is a
hook-derived `substrate_interpretation` associated with the bound process. The
local activity ledger says only that the host delivered a completed
PostToolUse event for the slot. It contains no UUID, client session binding,
tool content, EISV, verdict, intent, or semantic progress claim. Tool-free
sampling and a single long-running tool call remain invisible until another
host event or Stop. An App Server/SDK event observer plus a dedicated
host-observation sink is the better integration when the orchestrator owns
Codex directly and needs complete central lifecycle telemetry.

Identity tools (`onboard`, `start_session`, `identity`, and `bind_session`) are
paired across PreToolUse and PostToolUse by `tool_use_id`. PreToolUse reserves
the next workspace generation plus a persistent HOME-level authority sequence;
PostToolUse consumes that one-shot token and commits only if no later identity
invocation, cache write, or clear superseded it while the call was in flight.
Missing IDs or snapshots fail closed for cache mutation. The authority record
at `~/.unitares-cache-authority/session-<slot>.json` also marks the optional
HOME mirror invalid before mutation, so a failed mirror write or clear cannot
revive stale identity through PWD fallback.

The shared onboarding helper labels its automatic fresh-mint calls with
`onboard_origin="harness_backstop"` and anchored orchestrator resumes with
`onboard_origin="orchestrated_resume"`. If the server reports that value back,
the helper preserves it in the slot cache and its result. Ordinary
agent-authored `onboard` / `start_session` tool calls are not rewritten by the
plugin; the server classifies their absent marker as `agent`. This provenance
is operational observability only, not identity proof or an authorization
signal. The server's companion `onboard_origin_basis` distinguishes an
explicit adapter marker from that unmarked-call default; analytics should
treat the default cohort as inferred rather than verified authorship. Deploy
this marker-producing helper before the Core consumer during a staged upgrade.

The helper's fresh mints also declare which vendor session the identity lives
in: `host_session = {harness, session_id, workspace}`. `session_id` is the
host's own session id taken unchanged from the hook payload (`session_id`, or
Antigravity's `conversationId`), never the cache slot, which can be a hashed
fallback; without one nothing is declared. `workspace` is the directory the
session resumes from. The server stores it once on the new identity so a
reader such as a hub can offer to resume that session (Core interface contract
2.2.0). Orchestrated resumes never send it. It is descriptive context only. A
Core server older than 2.2.0 ignores the unknown field, so the deploy order
does not matter.

Claude's `PermissionDenied` event covers auto-mode classifier denials, not
manual permission-dialog denials, deny-rule matches, or a PreToolUse denial.
Failed edit execution is released by `PostToolUseFailure`; a synchronous
`PostToolBatch` cleanup covers leases left by the other completed-batch denial
paths, but releases only the exact `tool_use_id` values present in that batch.
SessionEnd and the lease TTL remain the interruption backstops. Stop is only a
turn boundary and never releases session-wide lease state because a sibling or
background edit may still be running under the same `session_id`.

Current Codex invokes PostToolUse only after a successful `apply_patch`, so a
failed or denied patch is not counted as an edit. Successful patches release
through a dedicated synchronous handler that is independent of the local
milestone pipeline. Codex exposes no matching failure hook today: a failed
patch's pre-acquired lease is released at SessionEnd or by the default
30-second TTL, and an immediate in-turn retry can therefore briefly encounter
its own still-active lease. Session-wide Stop cleanup remains intentionally
unsafe because concurrent tools and subagents can share the same `session_id`.
Denied or failed Codex check-ins are reclaimed by exact session slot at Stop;
an age-based snapshot prune covers crashes without deleting another live
workspace session's revision marker.

Claude plugin-provided SessionEnd hooks share a 1.5-second host budget; a
plugin manifest timeout does not enlarge it. SessionEnd therefore performs
only a bounded cleanup attempt. Abrupt shutdown may leave a lease until its
short TTL expires, while the preceding Stop event remains the final governance
delivery path.

Antigravity emits synchronous `PreToolUse` and `PostToolUse` per-edit lease hooks
(`hooks/agy-hooks.json`, covering `edit_file`, `write_file`, `write_to_file`,
`replace_file_content`, and `multi_replace_file_content`, including failed
completions) and exposes no `SessionEnd` hook event today, so cancelled or crashed
Antigravity edits rely on the default 30-second TTL backstop.

The same pre-edit hook reads file claims, which agents make with the `file_claim`
tool, and adds a notice when someone else has claimed the file. It never blocks.
Claude and Codex show the notice to the agent beside the edit's result;
Antigravity receives it as the `reason` of an `allow`, and its documentation does
not say whether the agent sees that. SessionEnd releases the claims of a Claude
or Codex session; Antigravity's end by release or expiry. The plugin adds the
session's identity to `file_claim` on Claude and Antigravity. On Codex a rewrite
would also approve the call, so the agent passes `client_session_id` itself.

Lifecycle hooks may release resources owned by their exact host event, but they
must not run `git stash`, `git reset`, `git checkout`, or `git clean`. A host
session can share a worktree with subagents and other clients, so SessionEnd is
not evidence that all dirty Git state belongs to the exiting process.

Milestone updates use a bounded cross-process lock. Manual check-ins snapshot
the milestone revision in PreToolUse under `tool_use_id`; PostToolUse resets
only that revision. An edit that lands while the governance call is in flight
therefore remains pending for the next check-in instead of being erased.
Slot-scoped session-cache merges likewise hold a stable sidecar lock across
their complete read/validate/write transaction, so concurrent identity and
check-in hooks cannot overwrite one another's fields.
Claude edit-threshold check-ins also acquire one expiring workspace delivery
claim before HTTP, preventing concurrent asynchronous hooks from submitting
the same threshold crossing twice without holding the milestone lock on I/O.
Operator environment values, including `0` and `off` kill switches, always
take precedence over values sourced from `config/defaults.env`. The deliberate
exception is `UNITARES_FILE_LEASES_REQUIRED`: when truthy, its fail-closed
policy takes precedence over `UNITARES_FILE_LEASES_ENABLED=0`, so contradictory
configuration enables lease enforcement rather than silently bypassing it.

## Claude

The current Claude adapter includes session-start, pre-edit, post-edit, and session-end hooks. Those hooks should be treated as an adapter convenience, not the canonical governance policy. In particular, frequent file writes should not automatically be interpreted as meaningful governance events.

The pre-edit hook acquires a BEAM file lease before Edit/Write/MultiEdit. Missing lease-plane configuration fails open by default, while real `held_by_other` contention blocks the edit with a visible explanation. Successful and failed edit events release their tool-scoped lease; completed-batch, Stop, SessionEnd, and TTL cleanup cover denials or interruptions that do not expose a matching post-tool event.

Workspace Watcher integration is disabled by default. Enabling it requires
`UNITARES_WATCHER_ENABLED=1`, an explicit `UNITARES_WATCHER_AGENT` path for
lifecycle surfacing, and an explicit executable `UNITARES_WATCHER_HOOK` for
edit scanning. The plugin never discovers or auto-runs a repository-local
watcher. SessionStart reads the complete unresolved backlog without mutation;
UserPromptSubmit records a delivery receipt under a stable `host:worktree`
audience, so Claude and Codex cannot consume each other's notification.
The configured Watcher must support `--audience`; land/deploy the companion
UNITARES Watcher receipt change before enabling these hooks. Remove any legacy
host-global Watcher surface/chime hooks when enabling the plugin path, or the
same host can receive one migration-time duplicate.

The `session-start` hook remains read-only: it tells the agent to call `start_session(force_new=true)` before substantive work. By default, an agent that has not onboarded by the end of the turn gets identity-free floor observations. Set `UNITARES_AUTO_ONBOARD=on` to have `post-stop` use `scripts/onboard_helper.py` to lazily mint a fresh, slot-scoped identity and emit the normal `turn_stop` summary under it; legacy `UNITARES_DISABLE_AUTO_ONBOARD=1` forces it off.

For the full Claude check-in trigger contract, see [check-ins.md](./check-ins.md).

The `pre-governance-call` hook stamps `knowledge`, `store_finding` and
`leave_note` calls (the knowledge tools whose MCP schema keeps runtime
provenance) and any knowledge-family target of `use_tool`, with the model
that made it. A call whose action is a known read (`search`, `get`, `list`,
`details`, `stats`, `audit`, `notices`) that nothing can override (a direct
`knowledge` call, or a `use_tool` knowledge target without `kwargs`, by its
named or alias action) is left untouched: the server would
discard the stamp, and a rewrite can cost an auto-mode retry. The server records the stamp where the call
creates a row and ignores it on a read or an edit, so the hook needs no copy
of the server's action routing. Only the arguments the call itself carries
(and, for `use_tool`, its target's `arguments`) are stripped and stamped: the
server takes runtime provenance from those alone and drops any copy inside a
`kwargs` wrapper, so a wrapper can neither override the stamp nor stand in
for one, and the hook leaves wrappers exactly as sent.

The model comes from the transcript entry holding the call's `tool_use_id`,
the assistant message that issued it: that message's `model` is sent as
`runtime_provenance` (`harness_reported`, `exact`, channel
`host_hook_payload`), the model in effect for that call after a `/model`
switch or an automatic fallback too. A call carrying `agent_id` whose own
transcript exists (`<session>/subagents/agent-<agent_id>.jsonl`, under real
directories opened as descriptors) is looked up there and marked
`execution_scope="subagent"` with its `subagent_type`, because the row is
attributed to the driver identity whose session it shares. Without that file
it is not taken for a subagent (other in-process agents carry `agent_id`
too) and gets no model. The hook does not run on native Windows at all (the
injector needs `fcntl`), so neither the stamp nor the removal of caller
claims applies there. When the entry is not in the transcript yet (it is
written asynchronously), no model is sent rather than one taken from an
older message. Model fields the caller put on the call are always removed,
even when the lookup fails, so an agent cannot claim a harness-reported
model. A transcript file (and a subagent's session and `subagents`
directories) is opened without following a symlink or blocking, and only
the last 2 MiB is read; ancestor directories are resolved normally. Nothing here touches identity or the slot cache.
The stamp is the harness's best report of the model, not proof: tool
arguments are written by the agent, and an agent set on misreporting its own
model can still reach the field by routes this hook does not rewrite (the
identity sidecar, REST, or a call Claude replays without the hook's rewrite
in auto mode). The field is display only; nothing reads it to decide
anything. `scripts/write_model_stamp.py` holds the rules.

## Codex

Codex and ChatGPT support should stay minimal and explicit:

- package shared skills through `.codex-plugin/plugin.json`
- document manual command flows for agents that can use them
- treat `.unitares/session-<slot>.json` as the neutral local continuity cache; flat `.unitares/session.json` is legacy/read-only
- use `scripts/session_cache.py` as the shared cache helper across adapters
- acquire per-file leases for the canonical `apply_patch` payload without treating an edit as a governance check-in
- keep synchronous PostToolUse work local and bounded; use Stop for the turn-level substrate check-in
- when Watcher is explicitly enabled, normalize multi-file `apply_patch` into
  one scalar Edit envelope per path and deliver findings under a stable
  `codex:worktree` audience

On Windows, command hooks require Git Bash and Python 3.12+ exposed inside Git
Bash as `python3`. Required lease mode emits a deny envelope when Bash itself is
missing instead of silently continuing the edit. On every host, a missing
Python interpreter or lease helper exits with the PreToolUse blocking code when
required mode is enabled.

If you want adapter-like onboarding/check-in behavior from Codex, run the sidecar
(below). The full Codex/ChatGPT quickstart lives in [CODEX_START.md](../CODEX_START.md).

## Sidecar

For clients without lifecycle hooks, run the local identity sidecar and send
governance REST tool calls through it:

```bash
export UNITARES_SIDECAR_CAPABILITY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export UNITARES_SIDECAR_STARTUP_SECRET="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
python3 scripts/identity_sidecar.py \
  --server-url http://localhost:8767 \
  --workspace "$PWD" \
  --slot codex-local \
  --port 8768
```

For full local isolation on POSIX hosts, pass an absolute `--unix-socket <path>`
(or set `UNITARES_SIDECAR_SOCKET`) instead of `--port`: the sidecar creates any
missing parent directories with `0o700` permissions, refuses pre-existing parent
directories that have group/world access bits (without mutating them), refuses
symlinks, binds a `0o600` `AF_UNIX` socket atomically under a restrictive umask,
and unlinks it on exit. Clients (`u-run` and `scripts/sidecar_client.py`) verify
the socket metadata, parent directory safety, and connected peer UID
(`LOCAL_PEERCRED` on macOS, `SO_PEERCRED` on Linux) before presenting
`UNITARES_SIDECAR_CAPABILITY`.

Every operational route, including `/health`, requires
`Authorization: Bearer $UNITARES_SIDECAR_CAPABILITY`. The capability is bound
to the sidecar's configured slot; request headers and bodies cannot switch the
server to another slot. The unauthenticated `/startup-proof` route returns only
a challenge-bound HMAC so wrappers and `scripts/sidecar_client.py` can
authenticate a TCP listener before sending that bearer. A request that asks for
`Connection: keep-alive` gets its proof connection held open for one more
request, so the caller can send the bearer on the connection that proved itself.
On loopback TCP, `BoundedThreadingHTTPServer` enforces a tight pre-auth
request-line and header deadline (`AUTH_HEADER_DEADLINE = 1.0s`, escalating to
`REQUEST_READ_DEADLINE = 10.0s` only after capability authentication succeeds)
and caps concurrent pre-auth connections with a separate admission semaphore
(`max_preauth = min(8, max(1, max_workers // 4))`, released immediately once
capability auth passes or the connection closes) so slow unauthenticated
clients cannot exhaust authenticated worker capacity. TCP loopback still
traverses the kernel accept queue before capability authentication; use
`--unix-socket` (`0o600`) when full local isolation from other local users is
required. Run a separate sidecar with separate secrets for each concurrently
managed process.

Phase 1 is a dependency-free sidecar, not a full streamable-MCP/SSE
implementation. It wraps REST `/v1/tools/call` and minimal JSON-RPC MCP
`/mcp/` requests, lazily onboards a slot when needed, injects
`client_session_id` into attribution-relevant governance calls, forces
`force_new=true` for bare `onboard` / `start_session`, stamps the slot cache
after check-ins, and exposes `GET /audit`.

The sidecar checks exactly the call it forwards. Before any check it reads a
tool name the way the server does (an `mcp_unitares_` or
`mcp__<server>__` prefix, case and surrounding space are removed) and merges
`kwargs` wrappers (an object or a JSON-object string, up to four levels,
inner keys winning) into the arguments; it then forwards that canonical name
and those flat arguments, for the `use_tool` target too. A call it cannot
read that way (another `mcp_` prefix, a `kwargs` value that is not an
object, `use_tool` invoking `use_tool`, an unreadable `tools/call`, or a
repeated `tools/call` id in a batch) is refused with 409.

A slot that already names an identity keeps it on tool calls (REST
`/v1/tools/call` and `/mcp/` `tools/call`). On a bound slot the sidecar
forwards an `onboard`, `start_session` or `identity` call only as a resume of
the bound identity: `force_new` absent or `false`, `resume` absent or `true`,
no `parent_agent_id` or `spawn_reason`, and the bound `client_session_id`
(for `identity`, the bound `agent_uuid` also serves). Everything else,
including any proof for another identity, is refused with 409 before any
upstream call. It refuses identity tools sent through `use_tool` and never
mints a `spawn_reason=subagent` identity. It persists only
successful replies for the bound identity, and binds an empty slot only from a
reply that carries a session id. A
binding marked `prior_process` is not used as proof and refuses identity calls
until the slot is cleared. A long-lived slot such as `--slot codex-local`
therefore stays on its first identity across client sessions. To switch, clear
the slot with
`python3 scripts/session_cache.py clear session --workspace "$PWD" --slot codex-local`
or start a sidecar on a new `--slot`.

`POST /session/start` (used by `u-run`) is a re-onboard route: it mints a
fresh identity for the slot and replaces the binding. On a slot whose
protected binding names an identity, or whose protected binding exists but
cannot be read, it is refused with 409 unless the request body carries
`replace_existing: true` (the JSON boolean; `"true"` or `1` do not count).
An empty slot is onboarded as before. `u-run` sends the flag on its own start
call, because it owns the session it starts, including on a reused `--slot`.
The flag is an accident guard, not an authority boundary: every holder of the
sidecar capability, including every process under `u-run`, can send it and
replace the binding. The check and the onboard are not one transaction: two
concurrent `/session/start` calls on an empty slot can both pass the check and
both mint, and the later one can replace the earlier binding. Two concurrent
first mints into an empty slot through tool calls are also not serialized:
only one reply is persisted, but both identities exist on the server.

Useful endpoints:

- `GET http://127.0.0.1:8768/client-config` for an authenticated MCP/client snippet
- `POST http://127.0.0.1:8768/v1/tools/call` with `{"name": "...", "arguments": {...}}`
- `POST http://127.0.0.1:8768/mcp/` for JSON-RPC MCP requests; `tools/call` is intercepted and other JSON requests pass through
- `POST http://127.0.0.1:8768/turn/checkin` with `response_text`, `complexity`, and an optional `confidence`. Omit `confidence` unless the caller is stating an agent-authored belief: the server mints a tactical prediction from any value supplied and scores it into the calibration curve, so a placeholder becomes a forecast nobody made.
- `POST http://127.0.0.1:8768/turn/stop` for an end-of-turn check-in
- `GET http://127.0.0.1:8768/audit?log_tail=200` for bounded local cache/log contract findings

Pass the bearer header on each request. The generated client snippet includes
it and names the configured slot. If `--slot` is omitted, the sidecar uses a
workspace-derived default slot.

### Plain CLI wrapper (`u-run`)

Use `scripts/u-run` when a runtime exposes neither lifecycle hooks nor an HTTP
client integration point:

```bash
scripts/u-run --class goose -- goose run --recipe review.yaml
```

The first `--` separates wrapper options from the child command. `u-run` then:

1. reuses a healthy sidecar only after proving the transport — a
   challenge-response using `UNITARES_SIDECAR_STARTUP_SECRET` on loopback TCP,
   or fail-closed socket validation (`0o600`, current UID, non-symlink
   `S_ISSOCK`) when `--sidecar-socket` / `UNITARES_SIDECAR_SOCKET` is set —
   then verifies that the process holds the separate
   `UNITARES_SIDECAR_CAPABILITY`; otherwise it starts one with fresh random
   secrets and owns its cleanup;
2. creates one unique slot (or uses an explicit `--slot`) and calls
   `/session/start` once with `replace_existing: true`, which writes
   `.unitares/session-<slot>.json`;
3. exports `UNITARES_SERVER_URL`, `UNITARES_SIDECAR_SLOT`,
   `UNITARES_SIDECAR_CAPABILITY`, `UNITARES_SIDECAR_CLIENT` (path to
   `scripts/sidecar_client.py`), and `UNITARES_MODEL_TYPE` to the child, plus
   `UNITARES_SIDECAR_URL` and `UNITARES_SIDECAR_STARTUP_SECRET` in TCP mode or
   `UNITARES_SIDECAR_SOCKET` in Unix domain socket mode;
4. forwards `SIGINT`, `SIGTERM`, and `SIGHUP` to the child process group and
   preserves the child's shell exit status; and
5. submits one `/turn/stop` check-in from observed wall time and exit status,
   always labeled `epistemic_class="substrate_interpretation"` and with no
   confidence field. If the listener does not prove the startup secret again
   within 0.5 s (or the Unix socket fails validation), or the check-in fails,
   the check-in is skipped with a warning and the child's exit status is still
   returned.

Each request `u-run` sends with the capability (`/health`, `/session/start` and
`/turn/stop`) goes on the same connection as a fresh startup challenge over TCP
(or over the validated `0o600` Unix domain socket), so a process that takes over
the port later does not receive it from `u-run`. Child processes should talk to
the sidecar through `scripts/sidecar_client.py` (exported in
`UNITARES_SIDECAR_CLIENT`, usable as a Python module or CLI via `call <tool>`
and `post <path>`), which performs the same `_proven_exchange` HMAC
startup-secret challenge before sending `UNITARES_SIDECAR_CAPABILITY` over TCP
or validates and connects over `UNITARES_SIDECAR_SOCKET` in UDS mode. Plain HTTP
clients that bypass `sidecar_client.py` over loopback TCP send the capability
without proving the listener first. A sidecar started by an earlier plugin
version closes the proof connection; restart it before reusing it with this
`u-run`.

The exit complexity proxy is intentionally small and inspectable: `0.30` base,
up to `0.35` over the first hour of observed runtime, plus `0.20` for a nonzero
exit, capped at the same `0.85` ceiling used by hook-derived summaries. It is a
substrate interpretation of process shape, not a claim about task success or
the agent's internal state.

Class selection is deliberately explicit. Passing `--class X` uses exactly
`X`; omitting it uses the neutral literal `u-run`. The wrapper never guesses a
calibration class from the command name, process name, or working directory.
Configuration defaults to `UNITARES_SERVER_URL` and `UNITARES_SIDECAR_URL`, or
to `http://localhost:8767` and `http://127.0.0.1:8768` respectively; pass an
absolute `--sidecar-socket` or set `UNITARES_SIDECAR_SOCKET` to use an
owner-only Unix domain socket instead of loopback TCP (an explicit CLI
`--sidecar-url` overrides env `UNITARES_SIDECAR_SOCKET`).

### Repo Boundary

The sidecar belongs in this repo while it remains a generic client facade. It is
integration code: local cache management, lifecycle convenience, redaction, and
REST/MCP proxying. The UNITARES server repo remains the source of truth for
identity semantics, governance policy, storage, and tool schemas.

Do not create a separate sidecar repo just to support local models. Local and
non-frontier model runners should route through the sidecar when they cannot
load a richer plugin, because the sidecar keeps process identity out of prompt
context and normalizes the model-visible response. A separate repo becomes
worth considering only if the sidecar grows independent packaging, nontrivial
runtime dependencies, or host-specific lifecycle bindings comparable to
`unitares-host-adapter`.

Raw direct MCP/REST remains available for advanced clients and operator
debugging. If a client uses raw direct calls in normal operation, its runner must
own the same responsibilities the sidecar owns here: private session retention,
identity injection on write calls, no proof material in prompts/logs, and
check-ins after meaningful work.

For clients that accept a URL MCP server, point them at
`http://127.0.0.1:8768/mcp/` only when they use JSON request/response MCP. The
generated `GET /client-config` response includes the URL, `X-UNITARES-Slot`
header, and a minimal `mcpServers` snippet. If a client requires streamable
HTTP/SSE semantics, use the upstream governance MCP endpoint until the sidecar
grows that transport path.
