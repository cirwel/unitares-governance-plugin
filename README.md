# UNITARES for Claude Code, Codex, Antigravity, and ChatGPT

[![CI](https://github.com/cirwel/unitares-governance-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/cirwel/unitares-governance-plugin/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.4.110-blue.svg)](.claude-plugin/plugin.json)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

**Connect the coding agents you already use to a shared UNITARES record, so each session can see what the others found and what is still under review, and cooperating sessions avoid editing the same file at once.**

This plugin connects Claude Code, Codex, Antigravity, and ChatGPT to a
[UNITARES](https://github.com/cirwel/unitares) server that you run yourself:
accountability infrastructure for long-running AI agents. The server keeps the
shared record. The plugin supplies skills for Claude Code, Codex, and ChatGPT,
and a bundled MCP connection for Claude Code and Codex. **Codex is hook-free
by default.** Lifecycle hooks are available for Claude Code, Codex, and
Antigravity. Antigravity registers the UNITARES MCP endpoint separately, and ChatGPT
uses an existing endpoint or a generated package (see [Install](#install)).

## What you get

- **Edit leases (requires hooks).** Before an agent edits a
  file with a covered edit tool (`Edit`, `Write`, and `MultiEdit` in Claude
  Code, `apply_patch` in Codex, and the file-edit tools in Antigravity), a hook
  checks whether another cooperating session holds it, and a held file blocks
  the edit. Other tools and shell commands take no lease. If the lease service
  cannot be reached, or the edit carries no usable identifier, the edit goes
  ahead unless you set `UNITARES_FILE_LEASES_REQUIRED=1`.
- **Shared findings.** Agents search earlier work and save findings and
  corrections outside any one chat, so the next session, in any tool, starts
  from the current conclusion.
- **Session continuity.** Once a session has an identity (see
  [Configuration](#configuration)), hooks remember it locally and pass it on
  supported calls when they can tell which session is calling. The
  [adapter reference](docs/adapters.md) and [Codex quickstart](CODEX_START.md)
  say when a hook cannot, and what to do then. In Antigravity, an explicit bind
  is cached when the turn ends, so pass the `client_session_id` that
  `start_session` returned on follow-up calls in the same turn.
  In hook-free Codex and ChatGPT sessions, the agent keeps the returned
  `client_session_id` and passes it on later calls.
- **Review and outcomes.** Agents request review and record test or task
  results, so open objections and results survive restarts.

Want to see UNITARES before running a server? Watch the
[recorded example](https://cirwel.github.io/unitares/demo.html).

## Install

You need a running UNITARES server: `uvx unitares`
[on your own machine](https://github.com/cirwel/unitares/blob/master/docs/manual/02-install.md#on-your-own-machine),
or [Docker](https://github.com/cirwel/unitares/blob/master/docs/manual/02-install.md#on-a-server)
for a server other machines connect to. Either exposes MCP at
`http://localhost:8767/mcp/` and the dashboard at
`http://localhost:8767/dashboard`. Installing this plugin does not start a
server. Only clients running hooks need `python3` on the hooks' reset `PATH`
(see [Host prerequisites](#host-prerequisites)).

### Claude Code

Run inside Claude Code:

```text
/plugin marketplace add cirwel/unitares-governance-plugin
/plugin install unitares-governance@unitares-governance
```

Start a new session. The plugin registers its MCP client through
[`.mcp.json`](.mcp.json) and loads [Claude hooks](hooks/claude-hooks.json).
The bundled transport is unauthenticated and defaults to
`http://localhost:8767`. For a remote or authenticated deployment, disable it
and register an HTTPS MCP server as described in
[Server connections](docs/configuration.md#server-connections).

Claude Code names this plugin's tools
`mcp__plugin_unitares-governance_unitares__<tool>`. To stop approval
prompts for all of them, add this rule to `permissions.allow` in
`~/.claude/settings.json`:

```json
"mcp__plugin_unitares-governance_unitares__*"
```

That rule approves every tool on this server in every project, including the
ones that write (check-ins, findings, review requests). For narrower access,
list tools one at a time, for example
`mcp__plugin_unitares-governance_unitares__search_shared_memory`, or
put the rule in one project's `.claude/settings.json`.

Version 0.4.96 and earlier named this server `unitares-governance`, so their
tools began with `mcp__plugin_unitares-governance_unitares-governance__`.
Permission rules written for that name no longer match, including `deny` and
`ask` rules and whole-server rules with no tool part. In every settings file
that has one (user, project, `.claude/settings.local.json`, managed), change
`mcp__plugin_unitares-governance_unitares-governance` to
`mcp__plugin_unitares-governance_unitares` and keep the rest, so its scope stays
the same. If you had turned the plugin's server off in `/mcp`, turn off
`plugin:unitares-governance:unitares` in each of those projects.
If a `deniedMcpServers` entry blocks the old server by `serverName`, add one for
that new name before upgrading.
The hooks accept both names.

A rule written for a server you added yourself (for example
`mcp__unitares__*`) does not match the plugin's tools. With both your own entry
and the plugin installed, [Claude Code compares the two endpoints](https://code.claude.com/docs/en/mcp#scope-hierarchy-and-precedence):

- **Same URL as the bundled connection** (`http://localhost:8767/mcp/`, with or
  without the trailing slash): Claude
  Code connects once, using your entry. Tools keep your entry's name, so your
  rule applies and the plugin rule above matches nothing.
- **A different endpoint for the same server** (another host such as
  `http://127.0.0.1:8767/mcp/`, or the `uvx unitares` command): both
  connect, and every tool appears twice, once under each name.

Keep your own entry if it carries authentication or settings the bundled
connection lacks, and name it `unitares` or `unitares-governance`: the plugin's
hooks act only on server names they recognize, and under an unrecognized name
they skip session threading for its calls. Otherwise remove it and its rule. A `uvx unitares` entry was
also starting the server, and the plugin does not start one: after removing it,
type `uvx unitares` in a terminal, and again after the computer restarts.

If your local server is on another port (for example a Docker stack moved with
`GOVERNANCE_HOST_PORT` and `LEASE_PLANE_HOST_PORT`), set the base URLs in the
environment you start `claude` from. The MCP client and the hooks read
`UNITARES_SERVER_URL`; the hooks alone read `LEASE_PLANE_BASE_URL`:

```sh
export UNITARES_SERVER_URL=http://127.0.0.1:18767    # no /mcp/ suffix
export LEASE_PLANE_BASE_URL=http://127.0.0.1:18788
```

Hooks keep small session caches in `.unitares/` in your project; they carry
the session's `client_session_id`. When the plugin creates that directory it
also writes `.unitares/.gitignore` (`*`), so new caches stay out of your
commits. It keeps any `.gitignore` it finds there, only completing one that an
interrupted earlier write left partial, and an ignore rule does not untrack
files you committed before, so check `git status` if `.unitares/` already
existed.

### Codex

The default plugin provides MCP tools and skills without hook setup. With the
server running, you can ask Codex to search shared memory, start a session,
or check in at a milestone.

**Breaking change for users of bundled hooks.** Updating stops registering them.
If you rely on automatic edit leases, session ID injection, or turn summaries,
[install and verify user-level hooks](CODEX_START.md#optional-codex-hooks)
before resuming that work. Existing user-level hooks stay in place.

Add the marketplace from a terminal:

```bash
codex plugin marketplace add cirwel/unitares-governance-plugin
```

Open `/plugins` in Codex, install and enable **UNITARES Governance**, then
start a new session. If you already use a standalone `unitares` MCP connection,
keep just one connection. The [Codex quickstart](CODEX_START.md) covers both paths.

The bundled [Codex MCP transport](.codex-mcp.json) points to unauthenticated
`http://localhost:8767/mcp/`. It does **not** read the Claude transport's URL or
bearer-token settings. For a hosted or authenticated server, or a local one on
another port, follow [Server connections](docs/configuration.md#server-connections)
to disable the bundled transport and register your own `unitares` server.
If you are updating from a version that named it `unitares-governance`, see
[Moving from the old Codex server name](docs/configuration.md#moving-from-the-old-codex-server-name).

### Antigravity

Antigravity reads user-global lifecycle hooks from `~/.gemini/config/hooks.json`.
The Antigravity manifest ships at [hooks/agy-hooks.json](hooks/agy-hooks.json)
rather than `hooks/hooks.json` so it never collides with Claude Code's automatic
discovery of `hooks/hooks.json` alongside [`hooks/claude-hooks.json`](hooks/claude-hooks.json).

Install or sync the `"unitares-governance"` hook group (`SessionStart`,
`PreInvocation`, `PreToolUse` on `call_mcp_tool` and file edits, `PostToolUse`
lease release, and `Stop`) into `~/.gemini/config/hooks.json` without
disturbing other hook groups (rerun after updating this checkout, keeping
`--auto-onboard` if you opted into it):

```bash
python3 scripts/install_agy_hooks.py
```

Pass `--auto-onboard` to opt into lazy `Stop` backstop onboarding
(`UNITARES_AUTO_ONBOARD=on`), or `--check` (pair with `--check --auto-onboard`
when installed with `--auto-onboard`) to verify that
`~/.gemini/config/hooks.json` matches this checkout.

### ChatGPT

Build a hook-free portable package after registering the UNITARES MCP endpoint
in ChatGPT, or build a direct OAuth-DCR package for a hosted HTTPS endpoint:

```bash
python3 scripts/dev/build-chatgpt-plugin.py \
  --app-id plugin_asdk_app_REPLACE_ME \
  --output /absolute/path/to/unitares-chatgpt \
  --archive /absolute/path/to/unitares-chatgpt.zip
```

The generated package copies the canonical skills but never includes local
hooks, scripts, credentials, or skill attestations. ChatGPT therefore uses the
explicit lifecycle described by the server and skills. See the
[ChatGPT package guide](docs/chatgpt.md) for both connection modes and server
requirements.

### Host prerequisites

The following interpreter requirements apply only when running hooks.

Hooks reset `PATH` to `/usr/bin:/bin:/usr/sbin:/sbin` so a workspace directory
can never supply an interpreter, which means a Python installed elsewhere
(Homebrew, pyenv) is not the one they run. On macOS that is the Command Line
Tools Python: if `/usr/bin/python3 --version` fails, run
`xcode-select --install`. Windows also requires Git Bash from Git for Windows,
and hooks run inside it with the same reset `PATH`: a Python from the standard
Windows installer is outside it, so hooks find no `python3` unless one is
reachable from Git Bash's `/usr/bin`.

The host contracts in this repository were tested with Claude Code 2.1.220
and Codex CLI 0.146.0 (Antigravity hook contracts are not pinned to a specific
host build). See the [adapter reference](docs/adapters.md#host-hook-contract)
for the tested payloads and host-specific behavior.

## Core workflow

Use the bundled [lifecycle skill](skills/governance-lifecycle/SKILL.md) for the
current server contract. A normal session has a few meaningful checkpoints:

| Need | Tool or action |
|---|---|
| Bind a genuinely fresh, unbound process | `start_session(force_new=true)` once; retain the returned `client_session_id` |
| Continue a bound process | Reuse its `client_session_id`; trusted hooks can inject it |
| Recover earlier knowledge | `search_shared_memory`, then inspect the relevant findings |
| Preserve a finding or correction | `store_finding` / `update_finding`; search before adding duplicates |
| Report meaningful agent state | `sync_state` at a milestone or material change |
| Inspect current state | `check_working_state` |
| Request structured review | `request_review` |
| Record an observed outcome | `record_result` |

A new user message is not a new process. If your host has already bound this
session or supplied a governance resume anchor, follow that binding rather
than minting another identity. A genuinely new process gets its own identity;
declare `parent_agent_id` only for a real dispatch or handoff. A saved UUID or
shared workspace alone proves neither ownership nor lineage.

Check in when there is meaningful state to report. Findings, reviews, and
outcomes have their own records; a turn ending is not evidence that a task is
complete. Supply confidence only for a genuine forecast. If a response asks
for recovery, follow its stated next step. For continuity problems, use
`identity(client_session_id=...)`; for server problems, use `health_check`,
which returns a status summary to callers without diagnostic access.

## What runs automatically

With the host hooks enabled and, in Codex, trusted:

| Event | Plugin behavior |
|---|---|
| Session start | Surface lifecycle guidance and local continuity context |
| File edit | Acquire and release file leases through the separate lease plane; record local milestones |
| Completed tool call | Maintain host-specific continuity and observation records; Codex receipts are not check-ins |
| Turn stop | May emit an automatic `substrate_interpretation` (with a lock-free `git=` workspace breadcrumb when applicable), separately labeled from an agent-authored check-in |
| Shell push | Guard against pushing more work onto a branch whose PR is already merged or closed |

Before picking up an interrupted session's work from a fresh process, run `scripts/reconstruct_predecessor.py --workspace "$PWD"` (optionally `--agent-id <uuid>`, `--slot <slot>`, `--exclude-slot <current-slot>`, or `--json`) to gather a read-only handoff brief covering `host_session` pointers, recent check-ins, existing successors, open/superseded findings, dialectic reviews, and graded outcomes.

Claude also supports asynchronous edit check-ins. Codex does not make
synchronous per-edit governance check-ins. The [check-in reference](docs/check-ins.md)
documents triggers, provenance, diagnostics, and the `UNITARES_CHECKINS=off`
kill switch.

## Configuration

Automatic onboarding defaults to **off**. Set `UNITARES_AUTO_ONBOARD=on` to
let hooks create a slot-scoped identity when none is bound (conditionally at
`SessionStart` for eligible new Claude Code or Codex sessions while
`UNITARES_EAGER_BIND` is `on`—the default—with `Stop` as fallback; dispatched
children with `UNITARES_PARENT_AGENT_ID` bind explicitly or at `Stop`; see
[Configuration](docs/configuration.md) for all skip conditions). Otherwise an
unbound session can produce identity-free observations.

Edit leases default to enabled. Missing or unreachable lease infrastructure
fails open unless `UNITARES_FILE_LEASES_REQUIRED=1`; an actual conflicting
lease can deny an edit. These settings and the full environment table live in
[Configuration](docs/configuration.md).

## Other clients

For a runner without native lifecycle hooks, the bundled
[sidecar](docs/adapters.md#sidecar) retains slot identity and injects it into
governance calls. It supports REST and a minimal JSON-RPC MCP interface; it is
not a full streamable-MCP/SSE proxy.

For a plain CLI, run the process wrapper from this checkout:

```bash
scripts/u-run --class goose -- goose run
```

The wrapper manages a sidecar for the child and records an exit observation
from wall time and exit status. See [the wrapper guide](docs/adapters.md#plain-cli-wrapper-u-run).

For a chat bridge or orchestrator that starts a new CLI process for every
turn, start each turn through the thread launcher so the conversation keeps one
identity:

```bash
scripts/thread-anchor-exec <thread-id> -- claude -p "$PROMPT"
```

The launcher names the conversation. The identity is bound when the agent
calls `start_session()`, or by the hooks when the launcher is given `--bind`. See
[chat bridges and orchestrators](docs/orchestrators.md).

Hermes-native lifecycle bindings live in
[`unitares-host-adapter`](https://github.com/cirwel/unitares-host-adapter).
Adding a direct MCP connection to Hermes exposes tools but does not by itself
install lifecycle automation.

## Setup check (`doctor`)

Verify `/usr/bin/python3`, plugin manifests, Antigravity hook sync, server `/health`,
lease-plane `/v1/health`, Codex hook receipts, and local `.unitares/` cache hygiene
in one read-only command (never prints tokens or raw session IDs):

```bash
python3 scripts/doctor.py --workspace "$PWD"
```

Pass `--host claude|codex|agy` to scope host checks, `--no-network` for offline
checks, or `--json` for machine-readable output (e.g.
`scripts/doctor.py --workspace "$PWD" --no-network --json`).

## Codex hook report

The optional Codex hooks record a local receipt when a command starts and
when it finishes. A hook-free install produces no new receipts. To see the
most recently observed session, run from this checkout or the installed plugin
directory:

```bash
python3 scripts/hook_invocations.py report --latest
```

Use `--session-id ID` for a specific Codex session, or add `--json` for a
machine-readable report. Receipts live under `~/.unitares/hook-reports/` with
hashed session names and contain only hook name, plugin version, hook-definition
hash, direct hook code hash, timing, and outcome. Set `UNITARES_HOOK_REPORT_DIR`
to move the directory.

`fired` means the plugin's reporting runner recorded a start. `skipped` counts
only hooks that explicitly report an internal no-op. `timed_out` means the
runner's deadline expired before Codex's outer hook deadline. `failed` means a
nonzero child exit or a failure to launch the hook.
`incomplete` means a start receipt has no end receipt yet; an active hook,
host kill, host timeout, and crash cannot be distinguished. Codex may skip
untrusted or unmatched hooks without invoking the runner, so this report cannot
count those skips or prove that every configured hook ran.

## Documentation

| Guide | Read it for |
|---|---|
| [Codex quickstart](CODEX_START.md) | Setup, explicit workflow, and continuity caches |
| [ChatGPT package](docs/chatgpt.md) | Build a hook-free portable plugin for a registered app or hosted OAuth MCP server |
| [Configuration](docs/configuration.md) | Authentication, remote servers, environment variables, and kill switches |
| [Adapter reference](docs/adapters.md) | Host contracts, Claude/Codex differences, sidecar, and wrapper |
| [Check-ins](docs/check-ins.md) | Automatic versus agent-authored records, triggers, logs, and upgrades |
| [Skills](skills/) | Lifecycle, state estimation, dialectic review, shared knowledge, and integration guidance |
| [Claude commands](commands/) | `/governance-start`, `/checkin`, `/diagnose`, `/dialectic`, and `/dialectic-respond`; these commands are not installed by Codex |
| [Documentation index](docs/README.md) | Design rationale and the full documentation map |
| [Contributing](CONTRIBUTING.md) | Validation, branch/PR workflow, and verified canonical skill mirrors |

## Scope and limits

Governance readings estimate state; they do not establish task correctness or
prove that a pause improves outcomes. See the server's
[evidence and limits](https://github.com/cirwel/unitares/blob/master/docs/EVIDENCE_AND_LIMITS.md).
The plugin keeps agent-authored reports, automatic observations, and actual
outcomes distinguishable. Runtime policy, thresholds, and persistence remain
in [`cirwel/unitares`](https://github.com/cirwel/unitares).

## Development

Changes, including documentation, use a fresh branch and PR. Run the required
checks from this checkout:

```bash
./scripts/dev/lint-command-cache-contract.sh
./scripts/dev/lint-doc-drift.sh
python3 scripts/dev/lint-doc-command-examples.py
./scripts/check-skill-freshness.sh
python3 -m pytest
```

Shared skills are mirrored from canonical UNITARES content; use the verified
mirror workflow described in [Contributing](CONTRIBUTING.md) for those changes.

## License

Apache License 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
