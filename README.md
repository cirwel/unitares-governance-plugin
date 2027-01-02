# UNITARES for Claude Code, Codex, Antigravity, and ChatGPT

[![CI](https://github.com/cirwel/unitares-governance-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/cirwel/unitares-governance-plugin/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.4.125-blue.svg)](.claude-plugin/plugin.json)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

**Connect once over MCP. Every client starts hook-free.** Agents can search
shared findings, request reviews, report outcomes and call `sync_state` at a
milestone. No client-specific hook configuration or polling service is needed.

The [UNITARES server](https://github.com/cirwel/unitares) keeps the shared
record. The plugin adds skills and a local MCP connection for Claude Code and
Codex. Antigravity and other MCP clients can connect directly. ChatGPT needs a
reachable endpoint.

## What you get

- **Shared findings.** Search earlier work and save corrections for the next
  session, even when it runs in a different client.
- **Session continuity.** Before the first write in a fresh, unbound process,
  call `start_session(force_new=true)` once. Keep the returned `client_session_id`
  and pass it on later calls. See [Core workflow](#core-workflow).
- **Review and outcomes.** Request a review and record observed results.
- **File coordination.** If the server lists `file_claim`, use it to share
  edit plans. Claims are advisory. [Edit leases](https://github.com/cirwel/unitares/blob/master/docs/manual/02-install.md#file-claims-and-edit-leases)
  work independently. Server 5.2.0 offers leases by default and predates
  `file_claim`. Enable [optional hooks](#what-runs-automatically) in each client
  to block covered edits while another session holds a lease. Shell commands
  and plain MCP sessions skip that check.

Want to see UNITARES before running a server? Watch the
[recorded example](https://cirwel.github.io/unitares/demo.html).

## Install

**Choose one connection per client.** For direct MCP, set the command to
`uvx` with one argument, `unitares`. The first local client starts the server
on demand. Later clients share it. See the [per-client commands](https://github.com/cirwel/unitares#install).

For the bundled Claude Code or Codex connection, start `uvx unitares` separately
or use [Docker](https://github.com/cirwel/unitares/blob/master/docs/manual/02-install.md#on-a-server).
The plugin connects to `http://localhost:8767/mcp/`. The dashboard is at
`http://localhost:8767/dashboard`. Skip any prompt to register a second
connection for that client. Only optional hooks need the
[host prerequisites](#host-prerequisites).

### Claude Code

Run inside Claude Code:

```text
/plugin marketplace add cirwel/unitares-governance-plugin
/plugin install unitares-governance@unitares-governance
```

Start a new session. The plugin loads skills and [local MCP](.mcp.json).
No hook setup is required.

**Upgrading from a version with automatic hooks?** The plugin stops loading
its bundled hooks. Existing user and project hooks stay in place. If you
depend on automatic edit leases or session injection, turn on the
[optional hooks](#optional-claude-code-hooks) before resuming that work.
The bundled MCP connection now stays on localhost even if `UNITARES_SERVER_URL`
is set. For another port, a remote server or authentication, first
[disable the bundled entry and register your own](docs/configuration.md#server-connections).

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

Keep your own entry if you use a custom endpoint, authentication or on-demand
startup. Disable the plugin entry in `/mcp`. If using optional hooks, name
your own server `unitares` or `unitares-governance` so they recognize it.

#### Optional Claude Code hooks

The hooks report each turn to UNITARES, put the session ID on UNITARES calls,
take file leases on covered edits and guard pushes to merged branches
([What runs automatically](#what-runs-automatically)). A turn report becomes
a check-in only in a bound session; automatic onboarding is off unless you
[turn it on](#configuration). To turn the hooks on for every session in every
project, install the second plugin in this marketplace on macOS, Linux or WSL:

```bash
claude plugin install unitares-hooks@unitares-governance
```

Add `--scope project` to turn them on for one project only.

It carries only the [hook list](plugins/unitares-hooks/hooks/hooks.json). Each
hook runs the matching script from your installed `unitares-governance`
plugin: updating that plugin updates what the hooks do, and updating
`unitares-hooks` updates which events run them. Installing it also installs
and enables `unitares-governance`, and Claude Code does not load it while
that plugin is disabled. Turn the hooks off with
`claude plugin disable unitares-hooks@unitares-governance`.

For a single session instead, run this from your project with a trusted
checkout of this repository:

```bash
python3 /path/to/unitares-governance-plugin/hooks/claude_with_hooks.py
```

The launcher passes the [hook template](hooks/claude-hooks.json) through
[Claude Code's `--settings` option](https://code.claude.com/docs/en/cli-reference)
for that session. It preserves your working directory and writes no settings.
Use plain `claude` next time to skip these hooks. Use one route: the launcher
with the hooks plugin enabled, or another copy in user or project settings,
runs every hook twice. For a custom MCP endpoint, configure
[matching hook URLs](docs/configuration.md#server-connections).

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
`http://localhost:8767/mcp/`. It ignores URL and bearer-token environment
settings. For a hosted or authenticated server, or a local one on
another port, follow [Server connections](docs/configuration.md#server-connections)
to disable the bundled transport and register your own `unitares` server.
If you are updating from a version that named it `unitares-governance`, see
[Moving from the old Codex server name](docs/configuration.md#moving-from-the-old-codex-server-name).

### Antigravity

For MCP tools alone, run this once. No hook installer is needed.

```bash
agy mcp add unitares uvx unitares
```

#### Optional Antigravity hooks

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

Hooks also start Python with `-I`, so modules in the project directory,
`PYTHONPATH` and the other `PYTHON*` variables, and user site-packages never
load code into a hook's Python. A package installed with `pip install --user`
is therefore not available to hooks.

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

These events require optional hooks. Without them, agents call tools
directly and retain their own session ID. No background process infers a
milestone check-in. With [Claude Code](#optional-claude-code-hooks),
[trusted Codex](CODEX_START.md#optional-codex-hooks) or
[Antigravity hooks](#optional-antigravity-hooks), coverage varies by host.
For covered edits, an unavailable lease service allows edits by default.
`UNITARES_FILE_LEASES_REQUIRED=1` makes the hook deny them in that case.
It cannot enforce leases in sessions without hooks.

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

With hooks enabled, automatic onboarding defaults to **off**. Set `UNITARES_AUTO_ONBOARD=on` to
let hooks create a slot-scoped identity when none is bound (conditionally at
`SessionStart` for eligible new Claude Code or Codex sessions while
`UNITARES_EAGER_BIND` is `on`—the default—with `Stop` as fallback; dispatched
children with `UNITARES_PARENT_AGENT_ID` bind explicitly or at `Stop`; see
[Configuration](docs/configuration.md) for all skip conditions). Otherwise an
unbound session can produce identity-free observations.

With edit hooks installed, lease checks default to enabled. Missing or unreachable lease infrastructure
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

A chat bridge can use MCP directly. If it launches a new process every turn
and needs one UNITARES identity per conversation, enable the optional
[thread binding workflow](docs/orchestrators.md). For Claude Code, the bridge
runs both launchers from a trusted checkout, using a stable conversation ID.

```bash
scripts/thread-anchor-exec "$THREAD_ID" -- python3 hooks/claude_with_hooks.py -p "$PROMPT"
```

The first launcher names the conversation. The second enables the hooks that
pass that name to `start_session()`. Plain `claude` leaves these hooks off.

For Hermes Agent, register MCP once.

```bash
hermes mcp add unitares --command uvx --args unitares
```

The separate [Hermes adapter](https://github.com/cirwel/unitares-host-adapter)
is optional and adds lifecycle events.

## Setup check (`doctor`)

Check the plugin files, server health and local cache hygiene without changing
settings or printing tokens. The server probe follows `UNITARES_SERVER_URL`.
If it points elsewhere, the report reminds you that bundled MCP still uses
localhost. Pass `--server-url` to test a specific server.

```bash
python3 scripts/doctor.py --workspace "$PWD"
```

Add `--check-hooks` to inspect hook prerequisites, Antigravity hook sync,
Codex receipts and the lease service. Use `--host claude|codex|agy` to narrow
those checks. The lease check also runs if you pass `--lease-url` or explicitly
enable or require edit leases. Pass `--no-network` for offline checks or `--json`
for machine-readable output.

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
