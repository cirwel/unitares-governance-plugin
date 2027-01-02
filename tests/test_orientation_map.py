"""Tests for the opt-in session-start capability orientation map."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).parent))

import orientation_map  # noqa: E402
from _session_lookup import _slot_filename  # noqa: E402
from test_session_start_checkin import (  # noqa: E402
    RecordingHandler,
    _ReusableTCPServer,
)

PROGRESSIVE_TOOLS = (
    "start_session",
    "identity",
    "sync_state",
    "check_working_state",
    "record_result",
    "search_shared_memory",
    "store_finding",
    "consult",
    "request_review",
    "self_recovery",
    "file_claim",
    "list_tools",
    "describe_tool",
    "use_tool",
)

PRIVATE_VOCABULARY = ("EISV", "entropy", "coherence", "void_active", "basin")


class TestOrientationMapHelper:
    def test_canonical_map_shape_and_vocabulary(self):
        lines = orientation_map.SESSION_START_ORIENTATION_MAP.splitlines()
        assert len(lines) <= 10
        for tool in PROGRESSIVE_TOOLS:
            assert tool in orientation_map.SESSION_START_ORIENTATION_MAP
        lowered = orientation_map.SESSION_START_ORIENTATION_MAP.lower()
        for banned in PRIVATE_VOCABULARY:
            assert banned.lower() not in lowered

    @pytest.mark.parametrize("raw", ["", "off", "0", "false", "no", "disabled", "maybe"])
    def test_disabled_by_default_and_for_non_truthy_values(self, raw):
        assert orientation_map.enabled({}) is False
        assert orientation_map.enabled({"UNITARES_HOOK_ORIENTATION_MAP": raw}) is False

    @pytest.mark.parametrize("raw", ["1", "on", "ON", "true", "True", "yes", " yes "])
    def test_enabled_for_truthy_values(self, raw):
        assert orientation_map.enabled({"UNITARES_HOOK_ORIENTATION_MAP": raw}) is True

    def test_render_prefers_valid_server_health_map(self):
        custom = "UNITARES custom map:\n- start_session"
        rendered = orientation_map.render(json.dumps({"status": "ok", "orientation_map": custom}))
        assert rendered == custom

    @pytest.mark.parametrize(
        "health_payload",
        [
            "",
            "not json",
            json.dumps({"status": "ok"}),
            json.dumps({"orientation_map": ""}),
            json.dumps({"orientation_map": 123}),
            json.dumps({"orientation_map": "x" * 2001}),
            json.dumps({"orientation_map": "\n".join(f"l{i}" for i in range(25))}),
            json.dumps({"orientation_map": "bad\x00control"}),
        ],
    )
    def test_render_falls_back_to_canonical_on_absent_or_invalid_health_map(self, health_payload):
        assert orientation_map.render(health_payload) == orientation_map.SESSION_START_ORIENTATION_MAP

    def test_build_agy_inject_payload_variants(self):
        assert orientation_map.build_agy_inject_payload() is None

        map_only = json.loads(orientation_map.build_agy_inject_payload(include_map=True) or "{}")
        msg = map_only["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert msg == orientation_map.SESSION_START_ORIENTATION_MAP

        both = json.loads(
            orientation_map.build_agy_inject_payload(
                bound_uuid="11111111-2222-4333-8444-555555555555",
                bound_csid="agent-111111112222-tag",
                include_map=True,
            )
            or "{}"
        )
        both_msg = both["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "already bound for this slot" in both_msg
        assert "UNITARES governance tools (progressive surface):" in both_msg


def _run_session_start(
    tmp_path: Path,
    *,
    host: str = "claude",
    extra_env: dict[str, str] | None = None,
    session_id: str = "orient-slot-1",
    online: bool = True,
    health_body: dict | None = None,
    event_extra: dict | None = None,
) -> str:
    RecordingHandler.calls = []
    env = {
        "PATH": "/usr/bin:/bin:/usr/local/bin",
        "HOME": str(tmp_path),
        "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
        "PWD": str(tmp_path),
        "USER": "testuser",
        "UNITARES_HOOK_SKIP_WORKSPACE_BRIEFING": "1",
        "UNITARES_FILE_LEASES_ENABLED": "0",
        "UNITARES_AUTO_ONBOARD": "off",
    }
    if extra_env:
        env.update(extra_env)

    srv = thread = None
    if online:
        if health_body is not None:
            payload_bytes = json.dumps(health_body).encode("utf-8")

            class CustomHealthHandler(BaseHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(payload_bytes)

                def log_message(self, format, *args):
                    pass

            handler_cls = CustomHealthHandler
        else:
            handler_cls = RecordingHandler
        srv = _ReusableTCPServer(("127.0.0.1", 0), handler_cls)
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        env["UNITARES_SERVER_URL"] = f"http://127.0.0.1:{srv.server_address[1]}"
    else:
        env["UNITARES_SERVER_URL"] = "http://127.0.0.1:1"

    event = {"session_id": session_id}
    if event_extra:
        event.update(event_extra)

    try:
        proc = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "session-start"), "--host", host],
            env=env,
            cwd=str(tmp_path),
            input=json.dumps(event),
            text=True,
            capture_output=True,
            timeout=30,
            check=True,
        )
    finally:
        if srv is not None:
            srv.shutdown()
            thread.join(timeout=2)

    return json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]


class TestSessionStartOrientationHook:
    @pytest.mark.parametrize("host", ["claude", "codex"])
    def test_quiet_by_default(self, tmp_path, host):
        ctx = _run_session_start(tmp_path, host=host)
        assert "UNITARES governance tools (progressive surface):" not in ctx

    @pytest.mark.parametrize("host", ["claude", "codex"])
    def test_emits_orientation_map_when_opted_in(self, tmp_path, host):
        ctx = _run_session_start(
            tmp_path,
            host=host,
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        assert orientation_map.SESSION_START_ORIENTATION_MAP in ctx

    def test_prefers_server_health_orientation_map(self, tmp_path):
        custom_map = "UNITARES custom server orientation:\n- start_session"
        ctx = _run_session_start(
            tmp_path,
            host="claude",
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
            health_body={"status": "healthy", "orientation_map": custom_map},
        )
        assert custom_map in ctx
        assert "UNITARES governance tools (progressive surface):" not in ctx

    def test_suppressed_on_offline_and_repeat_nudge(self, tmp_path):
        offline_ctx = _run_session_start(
            tmp_path,
            online=False,
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        assert "UNITARES governance tools (progressive surface):" not in offline_ctx

        # First online fire emits the map and writes the nudge marker.
        first_ctx = _run_session_start(
            tmp_path,
            session_id="once-slot",
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        assert orientation_map.SESSION_START_ORIENTATION_MAP in first_ctx

        # Second fire for the same unbound slot suppresses repeat injection.
        second_ctx = _run_session_start(
            tmp_path,
            session_id="once-slot",
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        assert "UNITARES governance tools (progressive surface):" not in second_ctx

    def test_suppressed_on_compaction(self, tmp_path):
        ctx = _run_session_start(
            tmp_path,
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
            event_extra={"source": "compact"},
        )
        assert "UNITARES governance tools (progressive surface):" not in ctx


class TestAntigravitySessionStartOrientation:
    def _run_agy_session_start(
        self,
        tmp_path: Path,
        payload: dict,
        *,
        extra_env: dict[str, str] | None = None,
    ) -> dict:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "PWD": str(tmp_path),
            "USER": "testuser",
            "UNITARES_SERVER_URL": "http://127.0.0.1:1",
            "UNITARES_AUTO_ONBOARD": "off",
            "UNITARES_CHECKINS": "off",
        }
        if extra_env:
            env.update(extra_env)
        proc = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=env,
            cwd=str(tmp_path),
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=30,
            check=True,
        )
        return json.loads(proc.stdout.strip())

    def test_unbound_agy_silent_by_default_and_emits_map_when_opted_in(self, tmp_path):
        payload = {"conversationId": "agy-conv-0001", "workspacePaths": [str(tmp_path)]}
        assert self._run_agy_session_start(tmp_path, payload) == {}

        opted = self._run_agy_session_start(
            tmp_path,
            payload,
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        msg = opted["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert msg == orientation_map.SESSION_START_ORIENTATION_MAP

    def test_bound_agy_appends_map_only_when_opted_in(self, tmp_path):
        conv_id = "agy-conv-bound-1"
        unitares_dir = tmp_path / ".unitares"
        unitares_dir.mkdir(parents=True)
        unitares_dir.chmod(0o700)
        cache_path = unitares_dir / _slot_filename(conv_id)
        cache_path.write_text(
            json.dumps(
                {
                    "schema_version": 2,
                    "slot": conv_id,
                    "uuid": "11111111-2222-4333-8444-555555555555",
                    "client_session_id": "agent-111111112222-tag",
                    "agent_name": "agy-antigravity",
                    "onboard_origin": "harness_backstop",
                    "prior_process": False,
                }
            ),
            encoding="utf-8",
        )
        cache_path.chmod(0o600)
        payload = {"conversationId": conv_id, "workspacePaths": [str(tmp_path)]}

        default_out = self._run_agy_session_start(tmp_path, payload)
        default_msg = default_out["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "already bound for this slot" in default_msg
        assert "UNITARES governance tools (progressive surface):" not in default_msg

        opted_out = self._run_agy_session_start(
            tmp_path,
            payload,
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        opted_msg = opted_out["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "already bound for this slot" in opted_msg
        assert orientation_map.SESSION_START_ORIENTATION_MAP in opted_msg

    def test_subagent_and_brain_mismatch_never_receive_map(self, tmp_path):
        subagent_out = self._run_agy_session_start(
            tmp_path,
            {
                "conversationId": "agy-child-1",
                "parentConversationId": "agy-parent-1",
            },
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        assert subagent_out == {}

        brain_dir = tmp_path / ".gemini" / "antigravity" / "brain" / "other-conv-id"
        brain_dir.mkdir(parents=True)
        mismatch_out = self._run_agy_session_start(
            tmp_path,
            {
                "conversationId": "agy-parent-1",
                "artifactDirectoryPath": str(brain_dir),
            },
            extra_env={"UNITARES_HOOK_ORIENTATION_MAP": "on"},
        )
        assert mismatch_out == {}
