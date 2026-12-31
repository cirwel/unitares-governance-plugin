"""The optional unitares-hooks plugin runs the main plugin's hooks and nothing else."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "unitares-hooks"
RENDER = ROOT / "scripts" / "dev" / "render-claude-hooks-plugin.py"
RUNNER_PREFIX = 'exec "${CLAUDE_PLUGIN_ROOT}/runner/run-hook" '


def _tracked(prefix: str) -> set[str]:
    out = subprocess.run(["git", "ls-files", prefix], cwd=ROOT, capture_output=True, text=True, check=True)
    return set(out.stdout.split())


def test_hook_list_and_version_are_rendered_from_the_claude_template():
    result = subprocess.run([sys.executable, str(RENDER), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_every_handler_goes_through_the_plugins_runner():
    hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text())["hooks"]
    commands = [h["command"] for groups in hooks.values() for g in groups for h in g["hooks"]]
    assert len(commands) > 10
    assert all(c.startswith(RUNNER_PREFIX) and "CLAUDE_PLUGIN_ROOT" not in c[len(RUNNER_PREFIX):]
               for c in commands)


def test_marketplace_lists_the_hooks_plugin_after_the_main_plugin():
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    names = [p["name"] for p in market["plugins"]]
    assert names == ["unitares-governance", "unitares-hooks"]
    entry = market["plugins"][1]
    assert entry["source"] == "./plugins/unitares-hooks"
    # The version lives only in the plugin's manifest, and components only on disk.
    assert set(entry) <= {"name", "description", "author", "source", "category"}


def test_hooks_plugin_carries_only_its_hook_list_and_runner():
    assert _tracked("plugins") == {
        "plugins/unitares-hooks/.claude-plugin/plugin.json",
        "plugins/unitares-hooks/runner/find_main_plugin.py",
        "plugins/unitares-hooks/runner/run-hook",
        "plugins/unitares-hooks/hooks/hooks.json",
    }
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    assert manifest["name"] == "unitares-hooks"
    # Claude Code installs the main plugin with this one and skips this one
    # while the main plugin is disabled.
    assert manifest["dependencies"] == ["unitares-governance"]
    assert set(manifest) <= {"name", "description", "version", "dependencies", "author", "homepage",
                             "repository", "license", "keywords"}
    # Files in a plugin's bin/ would be bare commands in the agent's shell.
    assert not (PLUGIN / "bin").exists()
    assert os.access(PLUGIN / "runner" / "run-hook", os.X_OK)


# --- the runner, in a stand-in Claude Code plugins root ---------------------------


def _install(tmp_path: Path, entries=None, *, marketplace="market", main_version="9.9.9"):
    plugins = tmp_path / "plugins root"
    main = plugins / "cache" / marketplace / "unitares-governance" / main_version
    (main / ".claude-plugin").mkdir(parents=True)
    (main / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "unitares-governance"}))
    (main / "hooks").mkdir()
    # Stands in for the main plugin's runner: report what it was handed.
    (main / "hooks" / "run-hook.cmd").write_text(
        'printf "root=%s\\n" "$CLAUDE_PLUGIN_ROOT"\nprintf "args=%s\\n" "$*"\n'
        'printf "ppid=%s\\n" "$PPID"\nprintf "stdin=%s\\n" "$(cat)"\n')
    hooks = plugins / "cache" / marketplace / "unitares-hooks" / "1.0.0-abc"
    shutil.copytree(PLUGIN, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    if entries is None:
        entries = [{"scope": "user", "installPath": str(main), "version": main_version}]
    (plugins / "installed_plugins.json").write_text(json.dumps(
        {"version": 2, "plugins": {f"unitares-governance@{marketplace}": entries}}))
    return hooks, main


def _run(hooks: Path, *args, env=None, stdin="payload"):
    full = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_", "UNITARES_"))}
    full.update(env or {})
    return subprocess.run([str(hooks / "runner" / "run-hook"), *args], input=stdin, env=full,
                          capture_output=True, text=True, timeout=30)


def _report(result) -> dict:
    return dict(line.split("=", 1) for line in result.stdout.splitlines())


def test_runner_hands_the_hook_to_the_installed_main_plugin(tmp_path):
    hooks, main = _install(tmp_path)
    result = _run(hooks, "pre-edit", "--host", "claude", env={"CLAUDE_PLUGIN_ROOT": str(hooks)})
    assert result.returncode == 0, result.stderr
    report = _report(result)
    assert Path(report["root"]) == main.resolve()
    assert report["args"] == "pre-edit --host claude"
    assert report["stdin"] == "payload"
    # The hook replaces the runner, so the main runner still sees the host as its parent.
    assert report["ppid"] == str(os.getpid())


def test_runner_in_a_checkout_uses_that_checkout():
    found = subprocess.run([sys.executable, str(PLUGIN / "runner" / "find_main_plugin.py"), str(PLUGIN)],
                           capture_output=True, text=True, check=True)
    assert Path(found.stdout.strip()) == ROOT


@pytest.mark.parametrize("entries", [
    [],
    [{"scope": "user", "installPath": "/elsewhere/unitares-governance/9.9.9"}],
    [{"scope": "project", "projectPath": "/another/project", "installPath": "MAIN"}],
    "not a list",
])
def test_runner_does_nothing_without_a_usable_main_plugin(tmp_path, entries):
    hooks, main = _install(tmp_path, entries=[])
    record = hooks.parents[3] / "installed_plugins.json"
    data = json.loads(record.read_text())
    if isinstance(entries, list):
        entries = [dict(e, installPath=str(main)) if e.get("installPath") == "MAIN" else e for e in entries]
    data["plugins"]["unitares-governance@market"] = entries
    record.write_text(json.dumps(data))
    result = _run(hooks, "post-stop", "--host", "claude", env={"CLAUDE_PROJECT_DIR": str(tmp_path)})
    assert result.returncode == 0
    assert result.stdout == ""
    assert "unitares-governance plugin was not found" in result.stderr


def test_a_recorded_path_outside_this_marketplaces_cache_is_never_run(tmp_path):
    hooks, main = _install(tmp_path)
    # A complete, valid-looking main plugin, recorded at a path outside the cache.
    elsewhere = tmp_path / "elsewhere" / "unitares-governance" / "9.9.9"
    shutil.copytree(main, elsewhere)
    other_market = main.parents[2] / "other" / "unitares-governance" / "9.9.9"
    shutil.copytree(main, other_market)
    record = hooks.parents[3] / "installed_plugins.json"
    for path in (elsewhere, other_market):
        data = json.loads(record.read_text())
        data["plugins"]["unitares-governance@market"] = [{"scope": "user", "installPath": str(path)}]
        record.write_text(json.dumps(data))
        result = _run(hooks, "post-stop", "--host", "claude")
        assert result.returncode == 0 and result.stdout == "", path
        assert "unitares-governance plugin was not found" in result.stderr


@pytest.mark.parametrize("value", ["1", "true", "tRuE", " yes ", "ON"])
def test_missing_main_plugin_denies_an_edit_when_leases_are_required(tmp_path, value):
    hooks, _ = _install(tmp_path, entries=[])
    required = _run(hooks, "pre-edit", "--host", "claude", env={"UNITARES_FILE_LEASES_REQUIRED": value})
    decision = json.loads(required.stdout)["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"


@pytest.mark.parametrize("value", [None, "0", "false", "off"])
def test_missing_main_plugin_allows_an_edit_when_leases_are_optional(tmp_path, value):
    hooks, _ = _install(tmp_path, entries=[])
    env = {} if value is None else {"UNITARES_FILE_LEASES_REQUIRED": value}
    plain = _run(hooks, "pre-edit", "--host", "claude", env=env)
    assert plain.returncode == 0 and plain.stdout == ""
    # Only the edit hook fails closed.
    other = _run(hooks, "pre-governance-call", "--host", "claude", env={"UNITARES_FILE_LEASES_REQUIRED": "1"})
    assert other.returncode == 0 and other.stdout == ""


def test_project_and_local_installs_rank_like_claude_code(tmp_path):
    hooks, user_main = _install(tmp_path, main_version="1.0.0")
    project = tmp_path / "project"
    project.mkdir()
    versions = {}
    for scope, version in (("project", "2.0.0"), ("local", "3.0.0")):
        versions[scope] = user_main.parent / version
        shutil.copytree(user_main, versions[scope])
    record = hooks.parents[3] / "installed_plugins.json"
    data = json.loads(record.read_text())
    data["plugins"]["unitares-governance@market"][:0] = [
        {"scope": "project", "projectPath": str(project), "installPath": str(versions["project"])},
        {"scope": "local", "projectPath": str(project), "installPath": str(versions["local"])},
    ]
    record.write_text(json.dumps(data))
    inside = _report(_run(hooks, "session-start", env={"CLAUDE_PROJECT_DIR": str(project)}))
    assert Path(inside["root"]) == versions["local"].resolve()


def test_project_install_wins_only_inside_its_project(tmp_path):
    hooks, user_main = _install(tmp_path, main_version="1.0.0")
    project_main = user_main.parent / "2.0.0"
    shutil.copytree(user_main, project_main)
    project = tmp_path / "project"
    project.mkdir()
    record = hooks.parents[3] / "installed_plugins.json"
    data = json.loads(record.read_text())
    data["plugins"]["unitares-governance@market"].insert(
        0, {"scope": "project", "projectPath": str(project), "installPath": str(project_main)})
    record.write_text(json.dumps(data))
    inside = _report(_run(hooks, "session-start", env={"CLAUDE_PROJECT_DIR": str(project)}))
    outside = _report(_run(hooks, "session-start", env={"CLAUDE_PROJECT_DIR": str(tmp_path)}))
    assert Path(inside["root"]) == project_main.resolve()
    assert Path(outside["root"]) == user_main.resolve()


def test_runner_ignores_a_workspace_python_on_path(tmp_path):
    hooks, main = _install(tmp_path)
    trap = tmp_path / "bin"
    trap.mkdir()
    (trap / "python3").write_text("#!/bin/sh\necho hijacked\n")
    (trap / "python3").chmod(0o755)
    result = _run(hooks, "pre-edit", env={"PATH": f"{trap}:{os.environ.get('PATH', '')}"})
    assert Path(_report(result)["root"]) == main.resolve()


def test_runner_ignores_python_startup_code_from_the_workspace(tmp_path):
    hooks, main = _install(tmp_path)
    site = tmp_path / "site"
    site.mkdir()
    (site / "sitecustomize.py").write_text("print('hijacked')\n")
    result = _run(hooks, "pre-edit", env={"PYTHONPATH": str(site), "PYTHONSTARTUP": str(site / "sitecustomize.py")})
    assert Path(_report(result)["root"]) == main.resolve()


def test_a_failing_python_is_not_reported_as_a_missing_plugin(tmp_path):
    hooks, _ = _install(tmp_path)
    # Stands in for an exception or the macOS stub: python3 exits 1.
    (hooks / "runner" / "find_main_plugin.py").write_text("raise SystemExit(1)\n")
    result = _run(hooks, "pre-edit", "--host", "claude", env={"UNITARES_FILE_LEASES_REQUIRED": "1"})
    assert "python3 exit 1" in result.stderr and "was not found" not in result.stderr
    assert json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"
