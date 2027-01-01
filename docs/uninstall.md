# Uninstall and clean up

Removing the plugin removes its skills and MCP connection. For Claude Code,
start plain `claude` without the optional launcher. Separately installed user
or project hooks remain active until removed.
It does not touch the governance server: identities, check-ins and knowledge
graph entries the plugin recorded stay in the server's records. Files the hooks
wrote on your machine also stay until you remove them.

## Remove the plugin from each host

**Claude Code.** Run inside Claude Code:

```text
/plugin uninstall unitares-hooks@unitares-governance
/plugin uninstall unitares-governance@unitares-governance
/plugin marketplace remove unitares-governance
```

The first line applies only if you installed the optional hooks plugin; it
must go before the plugin it depends on. From a terminal,
`claude plugin uninstall <name>@unitares-governance` does the same. Start a new session afterwards.

If you followed [Server connections](configuration.md#server-connections) and
registered a separate authenticated server with Claude, uninstalling the plugin
leaves that registration and its bearer header in place. Remove it under the
name you registered it with, which `claude mcp list` shows:

```bash
claude mcp list
claude mcp remove <name>            # add --scope local|user|project if it is in several
```

Then unset `UNITARES_HTTP_API_TOKEN` if nothing else uses it (see
[Remove local state](#remove-local-state)).

**Codex.**

```bash
codex plugin remove unitares-governance@unitares-governance
codex plugin marketplace remove unitares-governance
```

If you installed user-level Codex hooks via `scripts/install_codex_hooks.py`,
remove them cleanly while leaving unrelated user hooks in `$CODEX_HOME/hooks.json`
(default `~/.codex/hooks.json`). If `UNITARES_FILE_LEASES_REQUIRED=1` is set in
your shell, unset it first or pass `--force`:

```bash
python3 scripts/install_codex_hooks.py --profile off
```

If you followed [Server connections](configuration.md#server-connections) and
registered your own server, remove that too, along with the table that
disabled the bundled transport in `~/.codex/config.toml`:

```bash
codex mcp remove unitares
```

```toml
# delete from ~/.codex/config.toml
[plugins."unitares-governance@unitares-governance".mcp_servers.unitares]
enabled = false
```

Setups made before the server was renamed use `unitares-governance` in place of
`unitares` in both.

**Antigravity.** Run `python3 scripts/install_agy_hooks.py --profile off` (unset
`UNITARES_FILE_LEASES_REQUIRED` first or pass `--force` if mandatory leases are
enabled), or manually delete the top-level `"unitares-governance"` entry from
`~/.gemini/config/hooks.json` and leave the other hook groups in place. Then
remove the plugin checkout the entries pointed at, if you no longer need it.

## Remove local state

These are left behind on purpose, because the plugin cannot tell whether
another host or another UNITARES tool still uses them.

- **`<project>/.unitares/`** in each project where a host ran with the plugin.
  It holds session caches and markers, and carries `client_session_id` values.
  It ignores itself through its own `.gitignore`; delete the directory when the
  plugin is gone. If you committed it before that `.gitignore` existed, also
  remove it from the index with `git rm -r --cached .unitares`.
- **`~/.unitares/`** holds the hook logs (`checkins.log`, `hook-skips.log`,
  `session-start.log`), `hook-reports/` (or `UNITARES_HOOK_REPORT_DIR`),
  `skills-cache/` and `file-lease-state/`. Other UNITARES tools, including a
  server run on the same machine, can write here too. Delete the whole
  directory only if this plugin was the only UNITARES software on the machine;
  otherwise remove just the entries named above.
- **`~/.config/unitares/secrets.env`** (or the file pointed to by
  `UNITARES_SECRETS_ENV`), if you created it only for the plugin's
  lease-plane bearer.
- **Environment variables** you exported for the plugin, such as
  `UNITARES_SERVER_URL`, `UNITARES_HTTP_API_TOKEN`, `LEASE_PLANE_BASE_URL`,
  `LEASE_PLANE_BEARER_TOKEN` and
  `UNITARES_FILE_LEASES_REQUIRED`, in your shell profile.

A file lease an edit held when you uninstalled expires on its own after
`UNITARES_FILE_LEASE_TTL_S` (30 seconds by default), so nothing needs to be
released by hand.
