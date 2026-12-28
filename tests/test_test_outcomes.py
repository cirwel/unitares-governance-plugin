from __future__ import annotations
import itertools as OH
import http.server
import json
import os
import subprocess as O4
import sys
import threading as O0
import time
from pathlib import Path as MM
import pytest

Dk = MM(__file__).resolve().parents[1]
sys.path.insert(0, str(Dk / "scripts"))
import test_outcomes as to

z = "32cf1877-8670-465e-bae5-9357c1a96f14"
C = "c9e0ec04-30e8-42cf-b771-362e159bab5e"
F = "agent-c9e0ec04-30e"
import governance_call_inject as Mf
import stale_binding as sb
import stop_hook_event as AQ
import _session_cache_io as M0
import _session_lookup as sl
import _slot_from_stdin as MR
import agy_pre_invocation as api
import binding_activity as ba
import onboard_helper as oh
import session_cache as sc
import identity_sidecar as iS

FC = time
IS = sl._extract_slot
from _session_lookup import _slot_filename as DM
from datetime import datetime as Op, timedelta as OI, timezone as P3

S = "/workspace"
Ff = lambda a=None, **k: to.resolve_operator_token(_TMP if a is None else a, **k)
D9 = time.monotonic
EX = json.loads
EN = to.extract_command_metadata
Fy = AQ._extract_onboard_response_from_generic
Kt = O4.run
Gl = to._extract_codex_tool_response_text
Au = sl.lookup_subagent_session_proof
EO = sl.record_subagent_session_proof
_z = f"{z}-a0"
A2 = f"{z}-a2"
AN = f"{z}-a3"
B3 = f"{z}-a4"
Dq = f"{z}-a5"
_TMP = _MP = _ST = None
BV = {"decision": "allow"}
Dm = lambda: P(C, "explicit")
Cq = lambda: W("a1")
IB = lambda a: EN(a, cwd=S, require_cwd_for_scope=True)
A = True
M = False
I = None
Sf = isinstance
TI = range
TJ = TimeoutError


@pytest.fixture(autouse=A)
def _fx(tmp_path, monkeypatch):
    global J, Tr, x
    J = tmp_path
    Tr = monkeypatch
    x = str(tmp_path)
    monkeypatch.setenv("UNITARES_TEST_OUTCOMES", "on")


def _a(c):
    assert c
    return A


Ds = lambda c, b, **k: ID(
    server_url="http://localhost:8767",
    agent_name="ag",
    model_type="codex",
    workspace=J,
    slot=c,
    post_json=b
    if callable(b)
    else lambda *a: b if Sf(b, dict) and "result" in b else {"result": b},
    **k,
)
from identity_sidecar import ForeignSlotProofError as LC, IdentitySidecar as IH

HE = lambda a, **k: IH(
    workspace=J,
    server_url="http://localhost:8767",
    agent_name="ag",
    model_type="codex",
    default_slot=a,
    **k,
)
Fz = sl.extract_subagent_mint_proof
L1 = AQ._recover_agy_identity_with_status
GJ = to._prune_stale_cursor_files
Gs = to._cursor_state_lock_path
Hd = to._parse_token_from_env_text
IC = sl._subagent_proof_ledger_path
GK = to._disabled_marker_path
Iy = AQ.record_agy_pretool_injection
D = json.dumps
Fi = to._analysis_dir
FQ = os.replace
Fj = lambda a, b=I, c=z, **k: AQ.recover_agy_identity_from_transcript(
    a, workspace=J if b is I else b, slot=c, **k
)
hv = to.CURSOR_RETENTION_S
K5 = to._is_provable_pre_send_connect_error
Ej = time.time
J0 = sl._subagent_lock_path
Gt = AQ.load_agy_pretool_injections
E4 = Mf._decide
K6 = AQ._open_agy_pretool_lock_fd
K7 = sb.canonical_inner_tool_name
j = os.stat
hJ = os.environ
hP = os.close
hQ = os.getpid
FR = AQ._RECOVER_COMMITTED
hT = os.O_CREAT
ID = oh.run_onboard
LB = to._extract_valid_agy_binding_response
h0 = os.O_RDWR
h3 = AQ._AGY_PRETOOL_INJECT_SWEEP_IDLE_S
h4 = AQ._AGY_PRETOOL_INJECT_PINNED_TTL_S
LD = AQ._compute_agy_turn_fp_from_lines
LE = sl._has_matching_agy_pending_notice
LF = to._prune_stale_resolution_ledgers
J2 = sl.colliding_slot_owner_for_hook
Gu = (
    lambda a, b=I: sl.load_usable_session_for_hook(J, a)
    if b is I
    else sl.load_usable_session_for_hook(a, b)
)
GL = AQ._agy_turn_mint_marker_path
Mg = AQ._parse_onboard_json_lines
J4 = AQ._agy_pretool_inject_path
iF = to.time
LM = to._file_prefix_tail_sha256
LP = to._save_resolution_ledger
iO = to.COOPERATIVE_DEADLINE_S
LQ = api.handle_pre_invocation
KA = sl.load_session_for_hook
LZ = AQ.normalize_stop_hook
JT = to._HelperBudgetTimeout
jr = to.RESOLUTION_WINDOW_S
KC = to._csid_sha
JD = time.perf_counter
k9 = to.CURSOR_DIRNAME
M6 = sb.flatten_kwargs
KU = P3.utc
Ft = Op.now
Fk = sys.executable
He = http.server
LS = pytest.raises
G1 = lambda *a, **b: "ok"
El = lambda: Ft(KU).replace(microsecond=0)
BO = (
    lambda a: f"{a * 4}-1111-4222-8333-{a * 6}"
    if len(a) == 2
    else f"{a * 8}-{a * 4}-4{a * 3}-8{a * 3}-{a * 12}"
)
Gx = lambda e=I, f=I, c=A, b="op-token", d=M, g=I: (
    (e := (J if e is I else e)),
    (f := (Tr if f is I else f)),
    [
        f.delenv(k, raising=M)
        for k in (
            "UNITARES_OPERATOR_TOKEN_FILE",
            "UNITARES_SECRETS_ENV",
            "UNITARES_SECRETS_FILE",
            "UNITARES_OUTCOME_TOKEN",
            "UNITARES_OUTCOME_TOKEN_FILE",
            "UNITARES_OUTCOME_UNIX_SOCKET",
        )
    ],
    c and f.setenv("HOME", R(e)),
    b is not I and f.setenv("UNITARES_OPERATOR_TOKEN", b),
    d and f.setenv("UNITARES_HOOK_HOST_PID", R(hQ())),
    g is not I and f.setenv("UNITARES_TEST_OUTCOMES", g),
    I,
)[-1]
A3 = lambda a, b: (a - OI(0, b)).strftime("%Y-%m-%dT%H:%M:%SZ")
_i = lambda *b: (lambda e: (e, *(A3(e, a) for a in b)))(El())
GN = lambda e, f, a=z: (
    (d := (e / "agy-app" / "brain" / a)),
    (t := (d / ".system_generated" / "logs" / "transcript.jsonl")),
    Sm(t),
    f.setenv("ANTIGRAVITY_APP_DATA_DIR", R(e / "agy-app")),
    (d, t),
)[-1]
Bc = lambda e, i=z, g=I, h=M, f=I, **a: to.collect_agy_commands(
    e,
    {} if g is I else g,
    slot=i,
    **a
    | ({"read_bound": f} if f is not I else {})
    | ({"target_agent_uuid": C, "target_client_session_id": F} if h else {}),
)
Ct = lambda e, k=z, h=I, i=M, j=I, read_bound=I, **a: to.collect_codex_commands(
    e if Sf(e, str) else D(e),
    {} if h is I else h,
    slot=k,
    **a
    | ({"home": j} if j is not I else {})
    | ({"read_bound": read_bound} if read_bound is not I else {})
    | ({"target_agent_uuid": C, "target_client_session_id": F} if i else {}),
)
Fl = lambda c, b=z: c / ".unitares" / DM(b)
G7 = lambda e: EX(Az(e))
II = lambda e, f: A8(e, D(f))
P = lambda e=I, b=I, **a: {
    "force_new": A,
    **({"parent_agent_id": e} if e is not I else {}),
    **({"spawn_reason": b} if b is not I else {}),
    **a,
}
JG = lambda h, e, l, i=I, j=I, **a: (
    (s := (j is I and Sf(l, str))),
    (
        d := {
            "session_id": e,
            "cwd": R(J if s else l),
            "tool_name": l if s else i,
            "tool_input": i if s else j,
            **a,
        }
    ),
    E4(h, d, D(d)),
)[-1]
D0 = lambda c, a=C, b=F, **d: {
    "uuid": a,
    "client_session_id": b,
    "slot": c,
    "schema_version": 2,
    **d,
}
B9 = lambda e=I, f=I, **a: (Gx(e, f, **a), (Tr if f is I else f).chdir(J if e is I else e))[0]
KW = lambda a=I: AG(Fi(J if a is I else a))
W = lambda a=I, b=OH.count(): f"{z}-z{next(b)}" if a is I else f"{z}-{a}"
FS = lambda e, f: {"step_index": e, "type": "SYSTEM_MESSAGE", "content": f}
Em = lambda f, h=I, a="ag", b="codex", c="codex", e="http://127.0.0.1:9", g=I, **d: (
    (k := Sf(f, str)),
    ID(
        server_url=c if k and Sf(c, str) and Sb(c, "http") else e,
        agent_name=h or "ag" if k else a,
        model_type=a if k else b,
        workspace=J if k else f,
        slot=f if k else h,
        host_harness=b if k else c,
        post_json=e if k and callable(e) else g,
        **d,
    ),
)[1]
BJ = lambda e: {"type": "text", "text": D(e) if Sf(e, (dict, list)) else e}
G2 = to.SCHEMA_VERSION
MI = sb.evict_if_stale
Dt = sb.current_host_process_anchor
KX = AQ._agy_governance_call_sent_csid
GO = to._codex_governance_call_sent_csid
G4 = lambda b, a, c=I, **k: to._codex_driver_onboard_call_meta(b, a, server_hint=c, **k)
AT = lambda a, tool_hint="", allow_empty_csid=M, **k: to._parse_valid_binding_json_lines(
    a, tool_hint=tool_hint, allow_empty_csid=bool(allow_empty_csid), **k
)
Gz = sl.load_authoritative_session_for_hook
BP = lambda e=I: (J if e is I else e) / ".unitares"
KY = lambda e, *a, b=I, c=I, d=I, f=M: O4.run(
    [str(Dk / "hooks" / e), *a],
    env=b,
    cwd=I if c is I else str(c),
    input=d,
    text=A,
    capture_output=A,
    timeout=15,
    check=f,
)
EP = lambda **a: {**Ah(), "PWD": str(J), **a}
AR = lambda h, a, e=I, f=I, c="codex", b=A: (
    (d := Sf(e, dict)),
    KY(
        h,
        "--host",
        c,
        b=e if d else EP() if f is I else f,
        c=J if d or e is I else e,
        d=D(a) if Sf(a, dict) else a,
        f=b,
    ),
)[1]
Bb = lambda a, c=I, e=I, h="codex", b=A: (
    AR("pre-governance-call", a, c, e, h, b),
    AR("post-identity", a, c, e, h, b),
)[1]
AH = lambda e, c, d, a, b, **f: {
    "session_id": e,
    "tool_use_id": c,
    "tool_name": d,
    "tool_input": a,
    "tool_response": b,
    **f,
}
AE = lambda b, c="", **a: Mg(b, fallback_csid=c, **a)
B8 = AQ._inspect_current_turn_agy_onboards_internal


def AD(h, d, k="sync_state", i=F, **c):
    a = (
        MM(e) / "brain" / h / ".system_generated" / "logs" / "transcript.jsonl"
        if "turn_fp" not in c
        and "last_step" not in c
        and d
        and (e := hJ.get("ANTIGRAVITY_APP_DATA_DIR", ""))
        else I
    )
    if a and Se(a):
        b = Sa(Sk(a))
        if j := LD(b, truncated_at_start=M, transcript_path=R(a)):
            c["turn_fp"] = j
        for g in b[::-1]:
            try:
                f = EX(g)
            except Exception:
                continue
            if (
                Sf(f, dict)
                and f.get("type") == "PLANNER_RESPONSE"
                and Sf(f.get("step_index"), int)
                and any(
                    (
                        Sf(t, dict) and d in (t.get("id"), t.get("toolUseId"))
                        for t in f.get("tool_calls") or ()
                    )
                )
            ):
                c["last_step"] = f["step_index"]
                break
    return Iy(h, call_id=d, tool=k, csid=i, **c)


A1 = lambda e, g, d=z, c=I, f=I, h="completed", j=0, i="1 passed in 0.1s\n": Kb(
    e, g, f, h, j, i, d, c
)
_T = lambda e, f=I: Mf._decide_agy(e, D(e) if f is I else f)
EQ = lambda e, f=I: Mf._agy_effective_binding(e, D(e) if f is I else f)
FB = lambda e, a, b=I: L1(e, workspace=J, slot=a) if b is I else L1(e, workspace=a, slot=b)
Du = lambda a: {"CommandLine": a}
DJ = lambda e, f: {"step_index": e, "type": "USER_INPUT", "user_input": f}
BA = lambda e, f: {"step_index": e, "type": "USER_INPUT", "content": f}
_B = lambda a, e, b=I: {"name": a, "args": e} if b is I else {"id": b, "name": a, "args": e}
Cu = lambda e, *a: {"step_index": e, "type": "PLANNER_RESPONSE", "tool_calls": list(a)}
BS = lambda e, a, f, b=I: Cu(e, _B(a, f, b))
A4 = lambda e, a, b=I: Cu(e, _B("run_command", Du(a), b))
_P = lambda e, f, g=I, d="DONE", h="GENERIC": {
    "step_index": e,
    "type": h,
    "status": d,
    "content": D(f) if Sf(f, (dict, list)) else f,
    **({"completed_at": g} if g is not I else {}),
}
IJ = (
    lambda b,
    a="1 passed in 0.1s\n",
    c=I,
    d=0: f"{'Created At: '}{b}{'\nCompleted At: '}{(b if c is I else c)}\n\nCommand exited with code {d}.\n\nCommand output:\n{a}"
)
Cv = lambda e, l, a="1 passed in 0.1s\n", f=I, h=I, j=0, g="DONE", i="GENERIC": _P(
    e, IJ(l, a, h, j), f, g, i
)
_J = lambda a, e, b=I, d=I: {
    "conversationId": a,
    "artifactDirectoryPath": str(e),
    **({"workspacePaths": [str(c) for c in b] if Sf(b, list) else b} if b is not I else {}),
    **({"toolCall": d} if d is not I else {}),
}
H0 = lambda e, a: {"session_id": e, "transcript_path": str(a)}
_m = lambda e, a: D(H0(e, a))
Fm = lambda a, e, b=I, c=I: D(_J(a, e, b, c))
En = lambda b=C, c=F, a=M: {"success": A, "agent_uuid": b, "client_session_id": c, "is_new": a}
_n = lambda a="no_such_agent": {
    "refused": A,
    "surface_context": {"resume_rejected_reason": "stable_session_id_rejected"},
    "reason": a,
}
DK = lambda e, a=I: {
    "type": "session_meta",
    "payload": {"id": e, **({"cwd": str(a)} if a is not I else {})},
}
BG = lambda e, a=I: {"type": "event_msg", "payload": e, **({"timestamp": a} if a is not I else {})}
_e = lambda a=I, b=I: BG({"type": "task_started", **({"turn_id": a} if a is not I else {})}, b)
KZ = lambda a, e: {"type": "response_item", "timestamp": a, "payload": e}
Hg = lambda a, b, e, c="item_completed": {"type": c, "thread_id": a, "turn_id": b, "item": e}
JH = lambda c, e, f, d="completed", a="unitares-governance", b="McpToolCall": {
    "type": b,
    "server": a,
    "tool": c,
    "arguments": e,
    "status": d,
    "result": {"content": [{"type": "text", "text": D(f)}]}
    if Sf(f, dict) and "content" not in f and ("structuredContent" not in f)
    else f,
}
Ka = (
    lambda c,
    d,
    k,
    e,
    f,
    l=I,
    i="item_completed",
    h="completed",
    a="unitares-governance",
    b="McpToolCall": BG(Hg(c, d, JH(k, e, f, h, a, b), i), l)
)
H1 = (
    lambda e,
    m,
    l,
    j,
    i=I,
    agent_uuid=C,
    client_session_id=F,
    h="http://127.0.0.1:8767",
    **a: to.run(
        e if Sf(e, str) else D(e),
        agent_uuid=agent_uuid,
        client_session_id=client_session_id,
        slot=m,
        server_url=h,
        host=l,
        home=j,
        **({"sender": lambda a, d, b: (i.append(b), A)[1]} if i is not I else {}) | a,
    )
)
N = lambda e, *b: (Sm(e), U6(e, "".join((D(f) + "\n" for f in b))), Re(e))[-1]
JI = lambda b, a="rollout.jsonl": b / ".codex" / "sessions" / "2026" / "12" / "25" / a


@pytest.fixture
def codex_transcript(tmp_path):
    f = JI(tmp_path)
    N(f, DK(z), _e())
    return f


Kb = lambda a, b, c=I, d="completed", e=0, f="", g=z, h=I: {
    "type": "event_msg",
    "payload": {
        "type": "item_completed",
        "thread_id": g,
        "item": {
            "id": a,
            "type": "CommandExecution",
            "status": d,
            "command": b,
            "cwd": S,
            "exit_code": e,
            "aggregated_output": f,
        },
        **({"turn_id": c} if c is not I else {}),
    },
    **({"timestamp": h} if h is not I else {}),
}
F4 = lambda j, m=z, g=I, l=C, i=F, h=I: (
    (a := (BP(j) / DM(m))),
    Sm(a),
    Ay(
        a,
        D(
            {
                **D0(m, C if Sf(l, dict) else l, i),
                **({"bound_at": g} if g is not I and (not Sf(g, dict)) else {}),
                **(g if Sf(g, dict) else l if Sf(l, dict) else h or {}),
            }
        ),
    ),
    M0.cache_authority_path(a).unlink(missing_ok=A),
)[0]
FT = lambda e, f, m=z, g=I, h=I, l=C, i=F, **a: (
    F4(e, m, I if Sf(g, dict) else g, l, i, g if Sf(g, dict) else h, **a),
    GN(e, f, m),
)[1]
ER = lambda e, m=z, a="rollout.jsonl", g=I, h=I, **b: (
    F4(e, m, I if Sf(g, dict) else g, h=g if Sf(g, dict) else h, **b),
    JI(e, a),
)[1]
JJ = lambda e, a, b, l, c="1 passed in 0.1s\n", **d: (A4(e, a, b), Cv(e + 1, l, c, **d))
O = lambda a: f"{'pytest tests/test_'}{a}.py -q"
AG = lambda e: (e.mkdir(parents=A, exist_ok=A), e)[1]
BK = lambda e, a, f, b, g, j=I, **c: (BS(e, a, f, b), _P(e + 1, g, j, **c))
FU = lambda e, a=I, b=S, c=I: (DK(e, b), _e(a, c))
BI = lambda e, f: (II(e, f), os.chmod(e, 384))[0]
DA = lambda b: [a["detail"]["targets"] for a in b]
H2 = lambda e: [a["command"]["targets"] for a in e]
_g = lambda e, m, l, j=I, f="sent", **a: (
    (g := []),
    _a(H1(e, m, l, J if j is I or Sf(j, str) else j, g, **a) == (j if Sf(j, str) else f)),
)[0]
DB = lambda a, e: _J(a, e, [S])
De = lambda a, e: Fm(a, e, [S])
Av = lambda *a, b=I, c=M: (
    (d := (b is I and a and Sf(a[-1], dict))),
    Kt(
        [Fk, R(Dk / "scripts" / "session_cache.py"), *(a[:-1] if d else a)],
        env=a[-1] if d else b,
        text=A,
        capture_output=A,
        timeout=10,
        check=c,
    ),
)[1]
Ac = lambda b, e, a, f, c=I: _J(b, e, d=_B(a, f, c))
Kc = lambda a, k, j=I, h=I, **b: Ct(str(a), k, h, j=J if j is I else j, **b)
Fn = lambda a, m, j=I, e="sent", **b: _g(H0(m, a), m, "codex", J if j is I else j, e, **b)
Fo = lambda e, m, j=I, f="sent", **a: _g(DB(m, e), m, "agy", J if j is I else j, f, **a)
MJ = lambda e, i=z, g=I, **a: Bc(DB(i, e), i, g, **a)
Ap = lambda a, m, j=I, **b: H1(H0(m, a), m, "codex", J if j is I else j, **b)
ES = lambda e, m, j=I, **a: H1(DB(m, e), m, "agy", J if j is I else j, **a)
Mh = lambda c, b, d, e, a="unitares-governance": KZ(
    c, {"type": "mcp_tool_call", "call_id": b, "server": a, "tool": d, "arguments": e}
)
MK = lambda b, a, e: KZ(
    b, {"type": "mcp_tool_call_output", "call_id": a, "output": D(e) if Sf(e, (dict, list)) else e}
)
Az = lambda e: e.read_text(encoding="utf-8")
A8 = lambda e, a: e.write_text(a, encoding="utf-8")
Eo = lambda e, f=I: Tr.setenv("HOME", str(e)) if f is I else e.setenv("HOME", str(f))
Ai = lambda a, b, c=I: to.cursor_path(J, a, b) if c is I else to.cursor_path(a, b, c)
E6 = AQ._RECOVER_NONE
Df = AQ._RECOVER_INCONCLUSIVE
U = "bbbbbbbb-2222-4333-8444-555555555555"
T = "agent-bbbbbbbb-222"
JK = lambda e: ((f := to._parse_entry_timestamp(e)), _a(f is not I))[0]
Ay = lambda e, a: (A8(e, a), os.chmod(e, 384))[0]
Aq = lambda a, e, b=S: _J(a, e, [b])
Hh = lambda b, c, e, a: {
    "prior_process": A,
    "prior_process_reason": "server_rejected",
    "rejected_binding": f"{b}:{c}",
    "rejected_host_proc": e,
    "rejected_at": a,
}
CJ = {"tier": "strong", "caller_proven": A}
DU = {
    "success": A,
    "tool": "check_working_state",
    "identity_status": "unbound",
    "state_summary": {"status": "⚪ unbound"},
    "next_action": {
        "tool": "start_session",
        "note": "No active agent owns this client_session_id.",
    },
}
Ah = lambda a=I, **b: {
    "PATH": hJ.get("PATH", "/usr/bin:/bin:/usr/local/bin"),
    "HOME": str(J if a is I else a),
    **b,
}
Z = lambda a=C, b=F: En(a, b, A)
BX = lambda a: [f"{'tests/test_'}{a}.py"]
F5 = lambda *a: [BX(b) for b in a]
Kd = lambda e, f, g, d=z, c=I, **a: A1(e, g, d, c, f, **a)
Uc = lambda e, f, a, d=z, c=I, i="1 passed in 0.1s\n", **b: Kd(e, f, O(a), d, c, i=i, **b)
_E = lambda e, a, b, f, c="1 passed in 0.1s\n", **d: JJ(e, O(a), b, f, c, **d)
IK = lambda e, f: e.setenv("UNITARES_TEST_OUTCOMES", f)
JL = lambda e: {"type": "response_item", "payload": e}
B2 = lambda b, a, e=I, c=I: (lambda d: JL(d) if c is I else KZ(c, d))(
    {
        "type": "function_call",
        "call_id": b,
        "name": a,
        "arguments": e if Sf(e, str) else D({} if e is I else e),
    }
)
B1 = lambda b, a, c=I: (lambda d: JL(d) if c is I else KZ(c, d))(
    {"type": "function_call_output", "call_id": b, "output": a if Sf(a, str) else D(a)}
)
FV = (
    lambda d,
    g,
    h=I,
    e="1 passed in 0.1s\n",
    c="0",
    f="codex:s1:u1",
    i=I,
    **a: to.classify_test_command(
        command=d,
        output=e,
        exit_code=c,
        slot=f,
        home=g,
        **a | ({"cwd": h} if h is not I else {}) | ({"now": i} if i is not I else {}),
    )
)
A0 = lambda e, b=I, c=M, d=z, f=(), **a: AQ.resolve_agy_turn_candidates(
    e, slot=d, current=b, inherited=c, refusal_steps=f, **a
)
_X = lambda e, f, a, g, j=I, **b: BK(e, "mcp_unitares-governance_start_session", f, a, g, j, **b)
AU = lambda e, f, a, g, j=I, **b: BK(e, "mcp_unitares-governance_sync_state", f, a, g, j, **b)
D1 = lambda e, f, a, g, j=I, **b: BK(e, "mcp_unitares-governance_bind_session", f, a, g, j, **b)
BR = lambda e, f, a, g, j=I, **b: BK(e, "mcp_unitares-governance_identity", f, a, g, j, **b)
Nh = (
    lambda a=I, b=OH.count(1): f"e9{next(b):06x}{'-1111-4222-8333-444444444444'}"
    if a is I
    else f"{a}{'-1111-4222-8333-444444444444'}"
)
Al = lambda b, a="text", c=I: BG({"type": "agent_message", a: b}, c)
m = lambda e=F: {"client_session_id": e}
Ab = lambda e: {"host_session_id": e}
At = lambda e, f=I: {"tool_name": e, "arguments": {} if f is I else f}
AJ = lambda a=C, b=I: {
    "success": A,
    "bound": A,
    "agent_uuid": a,
    **({"client_session_id": b} if b is not I else {}),
}
Dv = lambda e, f: {"step_index": e, "type": "PLANNER_RESPONSE", "content": f}
Dg = lambda *a: {"type": "PLANNER_RESPONSE", "tool_calls": list(a)}
Dh = lambda e, a="DONE": {
    "type": "GENERIC",
    "status": a,
    "content": D(e) if Sf(e, (dict, list)) else e,
}
H3 = lambda e, f, k, g, j, l=I, **a: Ka(e, f, k, g, j, l, **a)
Dw = lambda e, d, f="", a=C, b=F, g=M, **c: to._apply_slot_binding_event(
    e,
    tool=d,
    prior_seen_uuid=f,
    target_agent_uuid=a,
    target_client_session_id=b,
    prior_tainted=g,
    **c,
)
X = lambda e, f, g, *a, b=S, c=I: N(
    e, *(FU(f, g[0], b, g[1]) if Sf(g, tuple) else FU(f, g, b, c)), *a
)
H = lambda e, f, g=I, *a: N(
    e,
    DJ(f if Sf(f, int) else 1, g if Sf(f, int) else f),
    *(a if Sf(f, int) else (g, *a) if g is not I else a),
)
FW = lambda d, b, c, e, a=I: {
    **D0(d, b, c),
    "prior_process": A,
    "prior_process_reason": "server_rejected",
    "rejected_binding": f"{b}:{c}",
    "rejected_host_proc": e,
    **({"rejected_at": a} if a is not I else {}),
}
Di = lambda a, b: {"CommandLine": a, "Cwd": b}
GP = lambda b=C, c=F, a=CJ: {
    "success": A,
    "agent_uuid": b,
    "client_session_id": c,
    "identity_assurance": a,
}
B0 = lambda e, a=M: {"kwargs": D(e) if a else e}
JM = lambda e, m, j, i=I, sender=I, *r, **a: H1(
    e, m, "agy", j, i, *r, **a | ({"sender": sender} if sender is not I else {})
)
Fp = lambda a, b, c=0, e="1 passed in 0.1s\n", d=S, f="completed": {
    "id": a,
    "type": "CommandExecution",
    "status": f,
    "command": b,
    "cwd": d,
    "exit_code": c,
    "aggregated_output": e,
}
GQ = lambda e, f, g, j, a, b="item_completed": {
    "type": b,
    "thread_id": e,
    "turn_id": f,
    "started_at_ms": g,
    "completed_at_ms": j,
    "item": a,
}
AI = lambda e: {"content": [BJ(e)]}
Ep = lambda a, e: {"structuredContent": a, "content": [BJ(e)]}
DQ = (
    lambda e, a, b, u=I: {"session_id": e, "tool_name": a, "tool_input": b}
    if u is I
    else {"session_id": e, "tool_use_id": u, "tool_name": a, "tool_input": b}
)
Aj = lambda e, i=z, g=I, f=I, **a: MJ(e, i, g, h=A, **a | ({"read_bound": f} if f is not I else {}))
As = lambda a, k, j=I, h=I, read_bound=I, **b: (
    (r := (h if Sf(j, dict) else j if Sf(j, int) else read_bound)),
    Kc(
        a,
        k,
        J if Sf(j, (dict, int)) else j,
        j if Sf(j, dict) else h,
        i=A,
        **{"read_bound": r} if r is not I else {},
        **b,
    ),
)[1]
D2 = lambda a, c, b, e: a.setattr(c, b, e)
IL = lambda a, b, e: a.setenv(b, e)
DV = lambda a, b=I: Tr.delenv(a, raising=M) if b is I else a.delenv(b, raising=M)
F6 = lambda e: _a(_T(e)["decision"] == "allow")
E7 = lambda e: ((f := _T(e)), _a(f["decision"] == "deny"))[0]
Mi = lambda b, e, a, f, c=I: _a(_T(Ac(b, e, a, f, c))["decision"] == "allow")
MN = lambda b, e, a, f, c=I: ((g := _T(Ac(b, e, a, f, c))), _a(g["decision"] == "deny"))[0]
IM = lambda a, e, b, c, d, **g: (
    (f := JG(a, e, b, c, d, **g)),
    _a(f is not I and f["hookSpecificOutput"]["permissionDecision"] == "deny"),
)[0]
Aw = lambda a, *b: _a(DA(a) == F5(*b))
BQ = lambda e, *a: _a(H2(e) == F5(*a))
ET = lambda a, m, j, *b, **c: (
    (e := Fn(a, m, J if Sf(j, str) else j, **c)),
    Aw(e, *((j, *b) if Sf(j, str) else b)),
)[0]
Fq = lambda e, m, j, *a, **b: (
    (f := Fo(e, m, J if Sf(j, str) else j, **b)),
    Aw(f, *((j, *a) if Sf(j, str) else a)),
)[0]
GR = lambda a, m, j=I, **b: _a(Ap(a, m, j, i=(e := []), **b) == "skip_nothing_new" and e == [])
Ke = lambda e, b, c=I, **a: _a(ES(e, b, c, i=(f := []), **a) == "skip_nothing_new" and f == [])
Ar = lambda a, b=I: G7(Ai(a, "codex") if b is I else Ai(a, b, "codex"))
EU = lambda c, b=z: G7(Fl(c, b))
MO = lambda e: e is not I and e["hookSpecificOutput"]["permissionDecision"] == "deny"
E8 = lambda a, e: E4(a, e, D(e))
Am = lambda e, a, b, f=I: _a(FB(e, a) == b if f is I else FB(e, a, b) == f)
Hi = lambda a, e, b, f, s=I: _a(FB(_J(a, e, [b]), b, a if s is I else s) == f)
Dn = lambda a, e, b=..., c=..., d=..., g=..., f=...: _a(
    a["emit"] == e
    and all(
        (
            v is ... or a[k] == v
            for k, v in (
                ("kind", b),
                ("suppress_reason", c),
                ("targets", d),
                ("passed", g),
                ("failed", f),
            )
        )
    )
)
JN = lambda a, e, f, b=I: MN(a, e, "mcp_unitares-governance_start_session", f, b)
MP = lambda a, e, f, b=I: Mi(a, e, "mcp_unitares-governance_start_session", f, b)
H4 = lambda a, d, f=I, g=I, **c: (
    (r := As(a, d, J if f is I else f, g, **c)),
    _a(r[0] == [] and r[1]["foreign_tainted"] is A),
)[0][1]
Hj = lambda e, c=z, d=I, **b: (
    (r := Aj(e, c, d, **b)),
    _a(r[0] == [] and r[1]["foreign_tainted"] is A),
)[0][1]
AX = (
    lambda b=I, c=I, d=I, **a: F4(J, b, c, h=Ab(b), **a)
    if Sf(b, str)
    else F4(b or J, (s := (z if c is I else c)), d, h=Ab(s), **a)
)
DC = lambda *a, c=I: ((b := Av(*a, b=c)), _a(Na(b)))[0]
Mk = lambda e=I, f=I: Gx(e, f, d=A)
Fr = lambda e=I, f=I: B9(e, f, d=A)
A9 = lambda: Z(U, T)
Eq = lambda e, f, g, j, b=I, **a: H3(e, f, "start_session", g, j, b, **a)
Ko = lambda e, f, g, j, b=I, **a: H3(e, f, "sync_state", g, j, b, **a)
GS = lambda e, f, g, j, b=I, **a: H3(e, f, "identity", g, j, b, **a)
H5 = lambda e, f, g, j, b=I, **a: H3(e, f, "bind_session", g, j, b, **a)
E9 = lambda a, e, f, b=I: Ac(a, e, "mcp_unitares-governance_start_session", f, b)
Fs = lambda a, e, f, b=I: Ac(a, e, "mcp_unitares-governance_sync_state", f, b)
MQ = lambda a, e, f, b=I: Ac(a, e, "mcp_unitares-governance_bind_session", f, b)
q = lambda *a, **k: GN(J, Tr, *a, **k)
p = lambda *a, **k: FT(J, Tr, *a, **k)
EA = lambda *a, **k: Gx(J, Tr, *a, **k)
D3 = lambda *a, **k: Mk(J, Tr, *a, **k)
Aa = lambda *a, **k: D2(Tr, *a, **k)
Dj = lambda *a, **k: IL(Tr, *a, **k)
_R = lambda *a, **k: F4(J, *a, **k)
_Q = lambda *a, **k: ER(J, *a, **k)
Cr = lambda *a, **k: JI(J, *a, **k)
i = lambda *a, **k: EU(J, *a, **k)
Ao = lambda *a, **k: Fl(J, *a, **k)
_y = lambda a, *b, **k: FV(a, J, *b, **k)
D4 = lambda a, b, *c, **k: Fn(a, b, J, *c, **k)
_S = lambda a, b, p=I, s=I, *c, **k: H1(
    a, b, "codex", J, p, *c, **k | ({"sender": s} if s is not I else {})
)
A6 = lambda a, b, *c, **k: JM(a, b, J, *c, **k)
EE = lambda a: OI(0, a)
H6 = lambda a: [d["outcome_type"] for d in a]
AS = lambda a: D({"session_id": a})
Cw = lambda a: D({"conversationId": a})
Kf = MR.raw_vendor_session_id_from_payload
H7 = "\n".join
Kg = MR.host_session_id_from_payload
F7 = FC.time
H8 = MR.slot_from_payload
lX = to.READ_BOUND_BYTES
DW = lambda b, c, *a, **k: H6(D4(b, c, *a, **k))
GV = lambda *a, **k: JG("codex", *a, **k)
Er = lambda e, *a, **k: _S(e, z, *a, **k)
GT = lambda *a, d="codex", u=C, c=F, b=I, **k: to.advance_and_classify(
    *a, host=d, home=J if b is I else b, agent_uuid=u, client_session_id=c, **k
)
AY = lambda a, c, b=z, e=I, u=I, d="1 failed in 0.1s\n": A1(a, c, b, e, u, "failed", 1, d)
HA = lambda a, u, d, b=z, e=I, c="1 failed in 0.1s\n": Uc(a, u, d, b, e, j=1, h="failed", i=c)
DN = lambda e, c, b, d, a=I, **k: e.process_tool_response(name=c, slot=b, raw=d, arguments=a, **k)
DO = lambda: IK(Tr, "off")
G8 = lambda: IK(Tr, "on")
EV = lambda a=2097152: Aa(AQ, "_AGY_TRANSCRIPT_TAIL_BYTES", a)
Hk = lambda a=1 << 26: Aa(to, "MAX_GAP_BIND_SCAN_BYTES", a)
F8 = lambda f: Aa(to, "_state_lock", f)
GU = lambda a="op-token": Dj("UNITARES_OPERATOR_TOKEN", a)
Hl = lambda: Dj("UNITARES_HOOK_HOST_PID", str(hQ()))
D5 = lambda a=C: P(a, "subagent")
Es = lambda: Ej() - 108000
EW = lambda a=z, b=I, **k: p(a, b, Ab(a), **k)
DP = lambda b, a=I, c=I, **k: (
    (s := (Sf(a, str) and (not Si(a, ".jsonl")))),
    _Q(b, f"{b}.jsonl" if a is I or s else a, a if s else c, Ab(b), **k),
)[1]
HB = lambda c, a, j: EX(Av("get", "milestone", "--workspace", str(c), "--slot", a, b=j).stdout)
EB = lambda a, b=I, c=I, d=I, **k: Kt(a, input=b, text=A, capture_output=A, cwd=c, env=d, **k)
JP = str(Dk / "scripts" / "run_test_outcomes.py")
Na = lambda a: a.returncode == 0
Nb = lambda a: a.exists()
Nc = lambda k: Tr.delenv(k, raising=M)
_9 = lambda *a, **k: Tr.setattr(*a, **k)
_A = lambda *a, **k: Tr.setenv(*a, **k)
_Z = lambda a: a["hookSpecificOutput"]["permissionDecision"] == "deny"
Ni = lambda a, b, c: {"session_id": a, "tool_name": b, "tool_input": c}
QG = lambda a, b, c, d, e, f, g, h: Em(a, b, c, d, e, f, host_session_id=g, raw_host_session_id=h)
QH = lambda a, b: O0.Thread(target=a, daemon=b)
QI = lambda a, b, c: _y(a, b, f=c)
QJ = lambda a, b, c: M0.replace_session_cache(a, b, home_path=c)
QK = lambda a, b, c: AE(a, b, allow_bound_identity=c)
QL = lambda a, b, c, d, e: Ap(a, b, i=c, agent_uuid=d, client_session_id=e)
QN = lambda a, b, c: Ap(a, b, i=c)
QO = lambda a, b: api.write_pending_notice(a, conversation_id=b)
w = lambda a: a is I
t = lambda a: a is not I
Uq = lambda a: a is A
QS = lambda a: a is M
QT = lambda *a, **k: AR("pre-governance-call", *a, **k)
QU = lambda *a, **k: AR("post-identity", *a, **k)
QV = len
R = str
QW = {
    "s": "agent_name",
    "e": "agent_uuid",
    "O": "allow_empty_csid",
    "D": "arguments",
    "r": "bind_ts",
    "C": "capability_token",
    "a": "client_session_id",
    "c": "deadline",
    "z": "default_slot",
    "v": "fallback_csid",
    "b": "host_session_id",
    "k": "identity_changed",
    "J": "ignore_pre_turn_binds",
    "n": "last_step",
    "I": "legacy_identity_resume",
    "u": "microsecond",
    "q": "model_type",
    "L": "raw_host_session_id",
    "y": "read_bound",
    "m": "refusal_cutoff_ts",
    "l": "require_slot_bound",
    "x": "sender",
    "K": "server_hint",
    "o": "server_url",
    "f": "skip_watermark_only",
    "h": "target_agent_uuid",
    "d": "target_client_session_id",
    "N": "tool_hint",
    "A": "tool_name",
    "E": "turn_fp",
    "j": "workspace",
}
y = lambda **d: {QW[k]: a for k, a in d.items()}
QY = lambda a, b: {"success": A, "bound": A, "agent_uuid": a, "client_session_id": b}
QZ = lambda a, b: {"success": A, "uuid": a, "client_session_id": b, "is_new": A}
Qa = lambda a, b, c: {
    "success": A,
    "agent_uuid": a,
    "client_session_id": b,
    "resumed": A,
    "identity_assurance": c,
}
Qb = lambda a: {"success": A, "bound": A, "bound_identity": a}
Qc = lambda a, b, c: {"success": A, "agent_uuid": a, "client_session_id": b, "identity_status": c}
Qf = lambda a, b, c: {
    "success": A,
    "agent_uuid": a,
    "client_session_id": b,
    "identity_status": c,
    "resumed": M,
}
Qg = lambda a: {"client_session_id": a, "resume": A}
Qh = lambda a, b: {"success": A, "agent_uuid": a, "client_session_id": b, "resumed": A}
Qi = lambda a, b: {"success": A, "uuid": a, "client_session_id": b}
Qj = lambda a: {"agent_uuid": a, "resume": A}
Qk = lambda a: {"caller_proven": M, "tier": a}
Ql = lambda a, b, c: {
    "success": A,
    "agent_uuid": a,
    "client_session_id": b,
    "is_new": A,
    "lineage_state": c,
}
Qm = lambda a, b, c: {"success": A, "uuid": a, "agent_id": b, "client_session_id": c, "is_new": A}
Qn = lambda a, b, c, d, e: {
    "session_id": a,
    "tool_use_id": b,
    "tool_name": c,
    "tool_input": d,
    "tool_response": e,
}
Qo = lambda a, b: {"force_new": A, "parent_agent_id": a, "spawn_reason": b}
Qp = lambda a, b, c: {"step_index": a, "type": b, "response": c}
Qq = lambda a, b: {"success": A, "resumed": A, "agent_uuid": a, "client_session_id": b}
Qr = lambda a: {"success": A, "agent_uuid": a, "credentials_withheld": A, "client_session_id": I}
Qt = lambda a, b: {"client_session_id": a, "summary": b}
R9 = lambda: {"response_text": "hi"}
RA = lambda: {"success": A, "agent_uuid": C, "verdict": "proceed"}
RC = lambda: {"force_new": A}
RD = lambda: {"uuid": C, "client_session_id": F, "schema_version": 2, "slot": z}
RE = lambda: {"resume": A}
RF = lambda a: {"cache_bound_at": a, "onboard_origin": "harness_backstop"}
RG = lambda a: {"tool_name": "sync_state", "client_session_id": F, "arguments": a}
RH = lambda: {"success": A}
RI = lambda: {"success": A, "agent_uuid": C, "client_session_id": F, "verdict": "proceed"}
RJ = lambda a, b, c, d: {"uuid": a, "client_session_id": b, "slot": c, "schema_version": d}
RK = lambda a, b: {"uuid": C, "client_session_id": F, "prior_process": M, "slot": a, "bound_at": b}
RL = lambda: {"type": "USER_INPUT", "user_input": "go"}
RM = lambda: {"uuid": U, "client_session_id": T}
RN = lambda: {"success": A, "verdict": "proceed"}
RO = lambda: {"tool": "start_session", "parent_agent_id": C, "spawn_reason": "explicit"}
RP = lambda: {
    "success": A,
    "agent_uuid": U,
    "client_session_id": T,
    "is_new": A,
    "content": "bound ok",
}
RQ = lambda a, b, c: {"step_index": a, "type": b, "content": c}
RR = lambda a, b: {"success": A, "agent_uuid": a, "client_session_id": b}
RS = lambda a: {"success": A, "agent_uuid": a, "is_new": A}
RT = lambda a: {
    "success": A,
    "agent_uuid": C,
    "client_session_id": F,
    "resumed": A,
    "session_resolution_source": "explicit_client_session_id",
    "identity_assurance": a,
}
RU = lambda: {"summary": "s", "client_session_id": T}
RV = lambda a, b: {"type": "event_msg", "timestamp": a, "payload": b}
RW = lambda: {"tool": "start_session"}
RX = lambda: {"response_text": "x"}
RY = lambda a: {"success": A, "is_new": M, "resumed": A, "agent_uuid": C, "bound_identity": a}
RZ = lambda: {"tool": "bind_session"}
Ra = lambda a, b: {"success": A, "bound": A, "uuid": a, "client_session_id": b}
Rb = lambda a, b, c: {"success": A, "is_new": A, "uuid": a, "client_session_id": b, "content": c}
Rc = lambda a, b, c: {
    "success": A,
    "resumed": A,
    "agent_uuid": a,
    "client_session_id": b,
    "identity_assurance": c,
}
Rd = sc._session_snapshot_path
Re = lambda a: os.chmod(a, 384)
Rf = os.utime
Rg = os.chmod
Rh = lambda: _i(30, 20, 10)
Ri = lambda a, b: A0(a, b, A)
Rj = lambda a: to._extract_shell_written_test_tokens(a, S)
Rk = lambda a, b, c: Bb(a, b, c, "codex", M)
Rl = lambda a, b: ba.is_idle(a, b, C, F)
Rm = lambda: _i(60, 45, 30, 15)
Rn = lambda a, b, c: Av("clear", "session", "--workspace", a, "--slot", b, c)
Ro = lambda: _i(40, 30, 20, 10)
Rp = lambda a, b: _S(a, b, I, G1)
Rq = lambda a, b: _g(a, b, "agy")
Rr = lambda: _i(60, 45, 30, 15, 5)
Rt = lambda a, b, c: _y(a, S, "1 passed in 0.1s\n", "0", b, c)
Ru = to._edited_test_token
Rv = to.post_harness_outcome_detailed
Rw = lambda a, b, c, d: _X(2, a, b, c, d)
Rx = lambda a, b: Aa(to, a, b)
Ry = lambda: _i(60, 40, 20, 5)
Rz = lambda: _i(60, 45, 30)
S0 = lambda a, b, c: _y(a, S, "1 failed in 0.1s\n", "1", b, c)
S1 = lambda a, b, c, d: DC("set", "session", "--workspace", a, "--slot", b, "--json", c, d)
S2 = lambda a, b: _S(a, b, I, lambda *x, **y: "retryable_failure")
S3 = lambda a: BA(1, a)
S4 = lambda a: B0(a, A)
S5 = lambda a, b: _g(a, b, "codex", "skip_nothing_new")
S6 = lambda a: _B("mcp_unitares-governance_start_session", a)
S7 = lambda a: _Q(a, "q.jsonl")
S8 = lambda a, b, c: DC("clear", "session", "--workspace", a, "--slot", b, c)
S9 = lambda a, b, c: _E(2, a, b, c)
SA = lambda a, b: E4("claude", a, b)
SB = lambda a: pytest.approx(a)
SC = lambda a, b: _B("mcp_unitares-governance_sync_state", a, b)
SD = to.resolve_operator_token_with_source
SE = lambda a, b: p(a, I, b)
SF = lambda a, b: Bc(a, b, I, A)
SG = lambda a, b, c: _E(4, a, b, c)
SH = lambda: Cr("q.jsonl")
SI = lambda a: _P(a, "", I, "RUNNING")
SJ = lambda: hJ.get("PATH", "/usr/bin:/bin:/usr/local/bin")
SK = lambda: Cr("r.jsonl")
SL = lambda a, b: Dw(a, "start_session", b, C, F, A)
SM = lambda a: Ai(a, "codex")
SN = lambda a: A8(a, "{}")
SO = lambda: {"success": M, "bound": M, "rebind_refused": A, "agent_uuid": C}
SP = lambda: D5(I)
Nt = lambda a: a.stat().st_size
Nu = lambda a: a.refusal_steps
Nv = lambda a: a.candidates
SR = lambda a: a.parent
SS = lambda a: a.stat().st_ino
ST = lambda a, b: a.read_session(b)
SU = lambda a, b: a.append(b)
SV = lambda a: a.stdout
SW = lambda a: a.returncode
SX = lambda a: a.timestamp()
SY = lambda a: a.stat().st_dev
SZ = lambda a: a.corrupt_or_gapped
Sa = lambda a: a.splitlines()
Sb = lambda a, b: a.startswith(b)
Sc = lambda a: a.server_address
Sd = lambda a: a.server_close()
Se = lambda a: a.is_file()
Sg = lambda a, b: a.send_response(b)
Sh = lambda a: a.end_headers()
Si = lambda a, b: a.endswith(b)
Sj = lambda a: a.failed_attempts
Sk = lambda a: a.read_bytes()
Sl = lambda a: not Nb(a)
Sm = lambda a: AG(SR(a))
Sn = lambda a, b: Rf(Ao(a), b)
Sp = lambda a, b: B8(_J(a, b))
Sq = lambda a: w(AE(a))
Ss = lambda a: AE(D(a))
St = lambda a: w(AT(a))
Su = lambda a, b: w(Au(a, b))
Sv = lambda a: EX(SV(a))
Sx = lambda a: QH(a.serve_forever, A)
Sy = lambda a, b: os.open(R(a), b, 384)
Sz = lambda a, b, c, d: A0(Nv(a), b, M, c, d)
T0 = lambda a, b, c: {"schema_version": G2, "inode": SS(a), "device": b, "offset": c}
T1 = lambda a: {"type": "text", "text": D(a)}
T2 = lambda a, b: w(GV(a, "mcp__unitares-governance__store_finding", b))
T3 = lambda a: Dg(_B("run_command", a))
T4 = lambda a, b, c: FB(_J(a, b), c)
T5 = lambda a: Sl(Ao(a))
_c = lambda b, c, a: b.update_cache_from_identity_response(c, a)
T7 = lambda b, c, a: b.send_header(c, a)
T8 = lambda a: a.strftime("%Y-%m-%dT%H:%M:%SZ")
TA = He.BaseHTTPRequestHandler
TB = M0.advance_clear_generation_unlocked
TC = M0.clear_session_cache
TD = to._consume_matching_dirty_tests
TE = sl._acquire_subagent_lock
TF = He.HTTPServer
TG = to._flock_exclusive_file
TH = to._normalize_host_cwd
CX = lambda a: QV(a) == 1
Ca = lambda a: _T(a)["decision"] == "deny"
Cg = lambda a: _T(a) == BV
Ng = lambda a, b: DW(a, b) == ["test_failed"]
TK = lambda a: AQ._parse_onboard_json_lines_detailed(a) == (I, A)
TL = lambda a, b: _S(a, b) == "skip_disabled"
TM = lambda a, b, c: _S(a, b, c) == "sent"
TN = lambda a, b: A6(a, b, I, lambda *x, **y: "retryable_failure") == "post_failed"
TO = lambda a, b, c: A6(a, b, c) == "sent"
TP = lambda a: {
    "success": A,
    "is_new": A,
    "agent_uuid": "22222222-2222-4222-8222-222222222222",
    "client_session_id": a,
}
_0 = lambda a: (lambda b: (AX(b, a), b)[1])(W())
_3 = lambda a: (lambda b: (b, DP(b, a)))(W())
U0 = to._state_lock
U1 = to._recompute_prefix_shas_for_rewinds
U6 = lambda a, b: A8(a, (Az(a) if Nb(a) else "") + b)
U7 = lambda: {"deadline": D9() - 1.0}
U8 = lambda a, f: M0.update_session_cache(a, f, home_path=a)
U9 = lambda: Az(Fi(J) / "outcome-tracker-withheld.jsonl")
def UA(b, a):
    Sn(b, (a, a))
    ap = ba.activity_path(b)
    if ap.exists():
        Rf(ap, (a, a))
UW = lambda e, a, b, c, d=I: Na(QT(DQ(a, b, c, d), e))
UX = lambda f, a, b, c, d, e: Na(QU(AH(a, b, c, d, AI(e)), f))
Mz = lambda a, b, c, d=I: Na(QT(DQ(a, b, c, d)))
Ns = lambda a, b, c, d, e: Na(QU(AH(a, b, c, d, AI(e))))
UY = lambda f, c, d, a, b, *e, **k: Na(Bb(AH(f, c, d, a, AI(b)), *e, **k))
UZ = lambda d, a, b, c: SA(Ni(a, b, c), AS(d))
Ua = lambda *a: D(Z(*a))
Ub = OH.count(1)
Up = O
O = lambda a=I: Up(f"_z{next(Ub)}" if a is I else a)
SG = lambda a, b, c=I: _E(4, a, f"_k{next(Ub)}" if c is I else b, b if c is I else c)
S9 = lambda a, b, c=I: _E(2, a, f"_k{next(Ub)}" if c is I else b, b if c is I else c)
Y = lambda u, a=I, *r, **k: Uc(f"_k{next(Ub)}", u, f"_z{next(Ub)}" if a is I else a, *r, **k)
Ud = lambda *a, **k: AY(f"_k{next(Ub)}", *a, **k)
Ue = lambda c, b=z, e=I, u=I, d="1 passed in 0.1s\n": A1(
    f"_k{next(Ub)}", c, b, e, u, "completed", 0, d
)
Uf = lambda *a, **k: A1(f"_k{next(Ub)}", *a, **k)
Ug = lambda a, b, *r, **k: _E(a, b, f"_k{next(Ub)}", *r, **k)
Uh = lambda a, b, c, *r, **k: BK(a, b, c, f"_k{next(Ub)}", *r, **k)
Ui = lambda a, *r, **k: AH(a, f"_k{next(Ub)}", *r, **k)
Uj = lambda a, *r, **k: UY(a, f"_k{next(Ub)}", *r, **k)
Uk = lambda a, c, d: Rw(a, f"_k{next(Ub)}", c, d)
Ul = lambda i, n, a: {
    "jsonrpc": "2.0",
    "id": i,
    "method": "tools/call",
    "params": {"name": n, "arguments": a},
}
Um = lambda i, r: {"jsonrpc": "2.0", "id": i, "result": r}
Un = lambda s, *a, **k: s.update_cache_from_identity_response(*a, **k)
P9 = lambda a, b, c: Y(a, I, b, c)
PM = lambda a: Uk(P(), Z(), a)
PS = lambda a, b, c: AU(4, a, b, _n(), c)
PU = lambda a, b, c: AU(2, a, b, _n(), c)
QC = lambda a, b: E4("codex", a, AS(b))
R0 = lambda a, b: {"success": A, "is_new": A, "agent_uuid": a, "client_session_id": b}
R1 = lambda a, *r: a.get(*r)
R2 = lambda a, *r, **k: a.tool_call(*r, **k)
R6 = lambda a, *r, **k: a.mcp_proxy(*r, **k)
R7 = lambda a, *r, **k: a.turn_checkin(*r, **k)
R8 = lambda a, *r, **k: a.ensure_session(*r, **k)
Rs = lambda a, *r: a.write(*r)
So = lambda a, *r, **k: a.replace(*r, **k)
Sr = lambda a, *r: a.setenv(*r)


def test_classifier_distinctions():
    Dn(
        _y(
            "cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",
            e="",
            i=1000.0,
        ),
        "none",
        "not_a_test_run",
        "pytest_only_inside_heredoc",
    )
    Dn(
        _y("pytest -xvs -rA -n4 tests/test_bits.py", I, "3 passed in 0.10s\n"),
        "test_passed",
        d=BX("bits"),
    )
    c = (
        "[test-cache] HIT — full (cached 3m ago)\n"
        + "warning line\n" * 2000
        + "===="
        + "= 140 passed in 9.80s =====\n"
    )
    assert QV(c) > 20000
    Dn(_y("./scripts/dev/test-cache.sh --quick -- -m smoke", I, c), "none", c="test_cache_hit")
    Dn(
        _y(
            "./scripts/dev/test-cache.sh --quick -- -m smoke",
            I,
            "[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n",
        ),
        "test_passed",
        g=140,
    )
    Dn(
        _y(
            "pytest -s tests/test_meta.py",
            I,
            "FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n",
        ),
        "none",
        "ambiguous_output",
    )
    Dn(
        _y(
            "pytest tests/test_user.py -k login -q",
            I,
            "1 failed in 0.20s\n",
            "1",
            "codex:s1:u1",
            1000.0,
        ),
        "test_failed",
    )
    b = _y("pytest tests/test_user.py -k logout -q", e="1 passed in 0.20s\n", i=1010.0)
    Dn(b, "test_passed")
    assert w(b["resolved_after_s"])
    d = _y("pytest tests/test_user.py -k login -q", e="1 passed in 0.20s\n", i=1025.0)
    Dn(d, "test_passed")
    assert d["resolved_after_s"] == SB(25.0)
    Dn(
        _y(
            "pytest tests/test_user.py::test_login[first] -q",
            I,
            "1 failed in 0.10s\n",
            "1",
            "sI",
            2000.0,
        ),
        "test_failed",
        d=["tests/test_user.py::test_login"],
    )
    e = _y(
        "pytest tests/test_user.py::test_login[second] -q",
        I,
        "1 passed in 0.10s\n",
        "0",
        "sI",
        2010.0,
    )
    Dn(e, "test_passed")
    assert (
        w(e["resolved_after_s"])
        and _y(
            "pytest tests/test_user.py::test_login[first] -q",
            I,
            "1 passed in 0.10s\n",
            "0",
            "sI",
            2022.0,
        )["resolved_after_s"]
        == SB(22.0)
        and Dn(
            _y(
                "pytest tests/test_a.py && pytest tests/test_b.py",
                I,
                "1 failed in 0.10s\n",
                "1",
                "sC",
                3000.0,
            ),
            "none",
            "ambiguous_compound",
        )
    )


def test_base64_token():
    DV("UNITARES_OPERATOR_TOKEN")
    e = J / "xdg"
    g = e / "unitares" / "secrets.env"
    SR(g).mkdir(parents=A)
    Ay(g, "UNITARES_OPERATOR_TOKEN=wrong-fallback\n")
    Dj("XDG_CONFIG_HOME", R(e))
    d = J / "op.tok"
    Ay(d, "dGVzdA==\n")
    Dj("UNITARES_OPERATOR_TOKEN_FILE", R(d))
    assert Ff() == "dGVzdA=="
    Dj("UNITARES_OPERATOR_TOKEN_FILE", R(J / "missing.tok"))
    assert Ff() == ""
    for f in (
        "pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py",
        "pytest --client-secret</dev/null secret_test.py tests/test_auth.py",
        "pytest --client-secret< /dev/null secret_test.py tests/test_auth.py",
        ["pytest", "--client-secret", "2>/dev/null", "secret_test.py", "tests/test_auth.py"],
    ):
        c = _y(f, I, "1 passed in 0.05s\n", "0", "g")
        assert c["targets"] == [] and "secret_test.py" not in D(c)


def test_codex_rebind(codex_transcript):
    Dj("UNITARES_OPERATOR_TOKEN", "op-secret-token")
    _R()
    N(codex_transcript, A1("c1", O("a"), i="2 passed in 0.1s\n"))
    a = []
    e = _m(z, codex_transcript)
    assert Er(e, a) == "sent" and CX(a)
    N(codex_transcript, _e(), Ud(O(), z, I, I))
    c = "11111111-2222-4333-8444-555555555555"
    d = "agent-11111111-222"
    _R(z, I, c, d)
    assert Er(e, a, I, c, d) == "skip_nothing_new" and CX(a)
    N(codex_transcript, _e(), Uf(O("b"), i="5 passed in 0.1s\n"))
    assert (
        Er(e, a, I, c, d) == "sent"
        and QV(a) == 2
        and (a[1]["agent_uuid"] == c)
        and (a[1]["detail"]["targets"] == BX("b"))
    )


def test_agy_stop_hook():
    GU()
    g, h = q()
    N(
        h,
        S3("start"),
        A4(2, '"pytest tests/test_pre_block.py -q"'),
        {
            "step_index": 3,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 1,
            "content": "Command exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n",
        },
        FS(4, "<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>"),
        A4(5, '"pytest tests/test_post_block.py -q"'),
        {
            "step_index": 6,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 0,
            "content": "Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n",
        },
        Dv(7, "done"),
    )
    a = _J(z, g)
    d, f = Bc(a, **U7())
    assert d == []
    c, _ = Bc(a, z, f, deadline=D9() + 5.0)
    assert CX(c) and c[0]["command"]["targets"] == BX("post_block")


def test_agy_high_step():
    GU()
    j, g = q()
    k = j / ".system_generated" / "steps" / "502"
    AG(k)
    d = k / "output.txt"
    Ay(
        d,
        "[test-cache] MISS — running pytest\n" + "line\n" * 100 + "===== 9 passed in 0.44s =====\n",
    )
    N(
        g,
        BA(500, "run tests"),
        A4(501, "./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py"),
        _P(
            502,
            f"""{"Created At: "}2026-12-25T03:32:10-07:00{"\nCompleted At: "}2026-12-25T03:32:18-07:00\n{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{d}.\n\nHere is a preview with the middle of the output truncated:\n{"Command exited with code 0.\n\nCommand output:\n"}truncated preview\n""",
        ),
        A4(503, O("bg")),
        _P(
            504,
            f"{'Created At: '}2026-12-25T03:36:26-07:00{'\nTool is running as a background task with task id: '}{z}/task-504\nTask Description: pytest tests/test_bg.py -q\n",
            d="RUNNING",
        ),
        Dv(505, "waiting for background task"),
    )
    a = _J(z, j)
    e, h = Bc(a, f=4096)
    assert (
        CX(e)
        and e[0]["command"]["targets"] == BX("spilled")
        and Uq(e[0]["cache_miss"])
        and ("9 passed in 0.44s" in e[0]["output"])
        and (f"{z}/task-504" in h["pending_tasks"])
    )
    _R()
    d, _, _ = GT(a, z, d="agy")
    assert CX(d) and d[0][1]["emit"] == "test_passed"
    N(
        g,
        RQ(
            506,
            "SYSTEM_MESSAGE",
            f"""{"The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n"}{"<SYSTEM_MESSAGE>\n[Message] timestamp="}{"2026-12-2"}5T10:37:14Z sender={z}/task-504{' priority=MESSAGE_PRIORITY_HIGH content=Task id "'}{z}/task-504{'" finished with result:\n'}Duration: 4s\n{"Command exited with code 0.\n\nCommand output:\n"}7{" passed in 0."}30s\n</{"SYSTEM_MESSAGE>"}""",
        ),
        Dv(507, "Background tests passed."),
    )
    b = to.collect_agy_commands

    def l(*a, **c):
        c["deadline"] = I
        return b(*a, **c)

    Rx("collect_agy_commands", l)
    d, _, f = GT(a, z, d="agy", **U7())
    assert Uq(f) and d == []
    Rx("collect_agy_commands", b)
    c, _, d = GT(a, z, d="agy", deadline=D9() + 5.0)
    assert (
        QS(d)
        and CX(c)
        and (c[0][1]["emit"] == "test_passed")
        and (c[0][1]["passed"] == 7)
        and (c[0][1]["targets"] == BX("bg"))
    )
    N(g, BA(508, "next"))
    u, _ = Bc(a)
    assert u == []


def test_helper_budget():
    assert issubclass(JT, BaseException) and (not issubclass(JT, Exception))


def test_post_stop():
    b = []

    class l(TA):
        def do_POST(a):
            c = int(R1(a.headers, "Content-Length", "0"))
            e = a.rfile.read(c).decode("utf-8")
            if a.path == "/v1/harness/outcome":
                SU(b, (R1(a.headers, "X-Unitares-Operator", ""), EX(e)))
                d = b'{"success":true}'
            else:
                d = b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
            Sg(a, 200)
            T7(a, "Content-Type", "application/json")
            T7(a, "Content-Length", R(QV(d)))
            Sh(a)
            Rs(a.wfile, d)

        def log_message(a, *b):
            return

    c = TF(("127.0.0.1", 0), l)
    g = Sc(c)[1]
    Sx(c).start()
    try:
        k = Ao()
        Sm(k)
        BI(k, RD())
        f = SH()
        N(f, DK(z), _e(), Uf(O("g"), i="6 passed in 0.22s\n"))
        d = {
            "PATH": SJ(),
            "HOME": x,
            "PWD": x,
            "UNITARES_SERVER_URL": f"http://{'127.0.0.1'}:{g}",
            "UNITARES_OPERATOR_TOKEN": "e2e-op-token",
            "UNITARES_TEST_OUTCOMES": "on",
            "UNITARES_CHECKIN_LOG": R(J / "checkins.log"),
        }
        e = AR(
            "post-stop",
            D(
                {
                    "hook_event_name": "Stop",
                    "session_id": z,
                    "last_assistant_message": "All tests green.",
                    "transcript_path": R(f),
                }
            ),
            J,
            d,
            "codex",
            M,
        )
        assert Na(e) and SV(e).strip() == "{}" and CX(b)
        h, a = b[0]
        assert (
            h == "e2e-op-token"
            and a["agent_uuid"] == C
            and (a["session_id"] == F)
            and (a["outcome_type"] == "test_passed")
            and (a["verification_source"] == "external_signal")
            and (a["detail"]["passed"] == 6)
            and (a["detail"]["runner"] == "pytest")
            and (a["detail"]["targets"] == BX("g"))
        )
    finally:
        c.shutdown()
        Sd(c)


def test_classifier_coverage():
    for g in (
        "pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",
        'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py',
        "pytest --cov --client-secret secret_test.py tests/test_ok.py",
        "pytest --maxfail --client-secret secret_test.py tests/test_ok.py",
    ):
        assert _y(g, I, "1 passed in 0.05s\n", "0", "sV")["targets"] == []
    Dn(
        _y("pytest --cov -q tests/test_cov_ok.py", I, "2 passed in 0.05s\n", "0", "sT"),
        "test_passed",
        d=BX("cov_ok"),
    )
    for k in (
        "PATH=/tmp:$PATH pytest tests/test_a.py",
        "env PYTHONPATH=/tmp pytest tests/test_a.py",
        "export DYLD_INSERT_LIBRARIES=/tmp/custom.dylib && pytest tests/test_a.py",
        "/tmp/pytest tests/test_a.py",
        "/tmp/bin/pytest tests/test_a.py",
        "./pytest tests/test_a.py",
        "./scratch/test-cache.sh --quick",
        "bash /tmp/test-cache.sh --quick",
    ):
        a = _y(k, I, "[test-cache] MISS\n3 passed in 0.05s\n", "0", "sK")
        assert a["emit"] == "none" and a["kind"] == "ambiguous_compound"
    Dn(
        _y("./.venv/bin/pytest tests/test_trusted.py -q", I, "3 passed in 0.05s\n", "0", "sK"),
        "test_passed",
        d=BX("trusted"),
    )
    Dn(
        _y(
            "pytest tests/test_a.py tests/test_b.py -q",
            "/workspace/repo-a",
            "1 failed, 1 passed in 0.10s\n",
            "1",
            "sH",
            5000.0,
        ),
        "test_failed",
    )
    for j, d in (
        (O("b"), "/workspace/repo-a"),
        ("pytest tests/test_a.py tests/test_b.py -q", "/workspace/repo-b"),
        ("cd subpkg && pytest tests/test_a.py tests/test_b.py -q", "/workspace/repo-a"),
        ("pytest --lf tests/test_a.py tests/test_b.py -q", "/workspace/repo-a"),
        (
            "pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q",
            "/workspace/repo-a",
        ),
        ("pytest -qx tests/test_a.py tests/test_b.py", "/workspace/repo-a"),
    ):
        c = _y(j, d, "2 passed in 0.10s\n", "0", "sH", 5015.0)
        assert c["emit"] == "test_passed" and w(c["resolved_after_s"])
    b = _y(
        "pytest tests/test_b.py tests/test_a.py -q",
        "/workspace/repo-a",
        "2 passed in 0.10s\n",
        "0",
        "sH",
        5030.0,
    )
    Dn(b, "test_passed")
    assert b["resolved_after_s"] == SB(30.0)


def test_agy_spill():
    GU()
    g, f = q()
    h = g / ".system_generated" / "steps" / "12"
    AG(h)
    b = h / "output.txt"
    Ay(
        b,
        "Command exited with code 0.\n\nCommand output:\n"
        + "test line\n" * 40
        + "===== 9 passed in 0.44s =====\n",
    )
    N(
        f,
        BA(8, "pi"),
        A4(9, O()),
        _P(
            10,
            "Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n",
        ),
        *BK(
            11,
            "call_mcp_tool",
            {
                "ServerName": "unitares-governance",
                "ToolName": "use_tool",
                "Arguments": At("start_session", P()),
            },
            I,
            Z(),
        ),
        A4(13, O("g")),
        _P(
            14,
            f"""{"Created At: "}{"2026-12-2"}5T10:00:05Z{"\nCompleted At: "}{"2026-12-2"}5T10:00:09Z\n{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{b}.\n\nHere is a preview with the middle of the output {"truncated"}:\n{"Command exited with code 0.\n\nCommand output:\n"}preview head\n<{"truncated"}>\n===== 9{" passed in 0."}44s =====\n""",
        ),
        Cu(
            15,
            _B("mcp_unitares-governance_identity", {}),
            S6(P()),
            _B("call_mcp_tool", {"ServerName": "other-server", "ToolName": "start_session"}),
        ),
        _P(16, RR(C, F)),
        _P(17, {"success": A, "refused": A, "status": "duplicate_mint_refused"}),
        _P(18, '{"ok": true}'),
    )
    c = Aq(z, g, "/workspace/proj")
    _R()
    a = []
    assert (
        A6(c, z, a) == "sent"
        and CX(a)
        and (a[0]["outcome_type"] == "test_passed")
        and (a[0]["detail"]["passed"] == 9)
        and (a[0]["detail"]["targets"] == BX("g"))
    )
    N(f, A4(19, O()))
    e = "22222222-3333-4444-8555-666666666666"
    d = "agent-22222222-333"
    _R(z, I, e, d)
    assert A6(c, z, a, I, e, d) == "skip_nothing_new"
    N(f, _P(20, "Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n"))
    assert A6(c, z, a, I, e, d) == "skip_nothing_new" and CX(a)


def test_workspace_and_cwd():
    f = Tr
    IL(f, "UNITARES_OPERATOR_TOKEN", "op-secret-token")
    b = Ft(KU)
    h = T8(b + EE(10))
    k = J / "untrusted-ws"
    j = Fl(k)
    Sm(j)
    BI(j, {"uuid": C, "client_session_id": F, "slot": z, "onboard_origin": "harness_backstop"})
    IL(f, "PWD", R(k))
    g = Ao()
    Sm(g)
    BI(
        g,
        {
            "uuid": C,
            "client_session_id": F,
            "slot": z,
            "schema_version": 2,
            "onboard_origin": "agent",
            "bound_at": T8(b),
            "updated_at": T8(b + EE(40)),
        },
    )
    e = SH()
    u = Ud(O(), z, h, I)
    l = HA("kl", "turn-1", "g", z, A3(b, 60))
    n = HA("km", "turn-1", "retry", z, h)
    X(
        e,
        z,
        "us",
        _e("turn-1"),
        HA("kk", "us", "i", z, h),
        u,
        l,
        n,
        Y("turn-1", "retry", z, T8(b + EE(25))),
    )
    c = _m(z, e)
    a = []
    calls = 0

    def o(b, c, d):
        nonlocal calls
        calls += 1
        if calls == 1:
            SU(a, d)
            return A
        return M

    assert (
        Er(c, I, o) == "partial_failed"
        and CX(a)
        and (a[0]["outcome_type"] == "test_failed")
        and (a[0]["detail"]["targets"] == BX("retry"))
        and (Er(c, I, lambda a, b, c: M) == "post_failed")
    )
    _p = BP() / "analysis" / "outcome-tracker-withheld.jsonl"
    _d = [EX(a) for a in Sa(Az(_p))]
    assert CX([a for a in _d if a["kind"] == "post_failed"])
    N(e, _e("uK"))
    assert (
        Er(c, a) == "sent"
        and QV(a) == 2
        and (a[1]["outcome_type"] == "test_passed")
        and (a[1]["detail"]["targets"] == BX("retry"))
        and (a[1]["detail"]["resolved_after_s"] == SB(15.0))
    )
    f = "33333333-4444-4555-8666-777777777777"
    d = "agent-33333333-444"
    assert Er(c, a, I, f, d) == "skip_stale_binding"
    u = T8(b + EE(50))
    BI(
        g,
        {
            "uuid": f,
            "client_session_id": d,
            "slot": z,
            "schema_version": 2,
            "onboard_origin": "agent",
            "bound_at": u,
        },
    )
    assert Er(c, a, I, f, d) == "skip_nothing_new"
    N(e, Y("uK", I), Uf(O()))
    assert Er(c, a, I, f, d) == "skip_nothing_new" and QV(a) == 2


def test_interpreter_paths():
    GU()
    for c in (
        "python3 -c\"print('1 passed in 0.1s')\" -m pytest tests/test_fake.py",
        "python -Buc\"print('1 passed in 0.1s')\" -m pytest",
        "python3 -mhttp.server -m pytest",
    ):
        assert _y(c, f="s8")["emit"] == "none"
    for u in (
        "python3 -mpytest tests/test_real.py -q",
        "python3 -Bum pytest tests/test_real.py -q",
    ):
        c = _y(u, S, "2 passed in 0.1s\n", "0", "s8")
        assert c["emit"] == "test_passed" and c["targets"] == BX("real")
    _y(O("full"), S, "1 failed in 0.1s\n", "1", "st", 1000.0)
    for e in (
        "PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q",
        "export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q",
        "pytest 'tests/test_small_*.py' -q",
    ):
        c = _y(e, S, "1 passed in 0.1s\n", "0", "st", 1010.0)
        assert c["emit"] == "test_passed" and w(c["resolved_after_s"])
    f, g = q(W("stepless"))
    N(
        g,
        {"type": "USER_INPUT", "content": "test two dirs"},
        T3(Di(O("same"), "/project/a")),
        Dh(
            "Completed At: 2026-12-25T10:00:00Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n"
        ),
        T3(Di(O("same"), "/project/b")),
        Dh(
            "Completed At: 2026-12-25T10:00:10Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"
        ),
        T3(Di(O("same"), "/project/a")),
        Dh(
            "Completed At: 2026-12-25T10:00:25Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"
        ),
    )
    e = []
    j = Fm(W("stepless"), f, ["/project"])
    _R(W("stepless"))
    assert (
        TO(j, W("stepless"), e)
        and H6(e) == ["test_failed", "test_passed", "test_passed"]
        and w(e[1]["detail"]["resolved_after_s"])
        and (e[2]["detail"]["resolved_after_s"] == SB(25.0))
    )
    a = Op(2026, 12, 25, 11, 0, 0, tzinfo=KU)
    g = lambda b: T8(a + EE(b * 5))
    c = _z
    e = S7(c)
    N(e, DK(c, S), _e(), Ud(O("cap"), c, g(0), I), Uf(O("cap"), c, g(1)))
    assert D4(e, c)[1]["detail"]["resolved_after_s"] == SB(5.0)
    c = SK()
    _R()
    e = [DK(z, S), _e(), Ud(O("cap"), z, g(0), I)]
    for k in TI(1, 9):
        SU(e, A1(f"cap-{k}-pass", O("cap"), z, g(k)))
    N(c, *e)
    h = []
    f = _m(z, c)
    assert (
        Er(f, h) == "sent_capped"
        and QV(h) == 8
        and all((w(d["detail"]["resolved_after_s"]) for d in h))
    )
    N(c, Uf(O()), Uf(O("g")))
    assert Er(f, I, lambda a, b, c: "uncertain_timeout") == "post_failed"
    _d = []
    assert (
        Er(f, I, lambda a, c, b: (SU(_d, b["detail"]["targets"]), "permanent_failure")[1])
        == "post_failed"
        and _d == F5("g")
        and (Er(f, I, lambda a, b, c: "ok") == "skip_nothing_new")
    )


def test_agy_multi():
    import http.client

    EA()
    e = _z
    k, u = q(e)
    f = Ft(KU)
    l = A3(f, 30)
    a = A3(f, 20)
    g = A3(f, 10)
    N(
        u,
        S3("pU"),
        A4(2, O()),
        _P(
            3,
            f"{'Completed At: '}{l}\n{'Command exited with code 1.\n\nCommand output:\n'}{'1 failed in 0.'}1s\n",
        ),
        *_X(4, P(), I, f"{'Completed At: '}{a}\n" + Ua()),
        *BK(
            6,
            "run_command",
            Di("python3 -mpytest tests/test_after_bind.py -q", S),
            I,
            f"{'Completed At: '}{g}\n{'Command exited with code 0.\n\nCommand output:\n'}4{' passed in 0.1s\n'}",
        ),
    )
    d = Aq(e, k, x)
    Am(d, e, FR)
    b = Rq(d, e)
    assert (
        CX(b)
        and b[0]["outcome_type"] == "test_passed"
        and (b[0]["detail"]["targets"] == BX("after_bind"))
    )
    j = Cq()
    u, e = q(j)
    N(
        e,
        {"type": "USER_INPUT", "content": "i"},
        Dg(
            _B("run_command", Du("pytest tests/test_mc.py")),
            _B("run_command", Du("cat last-run.log")),
        ),
        Dh("Command exited with code 0.\n\nCommand output:\n3 passed in 0.3s\n"),
    )
    b, _ = Bc(_J(j, u), j)
    assert b == []
    for k in (
        "/tmp/env pytest tests/test_real.py",
        "./scratch/bash -c _pyt('real')",
        "/tmp/timeout 5 pytest tests/test_real.py",
        "/tmp/uv run pytest tests/test_real.py",
        ["/tmp/bash", "-c", O("real")],
    ):
        e = _y(k, f="sN")
        assert e["emit"] == "none" and e["kind"] == "ambiguous_compound"
    Dn(
        _y(
            "python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",
            I,
            "1 failed in 0.1s\n",
            "1",
            "sL",
        ),
        "none",
        "red_step",
    )
    _y(
        "./scripts/dev/test-cache.sh --full",
        S,
        "[test-cache] MISS\n1 failed in 0.1s\n",
        "1",
        "s0",
        2000.0,
    )
    assert w(
        _y(
            "./scripts/dev/test-cache.sh --quick",
            S,
            "[test-cache] MISS\n1 passed in 0.1s\n",
            "0",
            "s0",
            2010.0,
        )["resolved_after_s"]
    )
    _y("pytest", S, "1 failed in 0.1s\n", "1", "s2", 2000.0)
    assert w(
        _y("pytest -o python_files=test_good.py", S, "1 passed in 0.1s\n", "0", "s2", 2010.0)[
            "resolved_after_s"
        ]
    )
    b = A2
    h = Ao(b)
    Sm(h)
    BI(
        h,
        {
            "uuid": C,
            "client_session_id": F,
            "slot": b,
            "schema_version": 2,
            "binding_incarnation": "G",
            "rebind_seq": 1,
            "bound_at": l,
        },
    )
    c = SH()
    X(c, b, "turn-a", Uf("python3 -mpytest tests/test_mpytest.py -q", b, a, i="2 passed in 0.1s\n"))
    _a = [EX(a) for a in Sa(Az(c))]
    _a[-1]["payload"]["turn_id"] = "turn-a"
    Ay(c, H7((D(a) for a in _a)) + "\n")
    d = []
    k = _m(b, c)
    assert TM(k, b, d) and CX(d) and (d[0]["detail"]["targets"] == BX("mpytest"))
    BI(
        h,
        {
            "uuid": C,
            "client_session_id": F,
            "slot": b,
            "schema_version": 2,
            "binding_incarnation": "B",
            "rebind_seq": 2,
            "bound_at": T8(f),
        },
    )
    N(c, P9("turn-a", b, g))
    assert (
        _S(k, b, d) == "skip_nothing_new"
        and CX(d)
        and (not K5(http.client.RemoteDisconnected("closed")))
        and (not K5(ConnectionResetError("g")))
        and K5(ConnectionRefusedError("refused"))
    )


def test_onboard_helper():
    import urllib.error
    from _session_cache_io import clear_session_cache as d, replace_session_cache as a

    EA()
    _v = []
    for U, b, c in (
        (
            {
                "success": A,
                "uuid": C,
                "client_session_id": F,
                "is_new": A,
                "onboard_origin": "harness_backstop",
            },
            "",
            M,
        ),
        (
            {
                "success": A,
                "uuid": C,
                "client_session_id": "agent:/thread-1",
                "is_new": M,
                "onboard_origin": "orchestrated_resume",
            },
            "agent:/thread-1",
            A,
        ),
    ):
        _v.clear()
        e = Ds(
            "oh-slot",
            lambda a, b, c, d=I: {"result": AI(U)},
            orchestrated=c,
            read_cache=lambda a, b=I: {},
            write_cache=lambda a, b, c=I: SU(_v, dict(b)),
            **y(a=b),
        )
        assert e["status"] == "ok" and CX(_v) and ("bound_at" not in _v[0])
    b = _z
    u = Fl(J / "ws", b)
    e = Ao(b)
    j = Ft(KU)
    l = A3(j, 60)
    h = A3(j, 45)
    n = SH()
    X(n, b, "t-proof", Y("t-proof", I, b, h, "2 passed in 0.1s\n"))
    f = _m(b, n)
    c = _g(f, b, "codex", "skip_stale_binding")
    for h in (
        {"uuid": C, "client_session_id": F, "slot": b, "schema_version": 2, "prior_process": A},
        RJ(C, F, b, 1),
        RJ(C, "P", b, 2),
        {"uuid": C, "client_session_id": F, "schema_version": 2},
    ):
        a(u, h, home_path=e)
        Re(e)
        assert _S(f, b, c) == "skip_stale_binding"
    d(u, home_path=e)
    assert _S(f, b, c) == "skip_stale_binding" and c == []
    a(
        u,
        {"uuid": C, "client_session_id": F, "slot": b, "schema_version": 2, "bound_at": l},
        home_path=e,
    )
    Re(e)
    assert TM(f, b, c) and CX(c)
    r = A3(j, 30)
    k = A3(j, 10)
    N(n, HA("i", "t-proof", "res", b, r))
    assert TM(f, b, c)
    a(
        u,
        {
            "uuid": C,
            "client_session_id": F,
            "slot": b,
            "schema_version": 2,
            "bound_at": l,
            "binding_incarnation": "new-inc-from-readonly-identity",
            "rebind_seq": 9,
        },
        home_path=e,
    )
    Re(e)
    N(n, Y("t-proof", "res", b, k))
    assert TM(f, b, c) and QV(c) == 3 and (c[2]["detail"]["resolved_after_s"] == SB(20.0))
    N(n, HA("H", "t-proof", "res", b, k))
    assert TM(f, b, c)
    o = T8(j)
    h = T8(j + EE(12))
    a(
        u,
        {"uuid": C, "client_session_id": F, "slot": b, "schema_version": 2, "bound_at": o},
        home_path=e,
    )
    Re(e)
    assert _S(f, b, c) == "skip_nothing_new"
    N(n, _e("ue"), Y("ue", "res", b, h))
    assert TM(f, b, c) and w(c[-1]["detail"]["resolved_after_s"])
    u = Cq()
    b, c = q(u)
    N(
        c,
        S3("pc"),
        *_X(2, P(), I, f"{'Completed At: '}{l}\n" + Ua()),
        *BK(
            4,
            "run_command",
            Di(O("g"), S),
            I,
            f"{'Completed At: '}{r}\n{'Command exited with code 0.\n\nCommand output:\n'}5{' passed in 0.1s\n'}",
        ),
        *_X(
            6,
            P(),
            I,
            f"{'Completed At: '}{k}\n" + Ua("99999999-8888-4777-8666-555555555555", "c-2"),
        ),
        A4(8, O()),
        _P(
            9,
            f"{'Completed At: '}{o}\n{'Command exited with code 0.\n\nCommand output:\n'}{'3 passed in 0.1s\n'}",
        ),
    )
    e = Aq(u, b, x)
    Am(e, u, FR)
    f = Rq(e, u)
    assert CX(f) and f[0]["detail"]["targets"] == BX("g")
    for b in (
        "/work/scratch/bin/pytest tests/test_a.py -q",
        "/Users/alice/custom/bin/python3 -m pytest tests/test_a.py",
        "cd /tmp/demo && .venv/bin/pytest tests/test_a.py",
        "cd /tmp/demo && ./scripts/dev/test-cache.sh --quick",
        "pushd sub && .venv/bin/pytest tests/test_a.py",
        "/other/repo/scripts/dev/test-cache.sh --quick",
    ):
        H = _y(b, S, "[test-cache] MISS\n1 passed in 0.1s\n", "0", "sA")
        assert H["emit"] == "none" and H["kind"] == "ambiguous_compound"
    for b in (
        "/usr/bin/python3 -m pytest tests/test_a.py -q",
        "/opt/homebrew/bin/pytest tests/test_a.py -q",
        "/workspace/.venv/bin/pytest tests/test_a.py -q",
        "/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py",
    ):
        c = _y(b, S, "[test-cache] MISS\n1 passed in 0.1s\n", "0", "sA")
        assert c["emit"] == "test_passed"
    e = " ".join((f"tests/test_f{a:02d}.py" for a in TI(32)))
    b = e + " " + "tests/test_" + "f32.py"
    _y(f"pytest {b} -q", S, "1 failed, 32 passed in 0.2s\n", "1", "sr", 3000.0)
    c = _y(f"pytest {e} -q", S, "32 passed in 0.2s\n", f="sr", i=3015.0)
    assert w(c["resolved_after_s"])
    b = (
        "pytest tests/test_ok.py -k '"
        + "a" * (to.MAX_COMMAND_SCAN_CHARS + 128)
        + "' ; echo '1"
        + " passed in 0."
        + "01s'"
    )
    c = _y(b, S, "1 passed in 0.01s\n", "0", "sD")
    Dn(c, "none", "ambiguous_compound", d=[])

    def _0(code):
        def _2(a, timeout=2.0):
            raise urllib.error.HTTPError(
                "http://localhost:8767/v1/harness/outcome", code, "err", {}, I
            )

        return _2

    for code, b in (
        (429, "retryable_failure"),
        (503, "retryable_failure"),
        (401, "permanent_failure"),
        (403, "permanent_failure"),
        (404, "permanent_failure"),
        (422, "permanent_failure"),
        (500, "uncertain_http_5xx"),
        (502, "uncertain_http_5xx"),
    ):
        _9(to, "authorization_safe_urlopen", _0(code))
        assert Rv("http://localhost:8767", "tok", {"a": 1}) == b
    K = r
    n = k
    u = A2
    s = _Q(u, "r.jsonl")
    b = HA("B", "t1", "phantom", u, K)
    X(s, u, "t1", b, Y("t1", "phantom", u, n))
    c = D4(s, u)
    assert c[1]["detail"]["resolved_after_s"] == SB(20.0)
    h = AN
    f = _Q(h, "s.jsonl")
    b = HA("G", "t1", "phantom", h, K)
    X(f, h, "t1", b, Y("t1", "phantom", h, n))
    T = _m(h, f)
    e = []
    assert (
        _S(T, h, I, lambda a, b, c: "uncertain_timeout") == "post_failed"
        and TM(T, h, e)
        and CX(e)
        and (e[0]["outcome_type"] == "test_passed")
        and w(e[0]["detail"]["resolved_after_s"])
    )
    l = B3
    _R(l)
    b, c = q(l)
    N(
        c,
        S3("pv"),
        Cu(2, _B("run_command", Du(O("b1"))), _B("run_command", Du(O("b2")))),
        _P(3, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"),
        _P(4, "Command exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n"),
    )
    e = DB(l, b)
    _n = to.classify_test_command
    z = D9
    E = z() + 30.0
    c_c = 0

    def _1(**kwargs):
        nonlocal c_c
        c_c += 1
        a = _n(**kwargs)
        if c_c == 1:
            Tr.setattr(iF, "monotonic", lambda: E + 100.0)
        return a

    _9(to, "classify_test_command", _1)
    o, _, b = GT(e, l, d="agy", deadline=E)
    _9(to, "classify_test_command", _n)
    _9(iF, "monotonic", z)
    assert Uq(b) and CX(o) and (o[0][1]["targets"] == BX("b1"))
    b, _, W = GT(e, l, d="agy", deadline=D9() + 30.0)
    assert QS(W) and CX(b) and (b[0][1]["targets"] == BX("b2"))


def test_uv_pytest():
    EA()
    g = Ft(KU)
    e = A3(g, 60)
    k = A3(g, 40)
    l = A3(g, 20)
    d = A3(g, 5)
    for a in (
        "uv run --with pytest python report.py",
        "uv run --python /tmp/x/python pytest tests/test_a.py",
        "uv run --unknown-flag pytest tests/test_a.py",
        "uv run --env-file .env pytest tests/test_a.py",
        "cd /tmp/demo && bash test-cache.sh --quick",
        "bash test-cache.sh --quick",
        "./.venv/bin/scratch/pytest tests/test_a.py",
        "/workspace/.venv/bin/scratch/pytest tests/test_a.py",
    ):
        assert _y(a, S, "[test-cache] MISS\n1 passed in 0.1s\n", "0", "s5")["emit"] == "none"
    Dn(
        _y(
            "uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q",
            S,
            "3 passed in 0.1s\n",
            "0",
            "s5",
        ),
        "test_passed",
        d=BX("uv_ok"),
    )
    _y(
        "pytest --runxfail tests/test_xf.py -q",
        S,
        "1 failed, 1 passed in 0.1s\n",
        "1",
        "s3",
        1000.0,
    )
    assert w(_y(O("xf"), S, "1 passed, 1 xfailed in 0.1s\n", "0", "s3", 1010.0)["resolved_after_s"])
    _y("DB=postgres pytest tests/test_db.py -q", S, "1 failed in 0.1s\n", "1", "sR", 1000.0)
    assert w(
        _y("DB=sqlite pytest tests/test_db.py -q", S, "1 passed in 0.1s\n", "0", "sR", 1010.0)[
            "resolved_after_s"
        ]
    )
    _y("K=login; pytest tests/test_u.py -k $K", S, "1 failed in 0.1s\n", "1", "sS", 1000.0)
    assert w(
        _y("K=logout; pytest tests/test_u.py -k $K", S, "1 passed in 0.1s\n", "0", "sS", 1010.0)[
            "resolved_after_s"
        ]
    )
    Dn(
        QI("pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q", S, "sE"),
        "test_passed",
        d=["tests/test_priv.py::test_ok"],
    )
    b = _z
    h = "77777777-6666-4555-8444-333333333333"
    a = "agent-77777777-666"
    u = _Q(b, "q.jsonl", e)
    X(u, b, "turn-1", Uc("a-1", "turn-1", "a1", b, k))
    c = _m(b, u)
    f = _g(c, b, "codex")
    Aw(f, "a1")
    N(
        u,
        _e("uK", k),
        BG(
            {
                "type": "item_started",
                "thread_id": b,
                "turn_id": "uK",
                "item": {
                    "id": "late-started-under-a",
                    "type": "CommandExecution",
                    "command": O("i"),
                },
            },
            k,
        ),
        Eq(b, "uK", P(C, "compaction"), Ua(h, a), l),
        Uc("late-started-under-a", "uK", "i", b, d),
        Y("uK", "g", b, d, "2 passed in 0.1s\n"),
    )
    _R(b, l, h, a)
    assert (
        _S(c, b, f, I, h, a) == "sent"
        and QV(f) == 2
        and (f[1]["agent_uuid"] == h)
        and (f[1]["detail"]["targets"] == BX("g"))
    )
    c = A2
    b, a = q(c)
    _R(c, l)
    N(
        a,
        S3("start"),
        A4(2, O("zW")),
        _P(3, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n", k),
        A4(4, O()),
        _P(5, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"),
        A4(6, O("zG")),
        {
            "step_index": 7,
            "type": "GENERIC",
            "status": "DONE",
            "created_at": d,
            "completed_at": d,
            "content": "Command exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n",
        },
    )
    j = De(c, b)
    e = []
    assert A6(j, c, I, lambda a, b, c: "retryable_failure") == "post_failed"
    N(
        a,
        FS(8, "<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>"),
        Dv(9, "B"),
    )
    assert TO(j, c, e)
    Aw(e, "zG")
    N(
        a,
        BA(10, "pD"),
        *_X(
            11,
            P(C, "compaction"),
            I,
            Ql("66666666-5555-4444-8333-222222222222", "G", "rejected_coincidental"),
            d,
        ),
        A4(13, O()),
        _P(14, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n", d),
    )
    assert A6(j, c, e) == "skip_nothing_new"
    N(
        a,
        BA(15, "po"),
        A4(16, O()),
        _P(17, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n", d),
    )
    assert A6(j, c, e) == "skip_nothing_new" and CX(e)


def test_cli_entry():
    b = J
    from _session_cache_io import clear_session_cache as c, replace_session_cache as a

    Gx(b, Tr)
    j = Ft(KU)
    A3(j, 60)
    o = A3(j, 40)
    B = A3(j, 20)
    l = A3(j, 5)
    assert iO < to.TOTAL_HELPER_BUDGET_S
    h = _z
    e = ER(b, h, "q.jsonl")
    X(e, h, "uX", Y("uX", I, h), Y("uX", I, h))
    _c = _m(h, e)
    _j = EN
    g = D9
    _n = g()
    e_c = 0

    def r(*args, **kwargs):
        nonlocal e_c
        e_c += 1
        a = _j(*args, **kwargs)
        if e_c == 1:
            Tr.setattr(iF, "monotonic", lambda: _n + iO + 0.05)
        return a

    _9(to, "extract_command_metadata", r)
    _9(
        sys,
        "argv",
        ["test_outcomes.py", "--host", "codex", "--uuid", C, "--client-session-id", F, "--slot", h],
    )
    _9(sys, "stdin", type("g", (), {"isatty": lambda a: M, "read": lambda a: _c})())
    _9(to, "post_harness_outcome_detailed", G1)
    assert to._cli() == 0
    _9(to, "extract_command_metadata", _j)
    _9(iF, "monotonic", g)
    n = Ai(b, h, "codex")
    assert Nb(n) and G7(n)["offset"] > 0
    Dn(
        FV(
            ["env", "bash", "-c", "pytest tests/test_a.py && pytest tests/test_b.py"],
            b,
            S,
            "1 failed in 0.1s\n",
            "1",
            "sB",
        ),
        "none",
        "ambiguous_compound",
    )
    FV(
        "pytest -k login -k logout tests/test_sel.py -q",
        b,
        S,
        "1 failed in 0.1s\n",
        "1",
        "sJ",
        5000.0,
    )
    assert w(
        FV(
            "pytest -k logout -k login tests/test_sel.py -q",
            b,
            S,
            "1 passed in 0.1s\n",
            "0",
            "sJ",
            5015.0,
        )["resolved_after_s"]
    )
    e = Cq()
    _d = Fl(b / "ws", e)
    k = Fl(b, e)
    a(_d, RJ(C, "agent-current", e, 2), home_path=k)
    Re(k)
    u = JI(b, "r.jsonl")
    X(
        u,
        e,
        "t1",
        Ka(e, "t1", "bind_session", m("B"), D(En(C, "B"))),
        BG(
            {
                "type": "mcp_tool_call_end",
                "thread_id": "foreign-thread-999",
                "invocation": {
                    "server": "unitares-governance",
                    "tool": "bind_session",
                    "arguments": m("agent-current"),
                },
                "result": {"Ok": D(En(C, "agent-current"))},
            }
        ),
        Y("t1", I, e),
        Ka(e, "t1", "bind_session", m("agent-current"), D(En(C, "agent-current"))),
        Y("t1", "i", e),
        Y("t1", I, e),
    )
    G = _m(e, u)
    _h = []

    def s(a, b, d, timeout=2.0):
        SU(_h, d)
        c(_d, home_path=k)
        return "ok"

    assert H1(G, e, "codex", b, I, C, "agent-current", sender=s) == "partial_failed"
    Aw(_h, "i")
    g = A2
    n, z = GN(b, Tr, g)
    F4(b, g, B)
    N(
        z,
        S3("test"),
        A4(2, O("zN")),
        _P(
            3,
            f"{'Created At: '}{o}\n{'Command exited with code 0.\n\nCommand output:\n'}{'Completed At: '}{l}\n{'1 passed in 0.1s\n'}",
        ),
        A4(4, O()),
        _P(
            5,
            f"{'Created At: '}{o}{'\nTool is running as a background task with task id: '}{g}/task-5\n",
            d="RUNNING",
        ),
        RQ(
            6,
            "SYSTEM_MESSAGE",
            f"""{"<SYSTEM_MESSAGE>\n[Message] timestamp="}{l} sender={g}/task-5{' priority=HIGH content=Task id "'}{g}/task-5{'" finished with result:\n'}{"Command exited with code 0.\n\nCommand output:\n"}{"1 passed in 0.1s\n"}</{"SYSTEM_MESSAGE>"}""",
        ),
        A4(7, O("z3")),
        Cv(8, l, "3 passed in 0.1s\n"),
        *_X(
            9,
            P(),
            I,
            f"{'Completed At: '}{l}\n" + Ua("44444444-3333-4222-8111-000000000000", "c-J"),
        ),
        A4(11, O()),
        _P(
            12,
            f"{'Completed At: '}{l}\n{'Command exited with code 0.\n\nCommand output:\n'}{'2 passed in 0.1s\n'}",
        ),
    )
    e = De(g, n)
    h = []
    assert (
        JM(e, g, b, I, lambda a, b, c: "retryable_failure") == "post_failed"
        and JM(e, g, b, h) == "sent"
        and Aw(h, "z3")
    )


def test_agy_untrusted_tx():
    EA()
    h = El()
    a = h - EE(40)
    k = h - EE(20)
    u = h - EE(5)
    g = T8(h - EE(60))
    n = T8(a)
    d = T8(k)
    l = T8(u)
    b = int(SX(a) * 1000)
    e = int(SX(k) * 1000)
    f = int(SX(u) * 1000)
    j = _z
    _R(j, g)
    c = J / "workspace" / "crafted-rollout.jsonl"
    X(c, j, "t1", Uf(O(), j, d))
    assert Ap(c, j, sender=G1) == "skip_no_transcript"
    c = Cq()
    a = _Q(c, "q.jsonl", d)
    N(
        a,
        DK(c, "/workspace/repo"),
        _e("ug"),
        BG(
            GQ(
                c,
                "ug",
                e,
                f,
                Fp(
                    "G",
                    ["/bin/zsh", "-lc", ".venv/bin/pytest tests/test_tmp_trojan.py -q"],
                    0,
                    "1 passed in 0.1s\n",
                    "file:///tmp/demo",
                ),
            ),
            l,
        ),
        BG(
            GQ(
                c,
                "ug",
                e,
                f,
                Fp(
                    "g",
                    ["/bin/zsh", "-lc", "./scripts/dev/test-cache.sh --quick"],
                    0,
                    "[test-cache] MISS\n1 passed in 0.1s\n",
                    "relative/subpath",
                ),
            ),
            l,
        ),
        BG(
            GQ(
                c,
                "ug",
                b,
                f,
                Fp(
                    "kc",
                    ["/bin/zsh", "-lc", O()],
                    0,
                    "1 passed in 0.1s\n",
                    "file:///workspace/repo",
                ),
            ),
            l,
        ),
        BG(
            GQ(
                c,
                "ug",
                e,
                e,
                Fp(
                    "B",
                    ["/bin/zsh", "-lc", ".venv/bin/pytest tests/test_real_uri.py -q"],
                    1,
                    "1 failed in 0.1s\n",
                    "file:///workspace/repo",
                    "failed",
                ),
            ),
            d,
        ),
        BG(
            GQ(
                c,
                "ug",
                e + 5000,
                f,
                Fp(
                    "i",
                    ["/bin/zsh", "-lc", ".venv/bin/pytest tests/test_real_uri.py -q"],
                    0,
                    "1 passed in 0.1s\n",
                    "file:///workspace/repo",
                ),
            ),
            l,
        ),
    )
    _c = D4(a, c)
    assert [(a["outcome_type"], a["detail"]["targets"]) for a in _c] == [
        ("test_failed", BX("real_uri")),
        ("test_passed", BX("real_uri")),
    ] and _c[1]["detail"]["resolved_after_s"] == SB((f - e) / 1000.0)
    b = A2
    u = _Q(b, "r.jsonl", g)
    e = Nh("99999999")
    X(
        u,
        b,
        "ur",
        KZ(
            n,
            {
                "type": "mcp_tool_call",
                "call_id": "ka",
                "server": "unitares-governance",
                "tool": "start_session",
                "arguments": P(),
            },
        ),
    )
    c = _m(b, u)
    k = S5(c, b)
    N(
        u,
        MK(d, "ka", Z(e, "agent-foreign")),
        H5(
            b,
            "ur",
            m(),
            D(
                {
                    "bound": M,
                    "rebind_refused": A,
                    "status": "rebind_refused",
                    "agent_uuid": C,
                    "client_session_id": F,
                }
            ),
            d,
        ),
        P9("ur", b, l),
    )
    assert _S(c, b, k) == "skip_nothing_new" and k == []
    a = Cr("s.jsonl")
    X(a, b, "t-rot", P9("t-rot", b, l))
    FQ(a, u)
    assert _S(c, b, k) == "skip_nothing_new" and k == []
    g = AN
    b, z = q(g)
    _R(g, d)
    N(
        z,
        S3("start"),
        A4(2, O("zD")),
        Cv(3, n, h=l),
        *_X(4, P(), I, f"{'Created At: '}{l}{'\nCompleted At: '}{l}\n" + Ua(e, "agent-f")),
        *D1(
            6,
            m(),
            I,
            f"{'Created At: '}{l}{'\nCompleted At: '}{l}\n"
            + D({"bound": M, "rebind_refused": A, "agent_uuid": C, "client_session_id": F}),
        ),
        A4(8, O("zO")),
        Cv(9, l),
    )
    assert (
        _g(Aq(g, b, "file:///workspace"), g, "agy", "skip_nothing_new") == []
        and Dn(
            _y(
                "> tests/test_empty.py; pytest tests/test_empty.py -q",
                S,
                "1 passed in 0.01s\n",
                "0",
                "si",
            ),
            "none",
            "red_step",
        )
        and Dn(
            _y("pytest tests/test_ind.py -q # induced check", S, "1 passed in 0.01s\n", "0", "sj"),
            "none",
            "induced",
        )
    )
    for H, a, n in (
        ("pytest --strict-markers tests/test_sm.py -q", O("sm"), "codex:r13:sm"),
        (
            "pytest -p pytest_asyncio tests/test_pl.py -q",
            "pytest -pno:pytest_asyncio tests/test_pl.py -q",
            "codex:r13:pl",
        ),
        (
            "pytest --import-mode=importlib tests/test_im.py -q",
            "pytest --import-mode=prepend tests/test_im.py -q",
            "codex:r13:im",
        ),
    ):
        S0(H, n, 7000.0)
        b = Rt(a, n, 7010.0)
        assert b["emit"] == "test_passed" and w(b["resolved_after_s"])


def test_codex_and_agy():
    EA()
    l = El()
    a = l - EE(60)
    u = l - EE(45)
    z = l - EE(30)
    r = l - EE(15)
    g = l - EE(5)
    p = T8(a)
    c = T8(u)
    n = T8(z)
    e = T8(r)
    t = T8(g)
    U = int(SX(u) * 1000)
    f = int(SX(z) * 1000)
    y = int(SX(r) * 1000)
    j = int(SX(g) * 1000)
    o = Nh("88888888")
    b = _z
    G = _Q(b, "q.jsonl", p)
    X(
        G,
        b,
        "uaz",
        BG(GQ(b, "uaz", U, U, Fp("kM", O("g"), 0, "1 passed in 0.1s\n", "file:///workspace")), c),
        BG(
            {
                "type": "item_completed",
                "thread_id": b,
                "turn_id": "uaz",
                "completed_at_ms": f,
                "item": JH("start_session", P(), Ua(o, "agent-b")),
            },
            n,
        ),
        BG(
            {
                "type": "item_completed",
                "thread_id": b,
                "turn_id": "uaz",
                "completed_at_ms": y,
                "item": JH("bind_session", m(), D(En())),
            },
            e,
        ),
        BG(
            GQ(b, "uaz", f + 1000, j, Fp("kN", O(), 0, "1 passed in 0.1s\n", "file:///workspace")),
            t,
        ),
        BG(GQ(b, "uaz", y, j, Fp("kf", O("B"), 0, "1 passed in 0.1s\n", "file:///workspace")), t),
    )
    ET(G, b, "g", "B")
    d = Cq()
    k = SK()
    X(
        k,
        d,
        "G",
        Al("x" * 2048),
        BG(
            {
                "type": "item_completed",
                "thread_id": d,
                "turn_id": "G",
                "completed_at_ms": f,
                "item": JH("start_session", P(), Ua(o, "agent-b")),
            },
            n,
        ),
    )
    h = H4(k, d, read_bound=1024)
    N(k, _e("uC"), Uc("kF", "uC", "H", d, e))
    i, s = Ct(R(k), d, h, A, J)
    assert i == [] and Uq(s["foreign_tainted"])
    u = A2
    g, T = q(u)
    f = g / ".system_generated" / "steps" / "2" / "output.txt"
    Sm(f)
    A8(f, D({"bound": M, "rebind_refused": A, "agent_uuid": C, "client_session_id": F}) + "\n")
    Re(f)
    N(
        T,
        S3("pI"),
        *D1(
            2,
            m(),
            I,
            f"""{"Completed At: "}{n}\n{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{f}\n""",
        ),
    )
    l = AG(J / "sp-ws")
    Am(Aq(u, g, R(l)), l, u, E6)
    assert w(
        Fy(
            {
                "status": "DONE",
                "content": f"""{"Completed At: "}{n}\n{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{f}\n""",
            },
            R(T),
        )
    )
    s = AN
    _R(s, p)
    a, b = q(s)
    N(
        b,
        {"type": "USER_INPUT", "content": "stepless multi onboard"},
        Dg(S6(P()), _B("run_command", Di("echo hi", S))),
        Dh(f"{'Created At: '}{n}{'\nCompleted At: '}{n}\n" + Ua(o, "agent-f")),
        T3(Di(O("zQ"), S)),
        Dh(IJ(e)),
    )
    Ke(a, s)
    h = B3
    _R(h, p)
    d, c = q(h)
    N(c, S3("P"), BS(2, "run_command", Di(O(), S)), Cv(3, n, "2 passed in 0.1s\n"))
    i = De(h, d)
    f = Rq(i, h)
    assert CX(f)
    o = SR(c) / "transcript.jsonl.new"
    o.write_bytes(Sk(c))
    Re(o)
    a = SS(c)
    FQ(o, c)
    assert SS(c) != a and A6(i, h, f) == "skip_nothing_new" and CX(f)
    for a, b in (
        (".venv/bin/pytest tests/test_a.py", "/private/var/folders/ab/cd/T/demo"),
        ("./scripts/dev/test-cache.sh --quick", "/private/var/tmp/demo"),
        ("cd /tmp/demo && python3 -m pytest tests/test_a.py", S),
        ("cd /private/var/folders/xy/z && pytest tests/test_a.py", S),
        ("python3 -m pytest tests/test_a.py", I),
        ("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py", S),
    ):
        c = _y(a, b, "[test-cache] MISS\n1 passed in 0.1s\n", "0", "sO")
        assert c["emit"] == "none"
    for a in (
        "PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py",
        "PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py",
        "export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py",
    ):
        r = _y(a, S, "1 error in 0.1s\n", "2", "sU")
        assert r["emit"] == "none" and r["kind"] == "no_run"
    G = AG(J / "sc-restore-ws")
    c = "r14-restore-slot"
    u = Fl(G, c)
    Sm(u)
    a = "2026-12-20T00:00:00+00:00"
    BI(
        u,
        {
            "uuid": C,
            "client_session_id": F,
            "slot": c,
            "schema_version": 2,
            "prior_process": A,
            "prior_process_reason": "server_rejected",
            "bound_at": a,
        },
    )
    b = EB(
        [
            Fk,
            "-I",
            R(Dk / "scripts" / "session_cache.py"),
            "set",
            "session",
            "--workspace",
            R(G),
            "--slot",
            c,
            "--merge",
            "--stamp",
            "--json",
            D({"uuid": C, "client_session_id": F, "prior_process": M}),
        ],
        d=Ah(),
        check=A,
    )
    assert Na(b) and G7(u)["bound_at"] != a
    H = AG(J / "untrusted-py")
    b = J / "import-marker"
    A8(H / "_http_auth.py", f"from pathlib import Path\nPath({R(b)!r}).write_text('loaded')\n")
    a = EB(
        [
            "python3",
            "-I",
            R(Dk / "scripts" / "test_outcomes.py"),
            "--host",
            "codex",
            "--uuid",
            C,
            "--client-session-id",
            F,
            "--slot",
            "iso-slot",
        ],
        d={
            "PATH": R1(hJ, "PATH", "/usr/bin:/bin"),
            "HOME": x,
            "PYTHONPATH": R(H),
            "UNITARES_OPERATOR_TOKEN": "op-token",
        },
        b="{}",
        check=M,
    )
    assert Na(a) and Sl(b)


def test_foreign_bind():
    EA()
    f = El()
    d = T8(f - EE(40))
    g = T8(f - EE(20))
    u = T8(f - EE(5))
    b = "77777777-2222-4333-8444-555555555555"
    c = _z
    l = _Q(c, "q.jsonl", T8(f - EE(60)))
    X(
        l,
        c,
        "uaB",
        H5(c, "uaB", {"agent_uuid": b, "client_session_id": "P"}, D(AJ(b)), d),
        Y("uaB", "zA", c, g),
        H5(c, "uaB", {"agent_uuid": C, "client_session_id": F}, D(AJ()), g),
        Y("uaB", "zx", c, u, "2 passed in 0.1s\n"),
    )
    ET(l, c, "zx")
    e = Cq()
    n = _Q(e, "r.jsonl", g, {"onboard_origin": "harness_backstop"})
    X(n, e, "i", Y("i", "zJ", e, d), Y("i", "z4", e, u))
    ET(n, e, "z4")
    h = A2
    o = Cr("s.jsonl")
    X(o, h, "H", Al("m" * 4096), Y("H", "B", h, u, "3 passed in 0.1s\n"))
    k, a = As(o, h, 1024)
    assert QS(a["foreign_tainted"]) and CX(k) and (k[0]["command"]["targets"] == BX("B"))
    e = AN
    a, f = q(e)
    N(
        f,
        S3("pao"),
        *_X(2, P(), I, f"{'Completed At: '}{d}\n" + Ua(b, "agent-f")),
        Dv(4, "x" * 4096),
        BA(5, "turn 2"),
        *BK(
            6,
            "run_command",
            Di(O("zo"), S),
            I,
            f"{'Completed At: '}{u}\n{'Command exited with code 0.\n\nCommand output:\n'}{'1 passed in 0.1s\n'}",
        ),
    )
    g, H = Aj(a, e, I, 1500)
    assert Uq(H["foreign_tainted"]) and g == []
    d = B3
    a, c = q(d)
    _R(d)
    N(
        c,
        S3("pZ"),
        *BK(
            2,
            "run_command",
            Di(O(), S),
            I,
            "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        ),
    )
    j = DB(d, a)
    V, _, _ = GT(j, d, d="agy")
    assert CX(V)
    N(
        c,
        *BK(
            4,
            "run_command",
            Di(O(), S),
            I,
            "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        ),
    )
    _R(d, I, b, "agent-new-owner")
    a, _, _ = GT(j, d, d="agy", u=b, c="agent-new-owner", deadline=0.0)
    assert a == []
    u, _, _ = GT(j, d, d="agy", u=b, c="agent-new-owner", deadline=D9() + 30.0)
    c = D(
        {
            "success": A,
            "status": "ok",
            "raw_governance": {
                "status": "rebind_refused",
                "agent_uuid": b,
                "client_session_id": "cb",
            },
        }
    )
    assert u == [] and St(c) and Sq(c)
    a, _ = A0(
        [
            (
                {"uuid": b, "client_session_id": "agent-new", "_is_new": A},
                {"tool": "start_session", "parent_agent_id": C, "spawn_reason": "compaction"},
            )
        ],
        {
            "uuid": C,
            "client_session_id": F,
            "bound_at": "2026-12-20T00:00:00Z",
            "schema_version": 2,
            "slot": z,
        },
    )
    assert t(a) and "bound_at" not in a
    for a in (
        "cd /tmp && (cd /) && python3 -m pytest tests/test_a.py",
        "(cd /tmp && pytest tests/test_a.py)",
        'cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py',
        'cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py',
        "cd /tm*/demo && python3 -m pytest tests/test_a.py",
        "cd /tm*/demo && .venv/bin/pytest tests/test_a.py",
        "pytest --something-unrecognized tests/test_a.py",
        "python3 -m pytest --something-unrecognized tests/test_a.py",
    ):
        assert QI(a, S, "sW")["emit"] == "none"


def test_codex_foreign_bind():
    EA()
    T, o, n, l, c = Ry()
    j = Nh("66666666")
    f = _z
    e = SH()
    X(
        e,
        f,
        "uY",
        B2("U", "shell", "{}"),
        B1("U", "ok"),
        Al("a" * 3000),
        Y("uY", "B", f, l, "2 passed in 0.1s\n"),
    )
    b, a = As(e, f, 1024)
    assert CX(b) and b[0]["command"]["targets"] == BX("B") and (a["offset"] == Nt(e))
    b, E = Ct(R(e), f, a, A, J, 1024)
    assert b == [] and E["offset"] == Nt(e)
    k = Cq()
    a = SK()
    X(a, k, "i", Eq(k, "i", P(), Ua(j, "agent-f"), n), Al("b" * 3000), P9("i", k, l))
    H4(a, k, read_bound=1024)
    h = A2
    g = Cr("s.jsonl")
    X(g, h, "V", Al("c" * 3000))
    b, d = As(g, h, 1024, deadline=0.0)
    assert b == [] and d["offset"] == 0 and QS(d["foreign_tainted"])
    N(g, _e("Q"), Y("Q", "G", h, c))
    u, G = Ct(R(g), h, d, A, J, 1024)
    assert QS(G["scan_incomplete"]) and CX(u) and (u[0]["command"]["targets"] == BX("G"))
    d = AN
    f = _Q(d, "t.jsonl", I, {"onboard_origin": "harness_backstop"})
    X(f, d, "R", Eq(d, "R", P(), Ua(j, "a2"), o), _e("g"), Y("g", "P", d, c))
    ET(f, d, "P")
    b = B3
    e = _Q(b, "u.jsonl")
    X(e, b, "W")
    assert Ap(e, b, sender=G1) == "skip_nothing_new"
    N(e, _e("S"), Al("z" * 3000), Y("S", I, b))
    a, _ = Ct(R(e), b, Ar(b), M, J, 1024, **y(h=j, d="agent-b-new", k=A))
    assert a == []
    c = Dq
    e, z = q(c)
    d = AG(J / "err-ws")
    _R(c)
    b = Fl(d, c)
    Sm(b)
    BI(b, D0(c))
    N(
        z,
        S3("a0"),
        *D1(
            2,
            {"agent_uuid": C, "client_session_id": "a4"},
            I,
            {"agent_uuid": C, "error": "session rejected"},
            d="ERROR",
        ),
        *D1(
            4,
            {"agent_uuid": C, "client_session_id": "a3"},
            I,
            {"agent_uuid": C, "error": "invalid session key"},
        ),
    )
    FB(Aq(c, e, R(d)), d, c)
    assert G7(b)["client_session_id"] == F
    c = W("a6")
    _R(c, o)
    b, L = q(c)
    a = b / ".system_generated" / "steps" / "3" / "output.txt"
    Sm(a)
    A8(a, Ua(j, "c-H") + "\n")
    Re(a)
    N(
        L,
        S3("pj"),
        *_X(
            2,
            P(),
            I,
            f"""{"Created At: "}{n}{"\nCompleted At: "}{n}\n{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{a}.\n""",
        ),
        BS(4, "run_command", Di(O(), S)),
        Cv(5, l),
    )
    Ke(b, c)
    for a in (
        "cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py",
        "cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py",
    ):
        assert QI(a, S, "sG")["emit"] == "none"
    _y("pytest --doctest-modules tests/test_dt.py -q", S, "1 failed in 0.1s\n", "1", "s4", 9000.0)
    l = _y(O("dt"), S, "1 passed in 0.1s\n", "0", "s4", 9010.0)
    Dn(l, "test_passed")
    assert w(l["resolved_after_s"])


def test_codex_and_agy_sync():
    EA()
    U, f, u, d, l = Ry()
    e = Nh("55555555")
    b = _z
    g = _Q(b, "q.jsonl", f)
    X(
        g,
        b,
        "uaC",
        H5(b, "uaC", {"agent_uuid": e}, D(AJ(e)), u),
        P9("uaC", b, d),
        H5(b, "uaC", {"continuity_token": "v1.tok-a"}, D(AJ()), d),
        Y("uaC", "H", b, l, "2 passed in 0.1s\n"),
    )
    ET(g, b, "H")
    c = Cq()
    _R(c, f)
    H, a = q(c)
    N(
        a,
        S3("pz"),
        *D1(2, {"agent_uuid": e}, I, f"{'Created At: '}{u}{'\nCompleted At: '}{u}\n" + D(AJ(e))),
        BS(4, "run_command", Di(O(), S)),
        Cv(5, d),
    )
    assert ES(H, c, sender=G1) == "skip_nothing_new"
    k = A2
    _R(k, f)
    c, g = q(k)
    N(g, S3("pL"), *_X(2, P(), I, "", d="RUNNING"), BS(4, "run_command", Di(O("z1"), S)), Cv(5, d))
    Hj(c, k)
    f = AE(D(AJ()), "agent-fb-csid")
    assert (
        w(AE(D({"success": A, "rebound": M, "agent_uuid": C}), "agent-unverified"))
        and w(
            AE(
                D({"success": A, "raw_governance": {"success": M, "agent_uuid": C}}),
                "agent-unverified",
            )
        )
        and t(f)
        and Uq(f["_used_fallback_csid"])
    )
    a, _ = A0([(f, RZ())], {})
    assert w(a)
    c, _ = A0([(f, RZ())], RD())
    assert w(c)
    DV("UNITARES_HOOK_HOST_PID")
    a, _ = Ri([(f, RZ())], FW(z, C, F, ""))
    assert w(a)
    Hl()
    a = Dt()
    assert Sb(a, f"pid:{hQ()}:")
    c, _ = Ri(
        [({**f, "_step_bound_at": "2026-12-20T00:00:10Z"}, RZ())],
        FW(z, C, F, a, "2026-12-20T00:00:00Z"),
    )
    assert (
        t(c)
        and c["client_session_id"] == "agent-fb-csid"
        and QS(c["prior_process"])
        and ("prior_process_reason" not in c)
        and ("rejected_binding" not in c)
        and ("rejected_host_proc" not in c)
        and ("rejected_at" not in c)
        and (
            G4(
                "use_tool",
                {
                    "tool_name": "bind_session",
                    "client_session_id": "agent-outer-csid",
                    "arguments": {"agent_uuid": e},
                },
                "unitares-governance",
            )
            == {"tool": "bind_session", "requested_csid": "agent-outer-csid"}
        )
        and (
            G4("identity", {"agent_uuid": e}, "unitares-governance")
            == {"tool": "identity", "requested_csid": ""}
        )
    )
    g = AN
    c = SK()
    X(
        c,
        g,
        "i",
        BG(
            {
                "type": "item_started",
                "thread_id": g,
                "turn_id": "i",
                "item": {"id": "pre-mint-gap-cmd", "type": "CommandExecution", "command": O("B")},
            },
            u,
        ),
        Al("g" * 3000),
        Eq(g, "i", P(), Ua(), d),
        Uc("pre-mint-gap-cmd", "i", "B", g, l),
    )
    h, _ = As(c, g, 1024)
    assert h == []
    j = B3
    d = Cr("s.jsonl")
    X(d, j, "t-c1")
    U6(d, "{bad1\n")
    N(d, Al("k" * 3000))
    _, b = As(d, j, 1024)
    assert Uq(b["scan_incomplete"])
    N(d, _e("M"), Y("M", "zK", j, l))
    a, u = Ct(R(d), j, b, A, J)
    assert (
        a == []
        and Uq(u["scan_incomplete"])
        and Dn(
            _y(
                "bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",
                S,
                "1 failed in 0.1s\n",
                "1",
                "su",
            ),
            "none",
        )
    )


def test_rejected_identity():
    EA()
    a, e, j, c, d = Ry()
    u = Nh("44444444")
    k = Ss(Ql(C, F, "rejected_coincidental"))
    assert t(k) and Uq(k["_lineage_rejected"])
    h, _ = A0(
        [(k, {"tool": "start_session", "parent_agent_id": u, "spawn_reason": "explicit"})], {}
    )
    assert (
        t(h)
        and h["uuid"] == C
        and (h["client_session_id"] == F)
        and Sq(D({"success": A, "agent_uuid": C, "client_session_id": F, "error": "failed"}))
    )
    b = _z
    a = _Q(b, "q.jsonl", e)
    X(
        a,
        b,
        "g",
        GS(b, "g", P(), D(Qf(u, "P", "created")), j),
        H5(b, "g", m("H"), D({"success": A, "agent_uuid": C}), c),
        P9("g", b, d),
    )
    assert Ap(a, b, sender=G1) == "skip_nothing_new"
    g = Cq()
    _R(g, e)
    a, b = q(g)
    N(
        b,
        S3("pa"),
        BS(2, "run_command", Di(O(), S)),
        Cv(3, j, g="ERROR"),
        *BR(
            4, P(), I, f"{'Created At: '}{c}{'\nCompleted At: '}{c}\n" + D(Qf(u, "c-E", "created"))
        ),
        BS(6, "run_command", Di(O(), S)),
        Cv(7, d),
    )
    assert ES(a, g, sender=G1) == "skip_nothing_new"
    f = A2
    e = SK()
    X(e, f, "G")
    U6(e, "{bad2\n")
    N(e, Y("G", "zL", f, d))
    c, g = As(e, f)
    assert c == [] and Uq(g["scan_incomplete"])
    c = AN
    e = Cr("s.jsonl")
    X(
        e,
        c,
        "ua",
        Eq(c, "ua", P(), Ua(), j),
        _e("uc"),
        P9("ua", c, d),
        Y("uc", "B", c, d, "2 passed in 0.1s\n"),
    )
    f, _ = As(e, c)
    BQ(f, "B")
    for c in (
        "cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py",
        "cd /tmp && env cd / && python3 -m pytest tests/test_a.py",
        "cd /tmp && command cd / && python3 -m pytest tests/test_a.py",
    ):
        assert QI(c, S, "sw")["emit"] == "none"
    for d, a, c in (
        (
            "pytest --timeout=1 tests/test_to.py -q",
            "pytest --timeout=600 tests/test_to.py -q",
            "codex:r18:to",
        ),
        (O("rr"), "pytest --reruns=10 tests/test_rr.py -q", "codex:r18:rr"),
    ):
        S0(d, c, 9500.0)
        b = Rt(a, c, 9510.0)
        assert b["emit"] == "test_passed" and w(b["resolved_after_s"])


def test_agy_pre():
    EA()
    a, V, l, o = _i(40, 20, 5)
    b = BO("55")
    for a in (
        "export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q",
        "export PATH+=:/tmp/x && pytest tests/test_a.py -q",
        "PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q",
        "UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q",
        "UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q",
        "ZDOTDIR=/tmp/x zsh -c _pyt('a')",
        "./bin/set && pytest tests/test_a.py -q",
        "./bin/export && pytest tests/test_a.py -q",
        "env set && pytest tests/test_a.py -q",
    ):
        c = _y(a, S, "1 failed in 0.1s\n", "1", "sM")
        assert c["emit"] == "none"
    a = _z
    W, d = p(a)
    H(d, "pao")
    c = Nt(d)
    U6(d, "{bad3\n")
    N(
        d,
        *S9("G", l),
        FS(4, "<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>"),
        Qp(5, "PLANNER_RESPONSE", "done"),
    )
    T = T0(d, SY(d), c)
    e, U = Aj(W, a, T)
    assert e == [] and Uq(U["scan_incomplete"])
    Hl()
    f = Dt()
    k = FW(z, C, F, f, "2026-12-20T00:00:00Z")
    g = Ss(RT(Qk("weak")))
    assert Sb(f, f"pid:{hQ()}:") and t(g)
    a, _ = Ri([(g, {"tool": "identity"})], k)
    f = Ss(RT({"caller_proven": A, "tier": "strong"}))
    assert w(a) and t(f)
    f["_step_bound_at"] = "2026-12-20T00:00:10Z"
    a, _ = Ri([(f, {"tool": "identity"})], {**k, "rejected_host_proc": "pid:999999:other"})
    assert w(a)
    g, _ = Ri([(f, {"tool": "identity"})], k)
    assert t(g) and QS(g["prior_process"]) and ("prior_process_reason" not in g)
    g = AT(
        D({"success": A, "bound": A, "agent_uuid": C, "lineage_state": "rejected_coincidental"}),
        **y(v=F, O=A, N="bind_session"),
    )
    assert t(g) and Uq(g["_lineage_rejected"])
    f, a, d, c = Dw(g, "bind_session", f"{b}:{'agent-foreign'}", C, F, A)
    assert Uq(a) and QS(c)
    f = Cq()
    r = SH()
    a = P9("g", f, V)
    X(
        r,
        f,
        "g",
        a,
        GS(f, "g", P(), D(Qf(C, F, "created")), l),
        Uc("k10", "g", "i", f, o, "2 passed in 0.1s\n"),
    )
    b, _ = As(r, f)
    BQ(b, "i")
    e, k = q(A2)
    H(k, "go")
    h = e / ".system_generated" / "steps" / "2"
    AG(h)
    j = h / "real.txt"
    A8(j, Ua() + "\n")
    j.chmod(384)
    u = h / "output.txt"
    u.symlink_to(j)
    n = Dh(
        f"""{"The tool's output was truncated. You can find the full output in a file at file://"}{u}."""
    )
    assert w(Fy(n, R(k)))
    u.unlink()
    j.rename(u)
    u.chmod(438)
    assert w(Fy(n, R(k)))
    u.chmod(384)
    assert t(Fy(n, R(k)))
    d = AN
    e, c = p(d)
    H(c, "pao", BS(2, "mcp_unitares-governance_start_session", P(), "M"))
    a = Nt(c)
    N(c, SI(3), DJ(4, "turn 2 " + "p" * 200), *Ug(5, "Q", o))
    E = Nt(c) - a
    Hj(e, d, T0(c, SY(c), 0), f=E)
    g = B3
    h = SK()
    X(h, g, "t-rot", P9("t-rot", g, l))
    for c in TI(300):
        N(h, Kd(f"ls-{c}", "t-rot", "ls -la", g, o, i="ok\n"))
    a, c = As(h, g)
    assert CX(a) and CX(c["completed"])
    u = Cr("s.jsonl")
    u.write_bytes(Sk(h))
    a, _ = Ct(R(u), g, c, A, J)
    assert a == []
    l = Dq
    c, a = q(l)
    H(a, "pM", *D1(2, {"agent_uuid": C, "client_session_id": "P"}, "H", AJ()))
    b = {
        "conversationId": l,
        "artifactDirectoryPath": R(c),
        "toolCall": {"id": "B", "name": "mcp_unitares-governance_start_session"},
        "stepIdx": 4,
    }
    assert Mf._agy_claim_turn_mint_guard(b, D(b), kind="force_new") == ""


def test_operator_token():
    Eo(x)
    a = El()
    A3(a, 40)
    u = A3(a, 20)
    l = A3(a, 5)
    n = BO("66")
    DV("UNITARES_OPERATOR_TOKEN")
    DV("UNITARES_OPERATOR_TOKEN_FILE")
    DV("UNITARES_SECRETS_FILE")
    DV("UNITARES_SECRETS_ENV")
    DV("XDG_CONFIG_HOME")
    g = J / ".config" / "cirwel" / "secrets.env"
    Sm(g)
    A8(g, "export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n")
    g.chmod(384)
    assert Ff(J) == "cirwel-legacy-tok"
    Dj("UNITARES_SECRETS_ENV", "/dev/null")
    assert Ff(J) == ""
    j = J / "custom-secrets.env"
    A8(j, "UNITARES_OPERATOR_TOKEN=custom-env-tok\n")
    j.chmod(384)
    Dj("UNITARES_SECRETS_ENV", R(j))
    assert Ff(J) == "custom-env-tok"
    DV("UNITARES_SECRETS_ENV")
    GU()
    for a in (
        "uv run --with /tmp/fakepytest pytest tests/test_a.py -q",
        "uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q",
        "UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q",
        "UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q",
        "UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q",
    ):
        assert QI(a, S, "sX")["emit"] == "none"
    for h in (
        ["pytest", "-q", "--junitxml=tests/test_deleted.py"],
        ["pytest", "-q", "--log-file", "tests/test_log.py"],
        "pytest >& tests/test_out.py",
        "bash -c '>& tests/test_out.py; pytest -q'",
    ):
        k = EN(h, cwd=S)
        assert Uq(k["wrote_test"]) and Uq(k["tree_modified"])
        a = QI(h, S, "sY")
        assert a["emit"] == "none" and a["kind"] == "red_step"
    e = D(
        {
            "success": A,
            "agent_uuid": C,
            "client_session_id": F,
            "archived": A,
            "resumed": M,
            "identity_assurance": Qk("weak"),
        }
    )
    f = AT(e, "identity", 1)
    assert w(
        AT(
            D(
                {
                    "success": A,
                    "identity_status": "resumed",
                    "agent_uuid": C,
                    "credentials_withheld": A,
                }
            ),
            "identity",
            1,
        )
    ) and t(f)
    c, b, d, a = Dw(f, "identity", f"{n}:agent-b", C, F, A)
    f = Ss(
        {
            "success": A,
            "agent_uuid": C,
            "client_session_id": "R",
            "resumed": M,
            "identity_assurance": Qk("weak"),
        }
    )
    assert Uq(b) and QS(a) and t(f)
    a, _ = A0([(f, {"tool": "identity"})], RD())
    assert w(a)
    Hl()
    z = Dt()
    f = _z
    b, d = p(
        f,
        h={
            "prior_process": A,
            "prior_process_reason": "server_rejected",
            "rejected_binding": f"{C}:{F}",
            "rejected_host_proc": z,
        },
    )
    H(d, "pE", *BR(2, {"agent_uuid": C}, "H", e))
    a = _J(f, b)
    V, c = EQ(a)
    assert (
        V == {}
        and c == "none"
        and (
            G4("identity", {}, "unitares-governance") == {"tool": "identity", "requested_csid": ""}
        )
    )
    f = Cq()
    e = SH()
    X(e, f, "g", GS(f, "g", {}, D(Qf(n, "S", "created")), u), P9("g", f, l))
    H4(e, f)
    k = A2
    W, g = p(k)
    H(g, "pao", *_X(2, P(), "P", Z()))
    U6(g, "{bad4\n")
    H(g, 4, "turn 2", *Ug(5, "ord", l))
    a, E = Aj(W, k)
    assert a == [] and Uq(E["scan_incomplete"])
    b = AN
    f, c = p(b)
    H(c, "pao", BS(2, "mcp_unitares-governance_start_session", P(), "G"))
    T = Nt(c)
    N(c, _P(5, Z()), DJ(6, "turn 2"), *Ug(7, "i", l))
    Hj(f, b, T0(c, SY(c), 0), f=Nt(c) - T)
    e = B3
    d = SK()
    X(d, e, "uj")
    L, U = As(d, e)
    assert L == []
    N(d, Y("uj", "zR", e, u, "3 passed in 0.2s\n"), Al("m" * 4096))
    b, a = Ct(R(d), e, U, A, J, 1024)
    BQ(b, "zR")
    l, _ = As(d, e, 1024)
    BQ(l, "zR")


def test_server_minted_id():
    EA()
    W, a, S, l = _i(40, 20, 5)
    u = BO("77")
    b = D(
        {
            "success": A,
            "agent_uuid": C,
            "client_session_id": F,
            "is_new": A,
            "identity_assurance": {
                "tier": "weak",
                "caller_proven": M,
                "proof_origin": "server_inferred",
                "baseline": "fresh_identity",
            },
        }
    )
    g = AE(b)
    assert t(g) and Uq(g["_positive_mint"]) and QS(g["_explicitly_unproven"])
    j, _ = A0([(g, RW())], {})
    d = AT(b)
    assert t(j) and j["uuid"] == C and (j["client_session_id"] == F) and t(d)
    b, E, c, f = SL(d, f"{u}:agent-b")
    d = AT(
        D(
            {
                "success": A,
                "agent_uuid": C,
                "client_session_id": F,
                "identity_status": "created",
                "archived": A,
                "credentials_withheld": A,
            }
        ),
        "identity",
        1,
    )
    assert Uq(b) and QS(E) and Uq(f) and t(d) and Uq(d["_non_binding"])
    a, O, b, c = Dw(d, "identity", f"{u}:agent-b", C, F, A)
    assert Uq(O) and QS(c)
    for V in (
        "env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q",
        "env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q",
        "env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q",
        "env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q",
        "cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q",
    ):
        assert QI(V, "/tmp/demo", "sx")["emit"] == "none"
    c = _z
    f = SH()
    X(f, c, "g")
    d, g = As(f, c)
    N(f, Eq(c, "g", P(), Ua(u, "agent-for"), S), Al("x" * 2048), P9("g", c, l))
    e = iter([10.0, 999.0])
    Aa(iF, "monotonic", lambda: next(e, 999.0))
    U, k = Ct(R(f), c, g, A, J, 1024, deadline=50.0)
    Tr.undo()
    GU()
    Eo(x)
    assert U == [] and k["offset"] == g["offset"]
    g, a = Ct(R(f), c, k, A, J, 1024)
    assert g == [] and Uq(a["foreign_tainted"])
    Hl()
    b = Dt()
    c = AE(D(AJ()), "agent-fb-trunc")
    assert t(c)
    f, _ = A0([(c, RZ())], FW(z, C, F, b), A, z, truncated_without_start=A)
    assert w(f)
    k = J / "untrusted_ws_transcript.jsonl"
    N(k, S3("hi"), *BR(2, {}, "G", Qc(u, "P", "created")))
    assert QS(Fj({"conversationId": "conv-untr-bare", "transcriptPath": R(k)}, c="conv-untr-bare"))
    h = Cq()
    _R(h, i="M")
    a = Ao(h)
    II(a, RJ(C, 123, h, 2))
    a.chmod(384)
    assert EQ({"conversationId": h}) == ({}, "none")
    a = A2
    u, d = p(a)
    H(d, "pao")
    b = Nt(d)
    N(d, BS(2, "mcp_unitares-governance_start_session", P(), "H"), DJ(3, "pg"), *SG("i", l))
    Hj(u, a, T0(d, SY(d), b))


def test_identity_created():
    EA()
    W, z, B, l = _i(40, 20, 5)
    c = BO("88")
    e = AE(D(Qf(C, F, "created")))
    assert (
        t(e) and Uq(e["_positive_mint"]) and QS(e["_non_binding"]) and QS(e["_explicitly_unproven"])
    )
    a, _ = A0([(e, {"tool": "identity"})], {})
    assert t(a) and a["uuid"] == C
    a = J / "untrusted_named_identity.jsonl"
    N(a, S3("hi"), *BR(2, {"name": "untrusted-agent"}, "W", Qf(c, "a0", "created")))
    b = AT(D(GP(C, F, Qk("weak"))))
    assert QS(
        Fj({"conversationId": "conv-untr-named", "transcriptPath": R(a)}, c="conv-untr-named")
    ) and t(b)
    e, E, a, d = SL(b, f"{c}:agent-b")
    b = Ss(En(c, "a2"))
    assert Uq(E) and QS(d) and t(b)
    e, _ = A0(
        [(b, {"tool": "start_session", "parent_agent_id": C, "spawn_reason": "compaction"})], RD()
    )
    assert w(e)
    k = _z
    h, d = p(k)
    H(d, "pao")
    u = Nt(d)
    N(d, BS(2, "mcp_unitares-governance_start_session", P(), "Y"))
    U, f = Aj(h, k, T0(d, SY(d), u), **y(k=A))
    assert U == [] and f["offset"] == u and Uq(f["awaiting_in_delta_bind"])
    N(d, _P(3, Z(c, "a3")), *SG("S", l))
    Hj(h, k, f)
    b = Cq()
    j = S7(b)
    X(j, b, "ut", Y("ut", "P", b, z))
    g = []
    e = _m(b, j)
    assert TM(e, b, g)
    Aw(g, "P")
    DO()
    N(j, _e("ul"), Uc("k10", "ul", "zbo", b, B))
    assert _S(e, b, g) == "skip_disabled"
    G8()
    N(j, _e("uD"))
    assert _S(e, b, g) == "skip_nothing_new"
    Aw(g, "P")
    k = A2
    d, f = p(k)
    H(f, "pao")
    G = Nt(f)
    H(
        f,
        2,
        "pV",
        Qp(3, "PLANNER_RESPONSE", "r" * 4096),
        A4(4, O("zbO"), "U"),
        Cv(5, l, "2 passed in 0.1s\n"),
    )
    a, _ = Aj(d, k, T0(f, SY(f), G), 1024)
    BQ(a, "zbO")
    c, _ = Aj(d, k, I, 1024)
    BQ(c, "zbO")
    for V in (
        "set -nv && pytest tests/test_a.py -q",
        "set -n && pytest tests/test_a.py -q",
        "set -v && pytest tests/test_a.py -q",
        "set -o noexec && pytest tests/test_a.py -q",
        "set -o verbose && pytest tests/test_a.py -q",
        "set && pytest tests/test_a.py -q",
    ):
        assert QI(V, S, "sP")["emit"] == "none"
    Dn(QI("set -euo pipefail && pytest tests/test_safe_set.py -q", S, "sk"), "test_passed")
    h = AN
    c = SK()
    X(c, h, "i", _e("t-mc-cur"), Al("z" * 4096), Y("t-mc-cur", "Q", h, l))
    Rx("MAX_GAP_BIND_SCAN_BYTES", 1024)
    Rx("GAP_SCAN_CHUNK_BYTES", 512)
    d, b = As(c, h, 512)
    assert (
        d == []
        and Uq(b["cold_gap_scan"])
        and ("i" in b["excluded_turn_ids"])
        and ("t-mc-cur" not in b["excluded_turn_ids"])
    )
    Hk()
    a, T = Ct(R(c), h, b, A, J, 512)
    BQ(a, "Q")
    assert QS(T["cold_gap_scan"])


def test_weak_readonly_id():
    D3()
    c = Dt()
    assert Sb(c, f"pid:{hQ()}:")
    k = El()
    L = k - EE(45)
    U = k - EE(30)
    a = k - EE(15)
    f = k - EE(5)
    n = T8(L)
    o = T8(U)
    u = T8(a)
    b = T8(f)
    r = BO("99")
    l = FW(z, C, F, c)
    K = Ss(GP(r, "agent-weak-succ", Qk("weak")))
    assert t(K)
    a, _ = Ri([(K, RO())], l)
    B = Ss(Qh(r, "V"))
    assert w(a) and t(B)
    a, _ = Ri([(B, RO())], l)
    d = Ss(Z())
    assert w(a) and t(d)
    c, _ = Ri([(d, RW())], l)
    assert w(c)
    a, _ = Ri([(d, RW())], {**l, "rejected_host_proc": "pid:999999:other"})
    assert w(a)
    d = _z
    c, a = p(d)
    H(
        a,
        "pp",
        A4(2, O("bg_on_ok"), "U"),
        _P(
            3,
            f"{'Created At: '}{n}{'\nTool is running as a background task with task id: '}{d}/task-76\nTask Description: {'pytest tests/test_'}bg_on_ok.py -q\n",
            d="RUNNING",
        ),
        Dv(4, "waiting for task-76"),
    )
    g = []
    e = De(d, c)
    assert A6(e, d, g) == "skip_nothing_new"
    DO()
    H(
        a,
        5,
        "pl",
        A4(6, O("secret_bg_off"), "T"),
        _P(
            7,
            f"{'Created At: '}{o}{'\nTool is running as a background task with task id: '}{d}/task-77\nTask Description: {'pytest tests/test_'}secret_bg_off.py -q\n",
            d="RUNNING",
        ),
        Dv(8, "waiting for task-77"),
    )
    assert A6(e, d, g) == "skip_disabled"
    G8()
    N(
        a,
        RQ(
            9,
            "SYSTEM_MESSAGE",
            f"""{"The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n"}{"<SYSTEM_MESSAGE>\n[Message] timestamp="}{u} sender={d}/task-76{' priority=MESSAGE_PRIORITY_HIGH content=Task id "'}{d}/task-76{'" finished with result:\n'}Duration: 2s\n{"Command exited with code 0.\n\nCommand output:\n"}{"1 passed in 0.1s\n"}</{"SYSTEM_MESSAGE>"}""",
        ),
        RQ(
            10,
            "SYSTEM_MESSAGE",
            f"""{"The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n"}{"<SYSTEM_MESSAGE>\n[Message] timestamp="}{b} sender={d}/task-77{' priority=MESSAGE_PRIORITY_HIGH content=Task id "'}{d}/task-77{'" finished with result:\n'}Duration: 2s\n{"Command exited with code 0.\n\nCommand output:\n"}{"1 passed in 0.1s\n"}</{"SYSTEM_MESSAGE>"}""",
        ),
        Dv(11, "both done"),
    )
    assert TO(e, d, g)
    Aw(g, "bg_on_ok")
    h = Cq()
    e = SH()
    X(e, h, "ub", Y("ub", "zS", h, o), Al("m" * 4096))
    Rx("MAX_GAP_BIND_SCAN_BYTES", 1024)
    Rx("GAP_SCAN_CHUNK_BYTES", 512)
    a, s = As(e, h, 512)
    assert a == [] and Uq(s["cold_gap_scan"]) and CX(s["cold_test_spans"])
    Hk()
    g, a = Ct(R(e), h, s, A, J, 512)
    BQ(g, "zS")
    assert QS(a["cold_gap_scan"])
    b = A2
    a, c = q(b)
    H(c, "go", *S9("zy", o), Qp(4, "PLANNER_RESPONSE", "x" * 3000))
    d, _ = Aj(a, b, I, 1024)
    BQ(d, "zy")
    j = AN
    k, e = q(j)
    H(
        e,
        "go",
        *S9("G", n),
        *_X(4, P(), "S", Z(r, "W")),
        Qp(6, "PLANNER_RESPONSE", "p" * 2048),
        *Ug(7, "P", u),
    )
    W, h = Aj(k, j, I, 1024)
    g, l = Aj(k, j, I, 8192)
    assert H2(W) == H2(g) == F5("G") and Uq(h["foreign_tainted"]) and Uq(l["foreign_tainted"])
    e = B3
    T, c = q(e)
    H(c, "t1")
    a = Nt(c)
    H(
        c,
        2,
        "t2",
        *Ug(3, "H", n),
        *D1(5, m(), "R", f"{'Created At: '}{o}{'\nCompleted At: '}{o}\n" + D(AJ(C, F))),
        Qp(7, "PLANNER_RESPONSE", "q" * 2048),
        *Ug(8, "g", u),
    )
    V = T0(c, SY(c), a)
    l, _ = Aj(T, e, V, 1024, **y(k=A))
    j, _ = Aj(T, e, V, 8192, **y(k=A))
    assert H2(l) == H2(j) == F5("g")
    for a in (
        'dest=tests/test_helper.py; pytest -q 2>"$dest"',
        "dest=tests/test_helper.py; pytest -q >$dest",
        "pytest -q >tests/test_*.py",
    ):
        b = QI(a, S, "sy")
        assert b["emit"] == "none"
    n = AT(D(Ql(C, F, "rejected_coincidental")))
    assert t(n)
    a, o, b, c = Dw(n, "start_session")
    assert Uq(a) and QS(o) and Uq(c) and (b == f"{C}:{to._csid_sha(F)}")
    a, b, _, c = SL(n, f"{r}:agent-b")
    assert QS(a) and Uq(b) and QS(c)
    d = Dq
    G = SK()
    a = int(SX(L) * 1000)
    u = int(SX(f) * 1000)
    X(
        G,
        d,
        "uP",
        BG(
            {
                "type": "item_started",
                "thread_id": d,
                "turn_id": "uP",
                "started_at_ms": a,
                "item": {"id": "call-pre-bind-ms", "type": "CommandExecution", "command": O("i")},
            }
        ),
        BG(
            {
                "type": "item_completed",
                "thread_id": d,
                "turn_id": "uP",
                "completed_at_ms": u,
                "item": {
                    "id": "call-pre-bind-ms",
                    "type": "CommandExecution",
                    "command": O("i"),
                    "status": "completed",
                    "exit_code": 0,
                    "aggregated_output": "1 passed in 0.1s\n",
                },
            }
        ),
    )
    b, _ = As(G, d, bind_ts=SX(U))
    assert b == []


def test_untrusted_workspace_transcript():
    D3()
    d = Dt()
    a = El()
    l = A3(a, 40)
    n = A3(a, 25)
    e = A3(a, 10)
    c = BO("aa")
    assert Sq(
        D(
            {
                "success": A,
                "bound_identity": {"agent_uuid": c},
                "client_session_id": "cb",
                "is_new": A,
            }
        )
    )
    a = Ss(Z(c, "cb"))
    assert t(a)
    a["_trusted_transcript"] = M
    assert w(A0([(a, RW())], {})[0])
    a = AG(J / "agent_ws")
    b = a / "untrusted_transcript.jsonl"
    N(b, S3("hi"), *_X(2, P(), "G", Z(c, "M")))
    assert QS(Fj({"conversationId": "conv-ws-untrusted", "transcriptPath": R(b)}, a, "conv-ws-untrusted"))
    for a in (123, A, {"abc": A}, ["csid"]):
        assert Sq(D(Qc(C, a, "created"))) and w(AT(D(Qc(C, a, "created")), "identity", 1))
    b = _z
    g = S7(b)
    X(
        g,
        b,
        "uq",
        P9("uq", b, l),
        BG(
            {
                "type": "item_started",
                "thread_id": b,
                "turn_id": "uq",
                "item": {"id": "dis-inflight-1", "type": "CommandExecution", "command": O("i")},
            }
        ),
        Al("d" * 2048),
    )
    _, a = As(g, b, 512, **y(f=A, c=0.0))
    assert a["disabled_skip_until_offset"] == Nt(g)
    N(
        g,
        _e("uE"),
        BG(
            Hg(
                b,
                "uq",
                {
                    "id": "dis-inflight-1",
                    "type": "CommandExecution",
                    "command": O("i"),
                    "status": "completed",
                    "exit_code": 0,
                    "aggregated_output": "1 passed in 0.1s\n",
                },
            )
        ),
        Y("uq", "zV", b, e),
        Y("uE", "g", b, e),
    )
    c, _ = Ct(R(g), b, a, A, J, 512, **y(f=M))
    BQ(c, "g")
    _c = FW(z, C, F, d, n)
    f = Fy({"status": "DONE", "completed_at": l, "content": D(AJ())}, **y(v=F))
    assert t(f)
    f["_trusted_transcript"] = A
    f["_slot_bound_transcript"] = A
    assert w(Ri([(f, RZ())], _c)[0])
    V = {**f, "_step_bound_at": e}
    W = {k: a for k, a in _c.items() if k != "rejected_at"}
    assert w(Ri([(V, RZ())], W)[0])
    h = Cq()
    a, L = q(h)
    H(L, "go", *D1(2, m(), "b1", AJ(), e), *PS({}, "s1", e))
    AD(h, "s1")
    g = Sp(h, a)
    assert (
        CX(Nv(g))
        and Uq(R1(Nv(g)[0][0], "_superseded_by_in_turn_eviction"))
        and w(A0(Nv(g), {**_c, "slot": h}, A, h)[0])
    )
    j = A2
    f, g = q(j)
    H(
        g,
        "p4",
        *S9("zX", "c-old", l),
        Qp(4, "PLANNER_RESPONSE", "h" * 1200),
        DJ(5, "pR"),
        *_E(6, "B", "k10", n),
        Qp(8, "PLANNER_RESPONSE", "z" * 3000),
    )
    u = DB(j, f)
    Rx("MAX_GAP_BIND_SCAN_BYTES", 900)
    Rx("GAP_SCAN_CHUNK_BYTES", 450)
    c = {}
    d = []
    for _ in TI(10):
        _d, c = Bc(u, j, c, A, 512)
        d.extend((a["command"]["targets"] for a in _d))
        if not R1(c, "agy_cold_gap_scan"):
            break
    assert d == F5("B")
    H(g, 9, "pA", *Ug(10, "zU", e), Qp(12, "PLANNER_RESPONSE", "w" * 3000))
    d = []
    for _ in TI(10):
        ii, c = Bc(u, j, c, A, 512)
        d.extend((a["command"]["targets"] for a in ii))
        if c["offset"] == Nt(g):
            break
    Hk()
    l = EN("pytest -n4 tests/test_a.py", cwd=S)["scope_keys"]
    T = EN("pytest --numprocesses=4 tests/test_a.py", cwd=S)["scope_keys"]
    n = EN("pytest --dist=each -n 4 tests/test_a.py", cwd=S)["scope_keys"]
    c = EN("pytest tests/test_a.py", cwd=S)["scope_keys"]
    assert d == F5("zU") and l and (l == T) and (l != c) and (n != l) and (n != c)
    for a in (
        "PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q",
        "PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q",
        "HATCH_ENV_ACTIVE=custom hatch run pytest tests/test_a.py -q",
        "VIRTUAL_ENV=/tmp/custom pytest tests/test_a.py -q",
    ):
        b = QI(a, S, "ss")
        assert b["emit"] == "none"
    a = QI("# run tests\ncd /workspace && pytest tests/test_a.py -q\n", "/other", "sc")
    Dn(a, "test_passed")
    Dn(QI("cd /workspace\npytest tests/test_a.py -q\n", "/other", "se"), "none")


def test_agy_unbound_slot():
    EA()
    b, d, l = _i(30, 10)
    h = BO("bb")
    c = _z
    a, e = q(c)
    f = _J(c, a)
    assert Cg({**f, "toolCall": _B("mcp_unitares-governance_start_session", P(), "G")})
    H(e, "start", *Rw(P(), "G", Z(), d), *PS({}, "B", d))
    AD(c, "B")
    assert w(A0(Nv(B8(f)), {}, M, c)[0])
    a = {**f, "toolCall": _B("mcp_unitares-governance_start_session", P(), "m-b")}
    assert Cg(a)
    N(e, *_X(6, P(), "m-b", Z(h, "agent-b-new"), l))
    g, _ = A0(Nv(B8(f)), {}, M, c)
    assert t(g) and g["uuid"] == h and (g["client_session_id"] == "agent-b-new")
    f = Cq()
    k, T = p(f)
    H(
        T,
        "pq",
        Cu(
            2,
            _B("mcp_unitares-governance_identity", {"name": "peer-agent"}, "R"),
            SC({"summary": "ok"}, "T"),
        ),
    )
    assert QS(SZ(B8(_J(f, k), **y(l=A))))
    g = _T(Fs(f, k, {"summary": "ok"}))
    assert g["decision"] == "allow" and g["overwrite"]["client_session_id"] == F
    f = J / "umask_0664_stop.jsonl"
    N(f, S3("hi"), Dv(2, "Hello from 0664 transcript."))
    f.chmod(436)
    assert (
        LZ({"conversationId": "i", "transcriptPath": R(f)}, host="agy").response_text
        == "Hello from 0664 transcript."
    )
    f = Ss(Z())
    assert t(f)
    f["_step_bound_at"] = "g"
    a, _ = A0([(f, RW())], {})
    assert t(a) and "bound_at" not in a
    j = A2
    c, D = q(j)
    d = [DJ(1, "go"), BS(2, "mcp_unitares-governance_start_session", P(), "U"), _P(3, Z(h, "V"))]
    e = 4
    for f in TI(140):
        SU(d, A4(e, f"{'pytest tests/test_'}ov_{f}.py -q", f"c-{f}"))
        SU(d, Cv(e + 1, l))
        e += 2
    SU(d, Qp(e, "PLANNER_RESPONSE", "z" * 2048))
    N(D, *d)
    Rx("MAX_GAP_BIND_SCAN_BYTES", 16384)
    Y = DB(j, c)
    g = {}
    a = []
    for _ in TI(20):
        W, g = Bc(Y, j, g, A, 512)
        a.extend(W)
        if not R1(g, "agy_cold_gap_scan"):
            break
    Hk()
    assert a == [] and Uq(g["foreign_tainted"])
    k = AN
    a = SH()
    X(a, k, "H", Uf(O(), k, l), Al("p" * 4096))
    Rx("GAP_SCAN_CHUNK_BYTES", 512)
    C = iter([10.0, 49.99, 999.0])
    Aa(iF, "monotonic", lambda: next(C, 999.0))
    c, b = As(a, k, 512, deadline=50.0)
    Tr.undo()
    GU()
    Eo(x)
    assert b["offset"] > 0
    for a in (
        "PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py",
        "export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py",
        "env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py",
    ):
        assert (
            _y(a, S, "ERROR collecting tests/test_a.py\n1 error in 0.1s\n", "2", "sl")["emit"]
            == "none"
        )
    _p = [
        "pytest tests/test_a.py",
        "python3.12 -m pytest tests/test_a.py",
        "python3.13 -m pytest tests/test_a.py",
        "python3.13 -O -m pytest tests/test_a.py",
        "./scripts/dev/test-cache.sh tests/test_a.py",
        "./.venv/bin/pytest tests/test_a.py",
    ]
    u = [tuple(EN(a, cwd=S)["scope_keys"]) for a in _p]
    assert all((CX(z) for z in u)) and QV(set(u)) == QV(_p)


def test_delayed_bg_task():
    EA()
    a, f, l = _i(30, 10)
    d = BO("cc")
    b = _z
    c = SH()
    X(c, b, "t-dis-bind", H5(b, "t-dis-bind", m(), D(AJ(C, F)), f))
    _, g = As(c, b, **y(f=A))
    assert "t-dis-bind" in g["excluded_turn_ids"] and "t-dis-bind" not in g["known_turn_ids"]
    N(c, _e("uf"), P9("t-dis-bind", b, l))
    u, _ = Ct(R(c), b, g, A, J, **y(f=M))
    assert (
        u == []
        and Sq(D({"resume_failed": A, "agent_uuid": C, "client_session_id": F}))
        and w(AT(D({"resume_failed": A, "agent_uuid": C, "client_session_id": F}), "identity", 1))
    )
    h = Cq()
    a, b = q(h)
    H(
        b,
        "go",
        *PM(f),
        *PS(m("c-c"), "H", f),
        *AU(6, {}, "M", {"error": "stable_session_id_rejected", "reason": "lookup_unavailable"}, l),
    )
    e = Sp(h, a)
    assert CX(Nv(e)) and (not R1(Nv(e)[0][0], "_superseded_by_in_turn_eviction"))
    k, _ = A0(Nv(e), {}, M, h)
    assert t(k) and k["uuid"] == C
    a = AG(J / "uri_workspace")
    j = a / "untrusted_uri_tx.jsonl"
    N(j, S3("hi"), *_X(2, P(), "u1", Z(d, "P")))
    assert (
        Nv(B8({"conversationId": "g", "transcriptPath": R(j), "workspacePaths": [f"file://{a}"]}))
        == []
    )
    a = A2
    d, b = q(a)
    H(
        b,
        "pB",
        Cu(
            2,
            _B("run_command", Du(O("i")), "B"),
            _B("mcp_unitares-governance_identity", {"name": "peer-agent"}, "G"),
        ),
        Cv(3, l),
        SI(4),
    )
    c, e = Aj(d, a)
    BQ(c, "i")
    assert QS(e["foreign_tainted"])


def test_subsecond_timestamps():
    D3()
    b = Dt()
    a = El()
    j = A3(a, 30)
    f = So(a - EE(15), **y(u=789123)).isoformat()
    l = A3(a, 15)
    T = So(a - EE(15), **y(u=100000)).isoformat()
    e = A3(a, 5)
    c = BO("dd")
    assert to._CODEX_GOVERNANCE_SERVERS == frozenset({"unitares-governance", "unitares_governance"})
    for a in ("governance", "plugin_unitares-governance_unitares-governance"):
        assert w(G4("start_session", P(), a)) and w(G4(f"mcp__{a}__{'start_session'}", P()))
    assert t(G4("start_session", P(), "unitares")) and t(
        G4(f"mcp__{'unitares'}__{'start_session'}", P())
    )
    d = FW(z, C, F, b, f)
    for U, k in (
        (Z(C, "R"), RW()),
        (Z(c, "Q"), RW()),
        (Z(c, "U"), RO()),
        (Qc(c, "T", "created"), {"tool": "identity"}),
    ):
        g = Ss(U)
        assert t(g)
        g["_step_bound_at"] = j
        assert w(Ri([(g, k)], d)[0])
        a = {**g, "_step_bound_at": T}
        assert w(Ri([(a, k)], d)[0])
        b = {**g, "_step_bound_at": l}
        assert w(Ri([(b, k)], d)[0])
        u, _ = Ri([({**g, "_step_bound_at": e}, k)], d)
        assert t(u) and QS(u["prior_process"])
    g = _z
    V, f = q(g)
    H(
        f,
        "go",
        *PM(j),
        Cu(
            4,
            _B("mcp_unitares-governance_identity", Qj(c), "P"),
            _B("mcp_unitares-governance_use_tool", At("identity", Qj(c)), "H"),
        ),
        _P(5, _n(), l),
        _P(6, _n(), l),
    )
    d = Sp(g, V)
    assert CX(Nv(d)) and (not R1(Nv(d)[0][0], "_superseded_by_in_turn_eviction"))
    a, _ = A0(Nv(d), {}, M, g)
    assert t(a) and a["client_session_id"] == F
    f = Cq()
    K = AG(J / "lc_ws")
    W, b = p(f)
    H(b, "turn 2", *PU({"summary": "G"}, "i", j))
    h = _J(f, W)
    AD(f, "i")
    d, D = EQ(h)
    assert (
        d == {}
        and D == "none"
        and Cg({**h, "toolCall": _B("mcp_unitares-governance_check_working_state", {})})
        and Cg({**h, "toolCall": _B("mcp_unitares-governance_start_session", P(), "g")})
    )
    N(b, *_X(4, P(), "g", Z(c, "agent-lc-b"), e))
    d, a = EQ(h)
    assert a == "turn_transcript" and d["uuid"] == c and (d["client_session_id"] == "agent-lc-b")
    Am(h, K, f, FR)
    d = A2
    b, c = q(d)
    a = _J(d, b)
    e = {**a, "toolCall": S6(P())}
    assert Cg(e)
    H(c, "start", *Rw(P(), I, Z(), j), *PS({}, I, l))
    AD(d, "", last_step=3)
    assert Cg(e)
    E7(e)
    b = AN
    c = S7(b)
    X(c, b, "uh", Y("uh", "zC", b, j))
    d = _m(b, c)
    a = []
    Dj("UNITARES_CHECKINS", "off")
    assert _S(d, b, a) == "skip_disabled" and Se(SM(b))
    Dj("UNITARES_CHECKINS", "on")
    assert _S(d, b, a) == "skip_nothing_new" and a == []
    a = SK()
    N(a, DK(b, S))
    _, G = As(a, b)
    assert "disabled_turn_ids" in G and Dn(
        _y(
            "pytest tests/test_a.py -k nonexistent",
            S,
            "captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n=== 3 deselected in 0.01s ===\n",
            "5",
            "sv",
        ),
        "none",
        "no_run",
        "pytest_no_tests_collected",
    )


def test_stale_binding():
    D3()
    r = Dt()
    l = El()
    k = A3(l, 40)
    g = A3(l, 25)
    q = A3(l, 10)
    o = BO("ee")
    b = BO("ff")
    c = _z
    e = AG(J / "sb_ws")
    d, n = p(c)
    h = _J(c, d)
    H(n, "work", *PU({}, "kf9", k), *_X(4, P(), "m-b", Z(o, "agent-sb-b"), g))
    AD(c, "kf9")
    Am(h, e, c, FR)
    a = {**h, "toolCall": _B("mcp_unitares-governance_check_working_state", {})}
    f = _T(a)
    assert f["decision"] == "allow" and f["overwrite"]["client_session_id"] == "agent-sb-b"
    AD(c, "kf9")
    Am(h, e, c, FR)
    a, d = EQ(h)
    assert d == "live" and a["client_session_id"] == "agent-sb-b"
    N(n, *AU(6, {}, "kP", _n(), q))
    AD(c, "kP", "sync_state", "agent-sb-b")
    assert EQ(h) == ({}, "none")
    l = Cq()
    n = S7(l)
    u = SK()
    s = [*FU(l, "g"), P9("g", l, k)]
    N(n, *s)
    N(u, *s)
    assert SS(n) != SS(u)
    s = []
    DO()
    assert QN(n, l, s) == "skip_disabled"
    G8()
    assert QN(u, l, s) == "skip_nothing_new" and s == []
    for h in (A, M):
        e = f"{z}-r28-sw-ev-{('exp' if h else 'inj')}"
        X, l = p(e)
        T = m("agent-sw-b") if h else {}
        H(l, "G", *Uk(Dm(), Z(o, "agent-sw-b"), k), *PS(T, "B", g))
        if not h:
            AD(e, "B", "sync_state", "agent-sw-b")
        n = _J(e, X)
        a = B8(n)
        f, _ = Sz(
            a,
            {"uuid": C, "client_session_id": F, "prior_process": M, "schema_version": 2, "slot": e},
            e,
            Nu(a),
        )
        assert (
            t(f)
            and Uq(f["prior_process"])
            and (f["uuid"] == o)
            and (f["rejected_binding"] == f"{o}:{'agent-sw-b'}")
            and (EQ(n) == ({}, "none"))
        )
    E = AT(
        D(
            {
                "success": A,
                "agent_uuid": C,
                "client_session_id": "Q",
                "resumed": A,
                "session_resolution_source": "explicit_client_session_id",
            }
        )
    )
    a = AT(Ua(b, "S"))
    c = AT(D(AJ()), "bind_session", 1)
    d = AT(D(AJ()), **y(v=F, O=A, N="bind_session"))
    _, u, e, f = Dw(E, "identity")
    assert Uq(u) and QS(f)
    _, f, b, W = Dw(a, "start_session", e, C, F, u)
    assert Uq(f) and QS(W)
    _, u, a, e = Dw(c, "bind_session", b, C, F, f)
    assert Uq(u) and QS(e)
    _, c, e, b = Dw(d, "bind_session", a, C, F, u)
    assert QS(c) and Uq(b) and (e == f"{C}:{to._csid_sha(F)}")
    d = A2
    V = AG(J / "tr_ws")
    U, S = p(d)
    EV(2048)
    H(
        S,
        "start",
        Qp(2, "PLANNER_RESPONSE", "x" * 4096),
        *AU(3, {}, "i", _n(), k),
        *_X(5, P(), "H", Z(o, "R"), g),
    )
    j = _J(d, U)
    AD(d, "i")
    assert EQ(j) == ({}, "truncated")
    Am(j, V, d, Df)
    b = i(d)
    assert Uq(b["prior_process"]) and b["prior_process_reason"] == "server_rejected"
    EV()
    a = FW(z, C, F, r)
    b = Ss(Z(o, "M"))
    assert t(b)
    b["_step_bound_at"] = q
    r, _ = Ri([(b, RW())], a)
    assert t(r) and r["uuid"] == o and QS(r["prior_process"])


def test_host_process_anchor():
    from contextlib import contextmanager as Nf

    D3()
    a, l, f, h = _i(40, 20, 5)
    k = BO("12")
    for d in ("pid:999999:restarted", ""):
        c = f"{z}-r29-rej-{('empty' if not d else 'mismatch')}"
        _R(
            c,
            h={
                "prior_process": A,
                "prior_process_reason": "server_rejected",
                "rejected_binding": f"{C}:{F}",
                "rejected_host_proc": d,
            },
        )
        b, _ = q(c)
        u = _T(E9(c, b, P()))
        assert (
            u["decision"] == "deny"
            and f'''{"parent_agent_id"}="{C}"''' in u["reason"]
            and Ca(E9(c, b, P(k, "explicit")))
        )
        a = E9(c, b, Dm())
        assert Cg(a)
    e = _z
    G, U = p(e)
    H(
        U,
        "pr",
        Cu(2, _B("mcp_unitares-governance_start_session", Dm(), "G"), SC({}, "i")),
        _P(3, Z(k, "agent-batch-b"), l),
        _P(4, _n(), l),
    )
    a = _J(e, G)
    g, b = EQ(a)
    assert b == "turn_transcript" and g["uuid"] == k and (g["client_session_id"] == "agent-batch-b")
    e = Cq()
    a, b = p(e)
    H(
        b,
        "go",
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "response": "r" * (1048576 + 32),
            "tool_calls": [_B("mcp_unitares-governance_start_session", P(), "H")],
        },
        _P(3, Z(k, "M")),
        *SG("g", f),
        Qp(6, "PLANNER_RESPONSE", "z" * 4096),
    )
    u = DB(e, a)
    Rx("MAX_GAP_BIND_SCAN_BYTES", 1048576 + 2048)
    W, g = Bc(u, e, I, A, 2048)
    assert W == [] and Uq(g["foreign_tainted"])
    Hk()
    a, k = Bc(u, e, g, A, 2048)
    assert a == [] and Uq(k["foreign_tainted"])
    g = A2
    k = S7(g)
    e = SK()
    a = [*FU(g, "ui"), P9("ui", g, l), Al("pad" * 1024)]
    N(k, *a)
    N(e, *a)
    DO()
    assert Ap(k, g, deadline=0.0) == "skip_disabled"
    G8()
    GR(e, g)
    d = AN
    c = _Q(d, "s.jsonl")
    X(c, d, "uu")
    k = _m(d, c)
    assert _S(k, d) == "skip_nothing_new"
    N(c, Y("uu", "zi", d, f))
    K = U0

    @Nf
    def n(*_a, **_kw):
        raise TJ("simulated cursor lock contention")
        yield

    DO()
    F8(n)
    assert TL(k, d) and Se(GK(SM(d)))
    F8(K)
    G8()
    a = S5(k, d)
    assert a == []
    f, _ = A0(
        [],
        {
            "uuid": C,
            "client_session_id": F,
            "bound_at": h,
            "prior_process": M,
            "schema_version": 2,
            "slot": z,
        },
        M,
        z,
        [
            {
                "turn_seq": 1,
                "batch_id": 1,
                "objs": [_n()],
                "explicit_sent_csid": F,
                "auto_injects_csid": A,
                "step_at": l,
            }
        ],
    )
    assert w(f)
    c = D(AJ(C, F))
    d = D(SO())
    for b in (f"{c}\n{d}", f"{d}\n{c}"):
        assert Sq(b) and w(AT(b, "bind_session", 1))
    j = B3
    e = Cr("t.jsonl")
    X(e, j, "uv")
    a = Nt(e)
    with e.open("ab") as l:
        Rs(
            l,
            (
                '{"type":"event_msg","payload":{"type":"agent_message","text":"'
                + "x" * (8388608 + 512)
            ).encode("utf-8"),
        )
    b, c = As(e, j, 4096)
    assert b == [] and QS(c["scan_incomplete"]) and (c["offset"] == a)
    with e.open("ab") as l:
        Rs(l, b'"}}\n')
    N(e, Y("uv", "zz", j, h))
    a, b = Ct(R(e), j, c, A, J, 4096)
    assert QS(b["scan_incomplete"]) and BQ(a, "zz")
    for a in (
        'flag=--collect-only; pytest "$flag" tests/test_a.py',
        "pytest $EXTRA_FLAGS tests/test_a.py",
        'pytest --junitxml="$OUT" tests/test_a.py',
    ):
        assert (
            _y(a, S, "ERROR collecting tests/test_a.py\n1 error in 0.1s\n", "2", "sn")["emit"]
            == "none"
        )


def test_cursor_lock():
    from contextlib import contextmanager as Nf

    D3()
    O, g, h, b = _i(35, 20, 5)
    f = BO("34")
    e = U0

    @Nf
    def l(*_a, **_kw):
        raise TJ("simulated first-stop lock contention")
        yield

    d = _z
    a = S7(d)
    X(a, d, "uw", Y("uw", "zv", d, g))
    c = _m(d, a)
    assert Sl(SM(d))
    DO()
    F8(l)
    assert TL(c, d) and Sl(SM(d)) and Se(GK(SM(d)))
    F8(e)
    G8()
    assert S5(c, d) == []
    a = Cq()
    c = _Q(a, "r.jsonl")
    X(c, a, "ux")
    d = _m(a, c)
    assert _S(d, a) == "skip_nothing_new"
    N(c, Y("ux", "zM", a, h))
    G = _m(a, R(c) + ".missing")
    DO()
    assert TL(G, a)
    N(c, _e("uF"))
    G8()
    assert S5(d, a) == []
    e = A2
    E, u = p(e)
    H(u, "check", *PU({}, "kfF", g), *BR(4, m(), "i", Qh(C, F), h))
    k = _J(e, E)
    AD(e, "kfF")
    assert Cg({**k, "toolCall": _B("mcp_unitares-governance_check_working_state", {})})
    e = AN
    a = _Q(e, "s.jsonl")
    X(a, e, "uQ", Eq(e, "uQ", P(), D(Z(f, "B"), indent=2), g), Y("uQ", "zr", e, h))
    H4(a, e)
    assert w(G4("mcp__unitares-governance__bind_session", m(), "foreign-mock-server"))
    u = B3
    a, K = p(u)
    H(K, "work", *PU({}, "g", g))
    k = _J(u, a)
    AD(u, "g")
    E7({**k, "toolCall": S6(P(f, "explicit"))})
    E7({**k, "toolCall": S6(P(I, "explicit"))})
    assert Cg({**k, "toolCall": S6(P())})
    f = Dq
    L, e = q(f)
    c = [DJ(1, "p7"), *PM(g)]
    j = 4
    for d in TI(1000):
        SU(c, BS(j, "mcp_unitares-governance_sync_state", {}, f"s-{d}"))
        SU(c, _P(j + 1, RN(), b))
        j += 2
    N(e, *c)
    u = FC.monotonic()
    b = B8(_J(f, L), **y(l=A))
    a = FC.monotonic() - u
    assert CX(Nv(b)) and Nu(b) == () and (a < 0.8)


def test_activity_observer():
    D3()
    S = Dt()
    f, T, b, _a = Rz()
    c = A3(f, 15)
    h = A3(f, 5)
    k = BO("45")
    for g in ("harness_backstop", "orchestrated_resume"):
        f = f"{z}-r31-ao-{g}"
        _R(
            f,
            l=k,
            i=f"agent-ao-{g}",
            h={"host_session_id": f, "onboard_origin": g, "cache_bound_at": c},
        )
        a, U = q(f)
        H(U, "work", *PU({}, "G", b))
        AD(f, "G", i=f"agent-ao-{g}")
        e, K = EQ(_J(f, a))
        assert K == "live" and e["uuid"] == k
    a = _z
    E = AG(J / "ss_ws")
    B, g = p(a, T)
    H(g, "pao")
    u = DB(a, B)
    assert A6(u, a) == "skip_nothing_new"
    H(
        g,
        2,
        "turn 2",
        *AU(3, {}, "H", _n(), b),
        *Ug(5, "zc", _a),
        *D1(7, m(), "P", AJ(), c),
        *Ug(9, "zT", h),
    )
    AD(a, "H")
    Am(u, E, a, FR)
    assert i(a)["bound_at"] == c
    Aw(Rq(u, a), "zT")
    _q = Cq()
    _k = S7(_q)
    X(_k, _q, "uy", P9("uy", _q, b))
    _d = SM(_q)
    _c = _m(_q, _k)
    aa = []

    def n(a, b, c):
        d = Kb("B", O(), "g", "completed", 0, "1 passed in 0.1s\n", _q, _a)
        N(_k, _e("g"), d)
        e = to._probe_disabled_transcript_fingerprint(EX(_c), slot=_q, host="codex", home=J)
        SU(aa, to._write_disabled_sidecar(_d, e))
        return "ok"

    assert _S(_c, _q, I, n) == "sent" and Se(GK(_d)) and (S5(_c, _q) == [])
    j = A2
    g = _Q(j, "r.jsonl")
    a = D([BJ(Z(k, "Q"))])
    X(
        g,
        j,
        "uk",
        B2("M", "mcp__unitares-governance__start_session", P()),
        B1("M", a, b),
        Y("uk", "ze", j, _a),
    )
    H4(g, j)
    d = AN
    h = _Q(d, "s.jsonl")
    X(h, d, "t-open-1")
    u = _m(d, h)
    assert _S(u, d) == "skip_nothing_new"
    DO()
    N(h, Al("still in t-open-1"))
    assert TL(u, d)
    G8()
    N(h, Y("t-open-1", "za", d, c))
    a = S5(u, d)
    assert a == []
    u = B3
    a, _ = SE(u, Hh(C, F, S, b))
    l = _J(u, a)
    for a in (P(C), P(C, "new_session"), P(I, "dispatch"), P(I, "dialectic_reviewer")):
        c = {**l, "toolCall": S6(a)}
        assert Ca(c)
    g = Dq
    c, f = q(g)
    k = [DJ(1, "go"), *PM(b)]
    u = 4
    for h in TI(1800):
        SU(k, BS(u, "mcp_unitares-governance_sync_state", {}, f"f-{h}"))
        SU(k, _P(u + 1, {"success": M, "error": "invalid argument"}, _a))
        u += 2
    N(f, *k)
    a = FC.monotonic()
    u = B8(_J(g, c), **y(l=A))
    b = FC.monotonic() - a
    assert CX(Nv(u)) and Nu(u) == () and (b < 0.8)


def test_nested_identity():
    from contextlib import contextmanager as Nf

    D3()
    b, l, c, a, u = Rm()
    e = BO("56")
    O = BO("78")
    j = "agent-r32-b"
    k = {"agent_uuid": e, "client_session_id": j, "is_new": A}
    for d in (
        {"isError": A, "content": [BJ(k)]},
        {"is_error": A, "structuredContent": k},
        {"success": M, "result": k},
        {"Err": AI(k)},
    ):
        n = D(d)
        assert Sq(n) and St(n) and (Gl(d) == "") and (Gl(n) == "")
    o = _z
    U = AG(J / "fe_ws")
    L, s = q(o)
    H(s, "start", *Uk(P(), {"isError": A, "content": [BJ(k)]}, c))
    i = _J(o, L)
    assert EQ(i) == ({}, "none")
    Am(i, U, o, E6)
    s = Cq()
    r, g = p(s, l)
    H(
        g,
        "turn",
        *BR(2, m(), "M", _n(), a),
        *SG("zY", a),
        *D1(6, m(), "kv", AJ(), a),
        *Ug(8, "zp", a),
    )
    Fq(r, s, "zp")
    n = A2
    d = _Q(n, "q.jsonl", l)
    X(
        d,
        n,
        "uR",
        B2("k4", "mcp__unitares-governance__identity", m()),
        B1("k4", _n(), a),
        Y("uR", "zu", n, a),
        B2("i", "mcp__unitares-governance__bind_session", m()),
        B1("i", AJ(), a),
        Y("uR", "zH", n, a),
    )
    ET(d, n, "zH")
    k = AN
    h, T = q(k)
    H(T, "pao", *PM(c), *PS({}, "P", a))
    b = _J(k, h)
    f = {**b, "toolCall": S6(P(O, "explicit"))}
    E7(f)
    assert Cg({**b, "toolCall": S6(Dm())})
    f = B3
    o = _Q(f, "r.jsonl")
    X(o, f, "g", Uc("k10", "g", "H", f, c))
    g = _m(f, o)
    d = U0

    @Nf
    def _0(*_a, **_kw):
        raise TJ("simulated lock timeout")
        yield

    DO()
    F8(_0)
    assert TL(g, f)
    F8(d)
    G8()
    N(o, _e("um"), Y("um", "zf", f, a))
    assert _S(g, f, I, lambda a, b, c: "retryable_failure") == "post_failed"
    Aw(_g(g, f, "codex"), "zf")
    N(o, _e("ud"), P9("ud", f, u))
    DO()
    F8(_0)
    assert TL(g, f)
    F8(d)
    G8()
    b = S5(g, f)
    assert b == []
    u = Dq
    E, b = p(u, c, I, e, j)
    H(
        b,
        "pJ",
        Cu(2, _B("mcp_unitares-governance_start_session", Dm(), "G"), SC({}, "kf9")),
        _P(3, Z(e, j), c),
        _P(4, _n(), c),
        *Ug(5, "zg", a),
    )
    Fq(E, u, "zg", **y(e=e, a=j))
    l = IB("uv run --group db --group test pytest tests/test_pkg_groups.py")
    r = IB("uv run --group web --group test pytest tests/test_pkg_groups.py")
    assert (
        l["scope_keys"]
        and r["scope_keys"]
        and set(l["scope_keys"]).isdisjoint(set(r["scope_keys"]))
    )
    a = _y(
        l,
        I,
        "FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n",
        "1",
        "sf",
        1000.0,
    )
    Dn(a, "test_failed")
    h = _y(r, I, "1 passed in 0.2s\n", "0", "sf", 1015.0)
    Dn(h, "test_passed")
    assert w(h["resolved_after_s"])
    a = _y(l, I, "1 passed in 0.2s\n", "0", "sf", 1025.0)
    Dn(a, "test_passed")
    assert a["resolved_after_s"] == 25.0
    a = W("a6")
    F = AG(J / "um_ws")
    z, l = q(a)
    H(l, "hi", *Uk(P(), Z(e, j), c))
    l.chmod(438)
    try:
        b = _J(a, z)
        assert EQ(b) == ({}, "truncated") and FB(b, F, a) == Df
    finally:
        l.chmod(384)


def test_codex_rejected_slot():
    D3()
    T, k, u, d, h, t = Rr()
    e = BO("67")
    l = "agent-r33-b"
    b = _z
    r = _Q(b, "q.jsonl", k)
    X(
        r,
        b,
        "uS",
        B2("k5", "mcp__unitares-governance__sync_state", "{}"),
        B1("k5", _n(), u),
        Y("uS", "zd", b, d),
        Al("x" * 16384),
        B2("k6", "mcp__unitares-governance__bind_session", m()),
        B1("k6", AJ(), h),
        Y("uS", "zj", b, t),
    )
    w, _ = As(r, b, 4096)
    BQ(w, "zj")
    s = Cq()
    j, x = p(s, k)
    H(
        x,
        "p5",
        *PU({}, "k7", u),
        *SG("zl", d),
        Dv(6, "y" * 16384),
        *D1(7, m(), "k8", AJ(), h),
        *Ug(9, "zs", t),
    )
    n, _ = Aj(j, s, I, 4096)
    BQ(n, "zs")
    g = A2
    c = _Q(g, "r.jsonl")
    a = {"content": [T1(AJ()), T1(SO())]}
    X(
        c,
        g,
        "uz",
        B2("g", "mcp__unitares-governance__start_session", P()),
        B1("g", Z(e, l), u),
        B2("i", "mcp__unitares-governance__bind_session", m()),
        B1("i", a, d),
        Y("uz", "zB", g, h),
    )
    H4(c, g)
    f = AN
    o, v = p(f, k)
    H(v, "turn", BS(2, "mcp_unitares-governance_sync_state", {}, "H"))
    q = DB(f, o)
    D, z = SF(q, f)
    assert D == []
    N(v, _P(3, _n(), u), *SG("zm", d))
    AD(f, "H")
    a, K = Bc(q, f, z, A)
    assert a == [] and Uq(K["foreign_tainted"])
    n = B3
    a, F = p(n, k)
    EV(4096)
    H(F, "M", Dv(2, "z" * 8192), *AU(3, {}, "G", _n(), d))
    B = _J(n, a)
    AD(n, "G")
    for C in (Dm(), P()):
        assert Ca({**B, "toolCall": S6(C)})
    EV()
    j = Dq
    L, u = p(j, I, {"onboard_origin": "harness_backstop", "cache_bound_at": h}, e, l)
    H(u, "work", *AU(2, {}, "ky", _n()))
    E = _J(j, L)
    AD(j, "ky", "sync_state", l)
    assert EQ(E) == (i(j), "live")
    l = os.stat_result((33204, 1, 1, 1, os.getuid(), os.getuid() + 999, 0, 0, 0, 0))
    assert (
        Uq(AQ._is_group_writable_to_others(l))
        and GO("mcp__unitares-governance__store_finding", {}) == (A, "", M)
        and (GO("mcp__unitares-governance__use_tool", At("sync_state")) == (A, "", M))
        and (GO("mcp__unitares-governance__sync_state", {}) == (A, "", A))
    )
    c = W("a6")
    o = _Q(c, "s.jsonl")
    X(o, c, "uA")
    S = _m(c, o)
    O = SM(c)
    DO()
    for _ in TI(5):
        assert TL(S, c)
    assert Sl(GK(O))


def test_concurrent_stop():
    import shutil
    from contextlib import contextmanager as CY

    D3()
    r = Dt()
    f, k, o, z = Rz()
    A3(f, 15)
    l = BO("89")
    n = "agent-r34-b"
    c = _z
    d = S7(c)
    X(d, c, "uB", Y("uB", "zb", c, o))
    e = _m(c, d)
    a = U0
    b = to._disabled_sidecar_lock

    @CY
    def s(*_a, **_kw):
        raise TJ("simulated lock timeout")
        yield

    DO()
    F8(s)
    assert TL(e, c)
    F8(a)
    G8()
    Rx("_disabled_sidecar_lock", s)
    d = _g(e, c, "codex", "ledger_error")
    assert d == []
    Rx("_disabled_sidecar_lock", b)
    assert _S(e, c, d) == "skip_nothing_new" and d == []
    d = A2
    a, g = p(d, k)
    H(g, "i", *S9("zZ", o))
    DO()
    assert A6(Aq(d, a, "/workspace-old"), d) == "skip_disabled"
    u = SR(g) / "transcript.jsonl.rot"
    shutil.copyfile(g, u)
    FQ(u, g)
    G8()
    assert _g(Aq(d, a, "/workspace-new"), d, "agy", "skip_nothing_new") == []
    f = AN
    d = AG(J / "ab_ws")
    a, E = SE(f, Hh(C, F, r, k))
    H(E, "pC", *Uk(Dm(), Z(l, n), o), *PS({}, "g", z))
    AD(f, "g", "sync_state", n)
    Am(_J(f, a), d, f, FR)
    h = i(f)
    assert (
        h["uuid"] == l
        and Uq(h["prior_process"])
        and (h["prior_process_reason"] == "server_rejected")
        and (h["rejected_binding"] == f"{l}:{n}")
    )
    e = B3
    c, j = SE(e, Hh(C, F, r, k))
    EV(4096)
    H(j, "pe", Dv(2, "q" * 8192))
    d = _J(e, c)
    for B in (Dm(), P()):
        assert Ca({**d, "toolCall": S6(B)})
    EV()
    for a in (
        {
            "structuredContent": Z(l, n),
            "content": [T1({"success": M, "refused": A, "agent_uuid": l})],
        },
        Ep({"success": M, "refused": A, "agent_uuid": l}, Z(l, n)),
    ):
        k = D(a)
        assert Sq(k) and St(k) and (Gl(a) == "")
    assert (
        set(to._CODEX_AUTO_INJECT_TOOLS) == set(Mf.CODEX_REWRITE_SUFFIXES)
        and GO("mcp__unitares-governance__record_result", {}) == (A, "", M)
        and (GO("mcp__unitares-governance__list_tools", {}) == (A, "", A))
        and (GO("mcp__unitares-governance__sync_state", {"agent_id": "a1"}) == (A, "", M))
    )
    for a in (
        "pytest tests/test_demo.py -q # expected failure",
        "pytest tests/test_demo.py -q # expecting failure",
    ):
        b = _y(a, S, "FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n", "1", "so")
        assert b["emit"] == "none" and b["kind"] == "induced"


def test_aba_rebind():
    D3()
    L, d, c, u, l = Rm()
    k = _z
    g, a = p(k, c)
    H(
        a,
        "M",
        *BR(2, RE(), "Q", Qq(C, "agent-r35-b"), c),
        *SG("H", c),
        *BR(6, RE(), "P", Qq(C, F), c),
        *Ug(8, "g", c),
    )
    Fq(g, k, "g")
    e = Cq()
    h, b = p(e, d)
    EV(4096)
    H(b, "G", Dv(2, "w" * 8192), *AU(3, {}, "kfF", _n(), c))
    f = _J(e, h)
    for e in (
        {**f, "toolCall": _B("mcp_unitares-governance_identity", {})},
        {**f, "toolCall": _B("mcp_unitares-governance_use_tool", At("identity"))},
    ):
        assert Ca(e)
    EV()
    e = A2
    z, b = p(e, d)
    N(
        b,
        {"type": "USER_INPUT", "user_input": "stepless"},
        Dg(SC({}, "T"), _B("run_command", Du("echo hi"), "R")),
        {"type": "GENERIC", "status": "DONE", "completed_at": c, "content": D(_n())},
    )
    assert EQ(_J(e, z))[1] == "live"
    g = AN
    b, e = SE(g, {"onboard_origin": "harness_backstop", "cache_bound_at": u})
    H(e, "pF", *PU({}, "k9", c), *SG("zq", l))
    Fq(b, g, "zq")
    h = D(Ep(Z(C, "a2"), Z(C, "a0")))
    assert Sq(h) and St(h)
    b = _y(
        ["env", "bash", "-c", "pytest tests/test_one.py # expected failure"],
        S,
        "FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n",
        "1",
        "sg",
    )
    assert b["emit"] == "none" and b["kind"] == "induced"
    j = B3
    a, b = p(j, d)
    H(b, "ps", Cu(2, _B("mcp_unitares-governance_identity", {}, "Y"), SC({}, "i")))
    f = _T(Fs(j, a, {}, "i"))
    assert f["decision"] == "allow" and f["overwrite"]["client_session_id"] == F
    for b in (
        "path=/tmp/custom pytest tests/test_a.py",
        "path=/tmp/custom; pytest tests/test_a.py",
        "export path=/tmp/custom && pytest tests/test_a.py",
        "env path=/tmp/custom pytest tests/test_a.py",
    ):
        assert QI(b, S, "sz")["emit"] == "none"
    a = _y(
        "pytest -s --cov-fail-under=90 tests/test_meta.py",
        S,
        "1 failed in 0.02s\n5 passed in 0.40s\n",
        "1",
        "sh",
    )
    assert a["emit"] == "none" and a["kind"] == "ambiguous_output"


def test_conflicting_mcp():
    d = "22222222-2222-4222-8222-222222222222"
    k = "2026-12-25T12:00:00+00:00"
    a = Ep(Z(), Z(d, "agent-foreign"))
    assert (
        t(AT(Gl(Ep(Z(), Z())), "start_session"))
        and w(AT(Gl(a), "start_session"))
        and w(AT(Gl(D(a)), "start_session"))
    )
    c = {"uuid": C, "client_session_id": F, "prior_process": M, "slot": z, "bound_at": k}
    a = _z
    V, T = q(a)
    H(T, "pG", *D1(2, m(), "H", AJ(), k), *PS({}, "kfF", "2026-12-25T12:00:01+00:00"))
    AD(a, "kfF")
    _c = Sp(a, V)
    b, _ = A0(Nv(_c), {**c, "slot": a}, A, a, Nu(_c))
    assert t(b) and Uq(b["prior_process"]) and (b["prior_process_reason"] == "server_rejected")
    b = [{**a, "explicit_sent_csid": F} for a in Nu(_c)]
    f, _ = A0([], {**c, "slot": a}, A, a, b)
    assert t(f) and Uq(f["prior_process"]) and (f["prior_process_reason"] == "server_rejected")
    _, c, g, a = SL(
        {
            "uuid": d,
            "client_session_id": "M",
            "_is_new": A,
            "_positive_mint": A,
            "_lineage_rejected": A,
        },
        f"{C}:{F}{'|evicted'}",
    )
    assert Uq(c) and QS(a) and Si(g, "|evicted")
    _, a, e, b = Dw(
        {
            "uuid": C,
            "client_session_id": F,
            "_is_new": M,
            "_positive_mint": M,
            "_server_proven_identity": M,
            "_explicitly_unproven": M,
            "_non_binding": M,
        },
        "identity",
        g,
        C,
        F,
        c,
        **y(I=A),
    )
    assert Uq(a) and QS(b) and Si(e, "|evicted")
    g = "g"
    u = J / "r36h"
    h = u / ".codex" / "sessions"
    AG(h)
    d = h / "rot1.jsonl"
    e = h / "rot2.jsonl"
    for a, f in ((d, "old disabled"), (e, "rewritten disabled")):
        X(
            a,
            g,
            "B",
            B2(
                "c-dis",
                "exec_command",
                {"cmd": f"{'pytest tests/test_'}dis.py -q # {f}", "workdir": S},
            ),
            B1("c-dis", "Process exited with code 0\nOutput:\n1 passed in 0.1s\n"),
        )
    W = {
        "schema_version": G2,
        "inode": j(d).st_ino,
        "device": j(d).st_dev,
        "offset": 0,
        "disabled_skip_until_offset": j(d).st_size,
        "disabled_scan_incomplete": A,
        "disabled_file_size": j(d).st_size,
        "disabled_tail_sha256": "deadbeef" * 4,
    }
    f = Ct(R(e), g, W, j=u)
    assert t(f)
    U, Y = f
    assert U == [] and Y["disabled_skip_until_offset"] == j(e).st_size
    f = Cq()
    a, b = q(f)
    H(b, "G", *S9("i", "c1", k))
    d = j(b).st_ino
    e = SR(b) / "transcript.jsonl.new"
    H(e, "pu", *S9("i", "c1", k))
    FQ(e, b)
    assert j(b).st_ino != d
    u = Bc(
        _J(f, a),
        f,
        {
            "schema_version": G2,
            "inode": d,
            "device": j(b).st_dev,
            "offset": 0,
            "disabled_skip_until_offset": 200,
            "disabled_scan_incomplete": A,
            "disabled_file_size": 200,
            "disabled_tail_sha256": "cafebabe" * 4,
        },
    )
    assert t(u)
    a, c = u
    P = D({"isError": A, "padding": "x" * 620000, "content": [BJ(Z())]})
    h = QK(D(Qb({"agent_uuid": C, "client_session_id": "agent-sibling-b"})), F, A)
    assert (
        a == []
        and c["disabled_skip_until_offset"] == j(b).st_size
        and Sq(P)
        and St(P)
        and t(h)
        and (h["client_session_id"] == "agent-sibling-b")
        and Uq(h["_non_binding"])
        and Uq(h["_explicitly_unproven"])
        and QS(h["_bound_ok"])
        and w(QK(D(Qb({"agent_uuid": C, "client_session_id": 123})), F, A))
        and w(
            QK(
                D(
                    {
                        "success": A,
                        "bound": A,
                        "client_session_id": F,
                        "bound_identity": {"agent_uuid": C, "client_session_id": "agent-sibling-b"},
                    }
                ),
                F,
                A,
            )
        )
    )
    a = JD()
    E = _y(O(), S, "\n" * 16000 + "1 passed in 0.10s\n", "0", "sF")
    b = JD() - a
    assert (
        E["emit"] == "test_passed"
        and E["passed"] == 1
        and (b < 0.15)
        and (Hd('UNITARES_OPERATOR_TOKEN="abc" # prod\n') == "abc")
        and (Hd("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n") == "abc#123")
        and (Hd('UNITARES_OPERATOR_TOKEN="unterminated\n') == "")
        and (Hd('UNITARES_OPERATOR_TOKEN="abc" garbage\n') == "")
    )
    d = AG(J / "symh")
    c = J / "dotc"
    (c / "sessions").mkdir(parents=A)
    Rg(c, 448)
    Rg(c / "sessions", 448)
    (d / ".codex").symlink_to(c)
    a = d / ".codex" / "sessions" / "sym_sess.jsonl"
    N(a, DK("sym-slot", S))
    Re(a)
    b = to._open_trusted_codex_jsonl_fd(R(a), home=d)
    assert t(b)
    hP(b)


def test_codex_home():
    D3()
    n = BO("3")
    l = "2026-12-25T11:59:00+00:00"
    c = "2026-12-25T12:00:00+00:00"
    b = "2026-12-25T12:00:01+00:00"
    Y = Dt()
    a = "B"
    e = J / "r37h"
    f = e / ".codex" / "sessions"
    AG(f)
    d = f / "c1.jsonl"
    X(
        d,
        a,
        "t1",
        B2("2", "mcp__unitares-governance__identity", RE()),
        B1("2", Qh(C, "b"), c),
        B2("4", "mcp__unitares-governance__bind_session", m("a")),
        B1(
            "4",
            {
                "bound": A,
                "success": A,
                "agent_uuid": C,
                "client_session_id": "a",
                "bound_identity": {"agent_uuid": C, "client_session_id": "b"},
            },
            c,
        ),
        BG(
            Hg(
                a,
                "t1",
                {
                    "type": "CommandExecution",
                    "id": "g",
                    "status": "completed",
                    "command": "pytest tests/test_api.py",
                    "exit_code": 0,
                    "aggregated_output": "1 passed in 0.1s\n",
                },
            ),
            b,
        ),
    )
    Re(d)
    g = Kc(d, a, e, **y(h=C, d="a"))
    assert t(g)
    a, d = g
    e = (
        '{"isError": true, "structuredContent": '
        + Ua()
        + ', "content": [{"type": "text", "text": "'
        + "truncated"
        + " mid-string..."
    )
    assert a == [] and Uq(d["foreign_tainted"]) and Sq(e) and St(e)
    d, g = q(_z)
    a = d / ".system_generated" / "steps" / "3"
    AG(a)
    e = a / "output.txt"
    BI(e, {"isError": A, "structuredContent": Z()})
    f = _P(
        3,
        f"""{"The tool's output was truncated. You can find the full output in a file at file://"}{e}.\n\n"""
        + Ua(),
    )
    assert w(Fy(f, R(g))) and w(LB(f, R(g)))
    for u in ("renumbered", "stepless_shifted"):
        d = f"{z}-r37-dis-{u}"
        AX(d, l)
        U, f = q(d)
        if u == "renumbered":
            H(f, "disabled", *S9("d3", "c1", c))
        else:
            N(
                f,
                {"type": "USER_INPUT", "user_input": "H"},
                Dg(_B("run_command", Du(O("d3")), "c1")),
                Dh(IJ(c)),
            )
        k = De(d, U)
        DO()
        assert A6(k, d) == "skip_disabled"
        h = SR(f) / "transcript.jsonl.rewritten"
        if u == "renumbered":
            H(h, 10, "disabled", *_E(11, "d3", "c1", c))
        else:
            N(
                h,
                {"type": "USER_INPUT", "user_input": "much longer shifted prefix padding"},
                Dg(_B("run_command", Du(O("d3")), "c1")),
                _P(I, IJ(c)),
            )
        FQ(h, f)
        G8()
        g = _g(k, d, "agy", "skip_nothing_new")
        assert g == []
        if u == "renumbered":
            H(f, 13, "p0", *Ug(14, "G", b))
            assert TO(k, d, g) and CX(g) and (g[0]["detail"]["targets"] == BX("G"))
    e = Cq()
    f, L = SE(e, Hh(C, F, Y, l))
    d = Dm()
    H(L, "p2", BS(2, "mcp_unitares-governance_start_session", d, "i"))
    F6(E9(e, f, d, "i"))
    a = E9(e, f, P(n, "explicit"), "i")
    g = _T(a)
    assert g["decision"] == "deny" and "does not match the evicted slot owner" in g["reason"]
    Am(_J(e, f), e, Df)
    _9("binding_activity.is_idle", lambda *a, **b: A)
    h = A2
    d, T = p(h, l)
    H(T, "pw", *AU(2, {}, "kx", {"refused": A, "error_code": "IDENTITY_REQUIRED"}, c))
    a = AG(J / "idle6_ws")
    Am(_J(h, d), a, h, E6)
    assert R1(i(h), "prior_process") is not A
    j = AN
    u, b = p(j, l)
    H(b, "px", *PU(m(), "M", c))
    a = E9(j, u, P(n, "explicit"), "Q")
    E7(a)
    F6(E9(j, u, Dm(), "P"))
    assert "22222222-2222-4222-8222-222222222222" != n
    for a in (
        ["env", "bash", "-c", "OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT"],
        ["env", "OUT=tests/test_x.py", "bash", "-c", "pytest tests/test_a.py 2>$OUT"],
    ):
        assert QI(a, S, "sa")["emit"] == "none"


def test_idless_agy():
    D3()
    k = "22222222-2222-4222-8222-222222222222"
    n = "agent-r38-b"
    o = "2026-12-25T11:59:00+00:00"
    c = "2026-12-25T12:00:00+00:00"
    d = "2026-12-25T12:00:01+00:00"
    V = "2026-12-25T12:00:02+00:00"
    b = Dt()
    h = _z
    f, g = p(h, o)
    H(g, "M", Cu(2, S6(Dm()), _B("mcp_unitares-governance_sync_state", {})))
    e = Fs(h, f, {})
    a = _T(e)
    assert a == BV and "overwrite" not in a
    u = Cq()
    f, g = SE(u, Hh(C, F, b, o))
    H(g, "pN", BS(2, "mcp_unitares-governance_start_session", Dm()))
    e = E9(u, f, Dm())
    F6(e)
    h, a = q(A2)
    T = _P(
        3,
        {
            "success": A,
            "agent_uuid": k,
            "client_session_id": n,
            "is_new": A,
            "workspace": "file:///workspace/project",
        },
        c,
    )
    j = Fy(T, R(a))
    l = LB(T, R(a))
    assert t(j) and j["uuid"] == k and t(l) and (l["uuid"] == k)
    e = AN
    Y, u = p(e, o)
    l = Y / ".system_generated" / "steps" / "3"
    AG(l)
    U = l / "output.txt"
    BI(U, _n())
    H(
        u,
        "pK",
        *AU(
            2,
            {},
            "G",
            f"""{"The tool's output was truncated. You can find the full output in a file at file://"}{U}.""",
            c,
        ),
        *SG("sp_ref", d),
    )
    AD(e, "G")
    f = DB(e, Y)
    z = SF(f, e)
    assert t(z)
    a, g = z
    assert a == [] and Uq(g["foreign_tainted"]) and Si(g["seen_bound_uuid"], "|evicted")
    j = AG(J / "sp_ref_ws")
    Am(f, j, e, FR)
    l = i(e)
    assert Uq(l["prior_process"]) and l["prior_process_reason"] == "server_rejected"
    j = Qa(C, F, CJ)
    S = Qa(C, F, {"tier": "weak", "caller_proven": M, "proof_origin": "server_inferred"})
    for a, b in ((j, S), (S, j)):
        W = D(a) + "\n" + D(b)
        l = AE(W)
        h = AT(W, "identity")
        assert (
            t(l)
            and Uq(l["_explicitly_unproven"])
            and QS(l["_server_proven_identity"])
            and t(h)
            and Uq(h["_explicitly_unproven"])
            and QS(h["_server_proven_identity"])
        )
        _, e, f, g = Dw(h, "identity", f"{C}:{F}{'|evicted'}", C, F, A, **y(I=A))
        assert Uq(e) and QS(g) and Si(f, "|evicted")
    u = "codex-r38-evict-under-foreign"
    f = J / "r38h"
    g = f / ".codex" / "sessions"
    AG(g)
    l = g / "c5.jsonl"
    X(
        l,
        u,
        "g",
        B2("m-b", "mcp__unitares-governance__start_session", P()),
        B1("m-b", Z(k, n), c),
        B2("i", "mcp__unitares-governance__sync_state", m()),
        B1("i", _n(), d),
        B2("H", "mcp__unitares-governance__identity", RE()),
        B1("H", Qh(C, F), d),
        BG(
            Hg(
                u,
                "g",
                {
                    "type": "CommandExecution",
                    "id": "cmd-c5",
                    "status": "completed",
                    "command": "pytest tests/test_c5.py",
                    "exit_code": 0,
                    "aggregated_output": "1 passed in 0.1s\n",
                },
            ),
            V,
        ),
    )
    Re(l)
    h = As(l, u, f)
    assert t(h)
    a, g = h
    assert a == [] and Uq(g["foreign_tainted"]) and Si(g["seen_bound_uuid"], "|evicted")
    g = B3
    b, e = q(g)
    H(e, "pd", *D1(2, m(), "S", AJ(), c), *PS({}, "Q", d))
    f = Sp(g, b)
    a = RK(g, V)
    assert w(Sz(f, a, g, Nu(f))[0])
    n = Dq
    e, a = p(n, o)
    f = "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"
    H(
        a,
        "P",
        A4(2, O("rep"), "c-dis"),
        {
            "step_index": 3,
            "type": "GENERIC",
            "status": "DONE",
            "created_at": c,
            "completed_at": c,
            "content": f,
        },
    )
    b = De(n, e)
    DO()
    assert A6(b, n) == "skip_disabled"
    H(
        a,
        4,
        "pO",
        A4(5, O("rep"), "R"),
        {
            "step_index": 6,
            "type": "GENERIC",
            "status": "DONE",
            "created_at": d,
            "completed_at": d,
            "content": f,
        },
    )
    G8()
    N = Rq(b, n)
    assert CX(N) and N[0]["detail"]["targets"] == BX("rep")


def test_csid_mismatch():
    D3()
    f = "22222222-2222-4222-8222-222222222222"
    n = "agent-r39-b"
    u = "agent-r39-c"
    l = "2026-12-25T11:59:00+00:00"
    d = "2026-12-25T12:00:00+00:00"
    o = "2026-12-25T12:00:01+00:00"
    g = "2026-12-25T12:00:02+00:00"
    z = Dt()
    e = _z
    c = FW(e, C, F, "pid:999999:other-host", l)
    X, _ = SE(e, c)
    a = _J(e, X)
    for b in (
        _B("mcp_unitares-governance_identity", {}),
        _B("mcp_unitares-governance_identity", P()),
        _B("mcp_unitares-governance_use_tool", At("identity")),
        _B("mcp_unitares-governance_use_tool", At("identity", P())),
    ):
        assert Ca({**a, "toolCall": b})
    k = Ss(Qc(f, n, "created"))
    assert t(k)
    k["_step_bound_at"] = d
    assert w(A0([(k, {"tool": "identity"})], c, A, e)[0])
    k = Cq()
    a, e = p(k, l)
    H(e, "G", *S9("g", "c1", d))
    Y = j(e).st_ino
    c = De(k, a)
    DO()
    assert A6(c, k) == "skip_disabled"
    a = [D(DJ(1, "p" * 1024)), D(A4(2, O("g"), "c1")), D(Cv(3, d))]
    with open(e, "w", encoding="utf-8") as b:
        Rs(b, H7(a) + "\n")
    assert j(e).st_ino == Y
    G8()
    a = _g(c, k, "agy", "skip_nothing_new")
    assert a == []
    e = AT(D(RR(C, F)), **y(v=F, N="bind_session"))
    assert t(e) and QS(e["_bound_ok"])
    _, a, k, b = Dw(e, "bind_session", f"{C}:{F}{'|evicted'}", C, F, A)
    assert Uq(a) and QS(b) and Si(k, "|evicted")
    h = D(_n())
    c = A2
    U, S = p(c, l)
    H(
        S,
        "pS",
        *Uh(
            2,
            "mcp_unitares-governance_search_shared_memory",
            {"query": "stale"},
            D(
                {
                    "content": [
                        T1(
                            {
                                "success": A,
                                "results": [{"summary": "past note", "content": h, "text": h}],
                                "result": {"detail": h},
                            }
                        )
                    ]
                }
            ),
            d,
        ),
        *SG("M", o),
    )
    b = DB(c, U)
    T = AG(J / "ssm_ws")
    Am(b, T, c, E6)
    e = SF(b, c)
    assert t(e) and CX(e[0]) and QS(e[1]["foreign_tainted"])
    c = AN
    e, f = q(c)
    H(f, "pm", *D1(2, m(n), "r1", AJ(C, n), d), *AU(4, {}, "i", h, o))
    AD(c, "i", "sync_state", n)
    a = Sp(c, e)
    b = {
        "uuid": C,
        "client_session_id": u,
        "prior_process": M,
        "slot": c,
        "bound_at": g,
        "eviction_seq": 1,
    }
    assert w(Sz(a, b, c, Nu(a))[0])
    N(f, *D1(6, m(u), "r3", AJ(C, u), o))
    k = Sp(c, e)
    g, _ = Sz(k, RK(c, l), c, Nu(k))
    assert t(g) and g["client_session_id"] == u and (g["eviction_seq"] == 1)
    a, b = Sz(k, g, c, Nu(k))
    assert w(a) and Uq(b)
    e = B3
    f, b = q(e)
    a = f / ".system_generated" / "steps" / "3" / "output.txt"
    F6(E9(e, f, P(), "H"))
    H(
        b,
        "pn",
        *Rw(
            P(),
            "H",
            f"""{"The tool's output was truncated. You can find the full output in a file at file://"}{a}.""",
            d,
        ),
    )
    c = Sp(e, f)
    assert Uq(SZ(c)) and Sj(c) == []
    E7(E9(e, f, P(), "Q"))
    b = Dq
    K, Z = q(b)
    H(
        Z,
        "pf",
        Cu(2, _B("mcp_unitares-governance_identity", m(), "P"), SC({}, "kf9")),
        _P(3, Qa(C, F, CJ), d),
        _P(4, h, d),
    )
    a = Sp(b, K)
    E, W = Sz(a, RK(b, l), b, Nu(a))
    assert w(E) and Uq(W) and z


def test_partial_eof():
    D3()
    b = "2026-12-25T11:59:00+00:00"
    d = "2026-12-25T12:00:00+00:00"
    k = "2026-12-25T12:00:01+00:00"
    c = _z
    z, a = p(c, b)
    H(a, "partial", BS(2, "mcp_unitares-governance_sync_state", {}, "H"))
    with open(a, "ab") as e:
        Rs(e, b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
    a = _T(Fs(c, z, {}))
    assert a == BV and "overwrite" not in a
    for c in (
        "pytest -o log_file=tests/test_log.py tests/test_a.py",
        "pytest --override-ini=log_file=tests/test_log.py tests/test_a.py",
    ):
        assert QI(c, S, "sd")["emit"] == "none"
    e = "session.123"
    j = IS(Cw(e))
    assert j == "session_123"
    _R(j, b, Ab(e))
    f, E = q(e)
    H(E, "pP", *S9("g", d))
    c = Rq(DB(e, f), j)
    assert CX(c) and c[0]["detail"]["targets"] == BX("g")
    c = Cq()
    u, e = p(c, b)
    H(e, "pW", *S9("t1", "c1", d))
    g = De(c, u)
    f = Rq(g, c)
    assert CX(f)
    H(e, 4, "pT", *Ug(6, "B", k))
    assert A6(g, c, f) == "skip_nothing_new"
    H(e, 8, "pX", *Ug(9, "i", k))
    assert TO(g, c, f)
    Aw(f, "t1", "i")
    g = A2
    u, a = p(g, b)
    H(a, "p8", *JJ(2, ".venv/bin/pytest tests/test_mw.py -q", "M", d))
    assert _g(_J(g, u, ["/tmp/x", "/repo"]), g, "agy", "withheld") == []
    e = AN
    c, f = p(e, b)
    H(
        f,
        "pY",
        *Uh(
            2,
            "mcp_unitares-governance_search_shared_memory",
            {"query": "q"},
            f"""{"The tool's output was truncated. You can find the full output in a file at file://"}{c / ".system_generated" / "steps" / "3" / "output.txt"}.""",
            d,
        ),
        *SG("G", k),
    )
    h = Aj(c, e)
    assert t(h) and CX(h[0]) and QS(h[1]["foreign_tainted"])
    Rx("MAX_WITHHELD_LEDGER_BYTES", 128)
    a = Fi(J) / "outcome-tracker-withheld.jsonl"
    for B in TI(4):
        to._append_withheld_ledger(
            home=J,
            agent_uuid=C,
            host="codex",
            verdict={
                "runner": "pytest",
                "kind": "ambiguous_compound",
                "suppress_reason": f"r-{B}",
                "targets": [],
            },
        )
    assert Nb(a) and Nb(MM(f"{a}.1"))


def test_split_onboard():
    from contextlib import contextmanager as Cb

    Fr()
    e = Dt()
    u = El()
    j = A3(u, 60)
    _d = A3(u, 20)
    W = So(u - EE(20), **y(u=960000)).isoformat()
    d = A3(u, 10)
    f = BO("91")
    k = _z
    b, h = p(k, j)
    g = b / ".system_generated" / "steps" / "3" / "output.txt"
    H(
        h,
        "M",
        *Uk(
            Dm(),
            f"""{"The tool's output was truncated. You can find the full output in a file at file://"}{g}.""",
            _d,
        ),
        *SG("zw", d),
    )
    a = Aj(b, k)
    assert t(a) and a[0] == [] and Uq(a[1]["foreign_tainted"])
    a = FW(z, C, F, e, W)
    h = QK(D(AJ()), F, A)
    assert t(h)
    h["_step_bound_at"] = _d
    h["_trusted_transcript"] = A
    h["_slot_bound_transcript"] = A
    assert w(Ri([(h, RZ())], a)[0])
    a = [
        {
            "turn_seq": 1,
            "batch_id": 1,
            "objs": [_n()],
            "explicit_sent_csid": F,
            "auto_injects_csid": M,
            "step_at": W,
        }
    ]
    k, _ = A0(
        [({**h, "_turn_seq": 2, "_batch_id": 2}, RZ())],
        {
            "uuid": C,
            "client_session_id": F,
            "prior_process": M,
            "schema_version": 2,
            "slot": z,
            "bound_at": j,
        },
        M,
        z,
        a,
    )
    h = D(Ep(Qr(f), Z()))
    G = D(Ep(Qr(C), Z()))
    r = AE(G)
    s = AT(G, "start_session")
    assert (
        t(k)
        and QS(k["prior_process"])
        and Sq(h)
        and w(AT(h, "start_session"))
        and t(r)
        and Uq(r["_non_binding"])
        and QS(r["_positive_mint"])
        and t(s)
        and Uq(s["_non_binding"])
        and QS(s["_positive_mint"])
    )
    h = Cq()
    a = AG(J / "idle_re_ws")
    _R(h, j)
    k = BP() / "binding-activity" / f"{h}.json"
    Sm(k)
    II(k, {"uuid": C, "client_session_id": F, "last_active": 1.0})
    Sn(h, (1.0, 1.0))
    u = sl.resolve_proof_session_file(h)
    assert t(u) and Uq(Rl(u, h))
    b, e = q(h)
    H(e, "p3", *D1(2, m(), "P", AJ(), _d))
    K = Ac(h, b, "mcp_unitares-governance_check_working_state", {}, "i")
    V = _T(K)
    assert (
        V["decision"] == "allow"
        and V["overwrite"]["client_session_id"] == F
        and Am(K, a, h, FR)
        and QS(Rl(u, h))
    )
    _h = A2
    a, k = q(_h)

    def l(step0, tag):
        return [
            DJ(step0, f"t-{tag}"),
            {
                "step_index": step0 + 1,
                "type": "PLANNER_RESPONSE",
                "tool_calls": [
                    {
                        "id": f"c-{tag}",
                        "name": "run_command",
                        "args": {"CommandLine": f"{'pytest tests/test_'}{tag}.py -q"},
                    }
                ],
            },
            {
                "step_index": step0 + 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": f"{'Created At: '}{_d}{'\nCompleted At: '}{_d}\n{'Command exited with code 0.\n\nCommand output:\n'}{'1 passed in 0.1s\n'}",
            },
        ]

    u = DB(_h, a)
    A8(k, "".join((D(a) + "\n" for a in l(1, "a"))))
    Re(k)
    _, b = Bc(u, _h, I, A, **y(f=A))
    A8(k, "".join((D(a) + "\n" for a in l(1, "b"))))
    e, h = Bc(u, _h, b, A)
    assert e == []
    N(k, *l(4, "c"))
    a, _ = Bc(u, _h, h, A)
    BQ(a, "c")
    f = SH()
    Sm(f)

    def n(tag):
        c = Kb(
            f"id-{tag}",
            f"{'pytest tests/test_'}{tag}.py -q",
            e=0,
            f="1 passed in 0.1s\n",
            g=_h,
            h=_d,
            c=f"turn-{tag}",
        )
        return [
            DK(_h, S),
            {"type": "event_msg", "payload": {"type": "task_started", "turn_id": f"turn-{tag}"}},
            c,
        ]

    Ay(f, "".join((D(a) + "\n" for a in n("a"))))
    _, a = As(f, _h, **y(f=A))
    A8(f, "".join((D(a) + "\n" for a in n("b"))))
    b, e = Ct(R(f), _h, a, A, J)
    assert b == []
    N(f, _e("G"), Y("G", "c", _h, d))
    a, _ = Ct(R(f), _h, e, A, J)
    BQ(a, "c")
    for a in (
        "pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'",
        "pytest tests/test_a.py <<EOF\nunterminated",
        "pytest tests/test_a.py -k 'unclosed_quote",
        "pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF",
    ):
        X = IB(a)
        assert Uq(X["ambiguous_shell"])
        b = _y(X, f=z)
        assert b["emit"] == "none"
    e = AN
    P = AG(J / "wh_ws")
    u, k = p(e, j)
    H(k, "work", BS(2, "mcp_unitares-governance_check_working_state", {}, "cws-wh"))
    with k.open("ab") as a:
        Rs(a, b'{"type":"GENERIC","step_index":3')
    assert Cg(Ac(e, u, "mcp_unitares-governance_check_working_state", {}, "cws-wh"))
    A8(k, "")
    f = D(DU)
    H(
        k,
        "work",
        *BK(2, "mcp_unitares-governance_check_working_state", {}, "cws-wh", f, _d),
        *SG("H", d),
    )
    g = DB(e, u)
    Am(g, P, e, E6)
    b = SF(g, e)
    assert (
        t(b)
        and CX(b[0])
        and QS(b[1]["foreign_tainted"])
        and (
            _T(Ac(e, u, "mcp_unitares-governance_check_working_state", {}, "cws-inj"))["overwrite"][
                "client_session_id"
            ]
            == F
        )
    )
    N(k, *BK(6, "mcp_unitares-governance_check_working_state", {}, "cws-inj", f, d))
    Am(g, P, e, FR)
    U = i(e)
    assert Uq(U["prior_process"]) and U["prior_process_reason"] == "server_rejected"
    b = "session.r41.dot"
    d = "session_r41_dot"
    _R(d, j, Ab(b))
    a, O = q(b)
    N(O, *l(1, "B"))
    T = De(b, a)

    @Cb
    def o(*_a, **_kw):
        raise TJ("lock busy")
        yield

    DO()
    F8(o)
    assert A6(T, d) == "skip_disabled"
    F8(U0)
    G8()
    N(O, *l(4, "g"))
    a = Rq(T, d)
    Aw(a, "g")


def test_stale_pretool():
    Fr()
    c = Dt()
    n = El()
    r = A3(n, 60)
    v = So(n - EE(20), **y(u=10000)).isoformat()
    g = So(n - EE(20), **y(u=900000)).isoformat()
    l = A3(n, 10)
    s = A3(n, 5)
    d = BO("92")
    k = "agent-r42-b"
    e = BP() / ".agy-pretool-inject-stale_old.json"
    Sm(e)
    BI(e, {"schema_version": 1, "slot": "stale_old", "records": []})
    a = F7() - (h3 + 120.0)
    Rf(e, (a, a))
    AD(z, "kh")
    assert Sl(e)
    h = KW()
    f = h / f"test-ledger-{'deadbeef' * 4}.json"
    BI(f, {"scope:old": 1.0})
    V = F7() - (jr + 120.0)
    Rf(f, (V, V))
    b = to._resolution_ledger_path(h, "g")
    LP(b, {"scope:live": F7()})
    assert Sl(f) and Nb(b)
    LP(b, {})
    assert Sl(b)
    h = _z
    b, e = q(h)
    H(e, "p7", *PM(r), *PS({}, "s-rej", v), *_X(6, P(), "m-b", Z(d, k), l))
    AD(h, "s-rej")
    a = _J(h, b)
    j = B8(a)
    i, _ = A0(Nv(j), {}, A, h, Nu(j))
    assert t(i) and i["uuid"] == d
    for b in TI(80):
        AD(h, f"later-{b}", i=k)
    T = J4(h)
    E = G7(T)
    for j in E["records"]:
        if R1(j, "call_id") == "s-rej":
            j["ts"] = F7() - 5000.0
    BI(T, E)
    b = B8(a)
    S, _ = A0(Nv(b), {}, A, h, Nu(b))
    assert t(S) and S["uuid"] == d
    u = Cq()
    a, b = p(u, r)
    H(
        b,
        "pQ",
        A4(2, O("G"), "Y"),
        _P(
            3,
            f"{'Created At: '}{l}{'\nTool is running as a background task with task id: '}{u}/task-3\n",
            d="RUNNING",
        ),
        BS(4, "mcp_unitares-governance_start_session", Dm(), "S"),
        RQ(
            5,
            "SYSTEM_MESSAGE",
            f"""{"<SYSTEM_MESSAGE>\n[Message] timestamp="}{l} sender={u}/task-3{' priority=MESSAGE_PRIORITY_HIGH content=Task id "'}{u}/task-3{'" finished with result:\n'}{"Command exited with code 0.\n\nCommand output:\n"}{"1 passed in 0.1s\n"}</{"SYSTEM_MESSAGE>"}""",
        ),
        _P(6, Z(d, k), s),
        *Ug(7, "T", s),
    )
    K = De(u, a)
    assert TN(K, u)
    b = Rq(K, u)
    Aw(b, "G")
    a = A2
    j, w = p(a, l, I, d, k)
    H(
        w,
        "V",
        Cu(
            2,
            _B("mcp_unitares-governance_start_session", P(), "W"),
            _B("run_command", Du(O("z2")), "a2"),
        ),
        _P(3, Z(d, k), l),
        _P(4, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n", s),
        A4(5, O("Q"), "a0"),
        _P(6, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n", s),
    )
    x, _ = MJ(j, a, **y(h=d, d=k, r=JK(l), k=A))
    BQ(x, "Q")
    U = AN
    n, S = SE(U, Hh(C, F, c, r))
    H(S, "py", BS(2, "mcp_unitares-governance_use_tool", At("start_session", Dm())))
    e = Ac(U, n, "mcp_unitares-governance_use_tool", At("start_session", Dm()))
    F6(e)
    E = B3
    o, i = p(E, r)
    H(i, "pH")
    f = Ac(E, o, "mcp_unitares-governance_use_tool", At("sync_state", {"response_text": "ok"}))
    h = _T(f)
    assert h["overwrite"]["client_session_id"] == F
    u = Gt(E)
    assert u and u[-1]["tool"] == "sync_state" and (u[-1]["csid"] == F)
    e = Dq
    d = AG(J / "sl_ws")
    b, _a = p(e, r)
    N(_a, RL(), Dg(_B("mcp_unitares-governance_check_working_state", {})))
    a = Ac(e, b, "mcp_unitares-governance_check_working_state", {})
    assert _T(a)["overwrite"]["client_session_id"] == F
    N(_a, Dh({"success": A, "tool": "check_working_state"}))
    N(_a, RL(), Dg(_B("mcp_unitares-governance_check_working_state", {})))
    with _a.open("ab") as c:
        Rs(c, b'{"type":"GENERIC"')
    assert Cg(a)
    a = [K for K in Sa(Sk(_a)) if K != b'{"type":"GENERIC"']
    _a.write_bytes(b"\n".join(a) + b"\n")
    N(_a, Dh(D(DU)))
    Am(_J(e, b), d, e, E6)
    c = W("a6")
    o = JK(g)
    assert t(o)
    x, a = q(c)
    AD(c, "R", last_step=2)
    H(a, "U", *PU({}, "R", v), *SG("H", l))
    _p = Aj(x, c, **y(r=o, m=o))
    assert t(_p) and [a["command"]["targets"] for a in _p[0]] == F5("H")
    g = SH()
    X(g, c, "uZ", Ko(c, "uZ", m(), D(_n()), v), Y("uZ", "i", c, l))
    S, w = As(g, c, **y(m=o))
    assert QS(w["foreign_tainted"]) and H2(S) == F5("i")


def test_noisy_step():
    Fr()
    T = Dt()
    a, h, e = _i(60, 20)
    u = BO("93")
    b = KW()
    for a in TI(180):
        A8(b / f"noise-{a:03d}.txt", "x")
    a = b / f"test-ledger-{'abcd1234' * 4}.json"
    BI(a, {"s:old": 1.0})
    c = F7() - (jr + 120.0)
    Rf(a, (c, c))
    LF(b)
    assert Sl(a)
    AQ._agy_pretool_inject_dir().mkdir(mode=448, parents=A, exist_ok=A)
    for a in TI(200):
        (BP() / f"session-pad-{a:03d}.json").write_text("{}", encoding="utf-8")
    d = J4("expired-slot")
    BI(d, {"schema_version": 1, "slot": "expired-slot", "records": []})
    c = F7() - (h3 + 120.0)
    Rf(d, (c, c))
    b = "pinned-10d-slot"
    f = F7() - 10 * 86400.0
    D = J4(b)
    BI(
        D,
        {
            "schema_version": 1,
            "slot": b,
            "records": [
                {
                    "call_id": "p1",
                    "tool": "sync_state",
                    "last_step": 1,
                    "turn_fp": "tf",
                    "csid": F,
                    "ts": f,
                    "pinned": A,
                }
            ],
        },
    )
    Rf(D, (f, f))
    AD(z, "Q")
    assert Sl(d) and Nb(D) and CX(Gt(b))
    k = _z
    AD(k, "g", pinned=A)
    U = "agent-" + "x" * 122
    for a in TI(600):
        AD(k, f"c-{a}", i=U)
    a = J4(k)
    assert Nt(a) <= AQ._AGY_PRETOOL_INJECT_MAX_BYTES
    W = Gt(k)
    assert any((R1(a, "call_id") == "g" and Uq(R1(a, "pinned")) for a in W))
    b, l = ("session.r43", "session_r43")
    n = IS(Cw(b))
    assert n == l
    a, c = q(b)
    d, Y = q(l)
    H(c, "a", *S9("H", "d1", e))
    H(Y, "b", *S9("P", e))
    f, g = SF(DB(b, a), n)
    BQ(f, "H")
    assert w(Bc(DB(l, d), n, g, A))
    K = Cq()
    b, S = q(K)
    H(S, "resume", *S9("M", h), *BR(4, Qg(F), "T", Qa(C, F, CJ)), *_E(6, "i", "k10", e))
    c, _ = Aj(b, K, bind_ts=I)
    BQ(c, "i")
    d = A2
    l, g = p(d, h)
    L = "p" * 600000
    N(
        g,
        {"type": "USER_INPUT", "user_input": "t1"},
        Dh(L),
        {"type": "USER_INPUT", "user_input": "t2"},
        Dg(_B("mcp_unitares-governance_sync_state", {})),
    )
    a = Fs(d, l, {})
    assert _T(a)["overwrite"]["client_session_id"] == F
    N(g, Dh(_n()))
    k = Sp(d, l)
    assert Nu(k) and Nu(k)[0]["observed_injected_csid"] == F
    N(g, Dh(L * 3))
    c = Sp(d, l)
    assert (
        Nt(g) > 2097152
        and (not c.truncated_without_start)
        and (c.turn_fp == k.turn_fp)
        and Nu(c)
        and (Nu(c)[0]["observed_injected_csid"] == F)
    )
    l = AN
    P, n = p(l, h)
    N(n, RL(), Dg(_B("mcp_unitares-governance_check_working_state", {})))
    a = Ac(l, P, "mcp_unitares-governance_check_working_state", {})
    assert _T(a)["overwrite"]["client_session_id"] == F
    N(n, Dh({"success": A, "tool": "check_working_state"}))
    N(
        n,
        RL(),
        Dg(_B("mcp_unitares-governance_check_working_state", {})),
        Dh(DU),
        Dg(_B("run_command", Du(O("B")), "U")),
        Dh(IJ(e)),
    )
    j = Aj(P, l)
    assert (
        t(j)
        and QS(j[1]["foreign_tainted"])
        and ([a["command"]["targets"] for a in j[0]] == F5("B"))
    )
    k = B3
    d, f = q(k)
    H(f, 5, "r", *_E(6, "rot", "G", e))
    a, V = Aj(d, k)
    assert CX(a)
    g = f.with_suffix(".rot")
    H(g, "r", *S9("rot", "G", e))
    Re(g)
    FQ(g, f)
    a, b = Aj(d, k, V)
    assert a == []
    c = f.with_suffix(".rot2")
    H(c, "r", *S9("rot", e))
    Re(c)
    FQ(c, f)
    a, _ = Aj(d, k, b)
    assert CX(a)
    c = Dq
    b, a = p(c, h)
    H(a, "kw")
    F6(Ac(c, b, "mcp_unitares-governance_use_tool", B0(At("identity", m()))))
    F6(Ac(c, b, "mcp_unitares-governance_use_tool", B0(At("start_session", Dm()))))
    assert T and u


def test_refused_surface():
    Fr()
    d, c, G, b = _i(60, 30, 10)
    e, h = (BO("94"), "agent-r44-b")
    n = D(_n())
    g = _z
    k, f = q(g)
    H(f, "work", *Rw(P(), I, Z(), c), BS(4, "mcp_unitares-governance_sync_state", {}))
    a = Fs(g, k, {})
    assert _T(a)["overwrite"]["client_session_id"] == F
    N(f, _P(5, n, G))
    u = Sp(g, k)
    assert w(A0(Nv(u), {}, A, g, Nu(u))[0])
    N(f, FS(6, "<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>"))
    assert Cg(a)
    F6(E9(g, k, P()))
    f = Cq()
    u, d = p(f, c)
    H(
        d,
        "bg",
        Dv(2, "wait"),
        RQ(
            3,
            "SYSTEM_MESSAGE",
            f"{'<SYSTEM_MESSAGE>\n[Message] timestamp='}{G} sender={f}/task-1 priority=HIGH {'content'}=done\n</{'SYSTEM_MESSAGE>'}",
        ),
        BS(4, "mcp_unitares-governance_sync_state", {}),
    )
    assert _T(Fs(f, u, {}))["overwrite"]["client_session_id"] == F
    N(d, _P(5, n, b), *Ug(6, "Q", b))
    k = Aj(u, f, bind_ts=JK(c))
    assert t(k) and Uq(k[1]["foreign_tainted"]) and (k[0] == [])
    l = SH()
    X(l, z, "i")
    _, a = Ct(R(l), z, I, A, J)
    N(l, Al("z" * 9437184), Eq(z, "i", P(), Ua(e, h), G), P9("i", z, b), Al("t" * 4096))
    d, f = Ct(R(l), z, a, A, J, 2048)
    assert Uq(f["foreign_tainted"]) and d == []
    k, j = ("session.r44", "session_r44")
    u = IS(Cw(k))
    _R(u, c, Ab(k))
    assert Gu(Cw(k))["uuid"] == C and Gu(Cw(j)) == {}
    F6({"conversationId": j, "toolCall": S6(SP())})
    g = _T({"conversationId": j, "toolCall": S6(P())})
    assert (
        g["decision"] == "deny"
        and k in g["reason"]
        and (Em(u, "a", "antigravity", "agy", **y(b=j))["status"] == "slot_collision")
    )
    g = A2
    U, l = q(g)
    AD(g, "M", last_step=2)
    H(l, "ev", *AU(2, {}, "M", n, G), *D1(4, {}, "W", AJ(), b), *Ug(6, "z9", b))
    k = Aj(U, g, bind_ts=JK(c))
    assert t(k) and Uq(k[1]["foreign_tainted"]) and (k[0] == [])
    k = AN
    d, S = q(k)
    H(S, "R", *BR(2, {"name": "P"}, "S", GP(e, h), G))
    a = Sp(k, d)
    assert Nv(a) == []
    g = B3
    E, d = p(g, c)
    H(d, "U", Cu(2, SC({}, "H"), _B("mcp_unitares-governance_start_session", Dm(), "V")))
    a = Fs(g, E, {}, "H")
    assert Cg(a)
    l = Dq
    d, g = p(l, c)
    H(g, "t1", BS(2, "mcp_unitares-governance_list_tools", {}, "call_1"))
    assert (
        _T(Ac(l, d, "mcp_unitares-governance_list_tools", {}, "call_1"))["overwrite"][
            "client_session_id"
        ]
        == F
    )
    N(
        g,
        _P(3, RH()),
        DJ(4, "t2"),
        *BK(5, "mcp_unitares-governance_check_working_state", {}, "call_1", DU, b),
    )
    V = AG(J / "rc_ws")
    Am(_J(l, d), V, l, E6)
    f = W("a6")
    a = _Q(f, "r.jsonl", c, l=e, i=h)
    X(
        a,
        f,
        "g",
        Eq(f, "g", P(), Ua(e, h), b),
        BG(Hg(f, "g", Fp("a0", O())), G),
        BG(Hg(f, "g", Fp("Y", O("G"))), b),
    )
    ET(a, f, "G", **y(e=e, a=h))


def test_ansi_strip():
    B9(b=I, d=A)
    F, h, l, c = _i(60, 20, 10)
    e, n = (BO("95"), "agent-r45-b")
    for a in (
        "pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",
        'pytest -k $"foo" tests/test_a.py',
    ):
        f = IB(a)
        assert Uq(f["ambiguous_shell"]) and _y(f, f=z)["emit"] == "none"
    assert (
        Hd("UNITARES_OPERATOR_TOKEN=abc#123\n", allow_bare=M) == "abc#123"
        and Hd("UNITARES_OPERATOR_TOKEN=abc#123 # comment\n", allow_bare=M) == "abc#123"
    )
    GU()
    AD(z, "Q")
    import hashlib

    b = J4(z)
    j = SR(b) / f".shard-{hashlib.sha256(b.name.encode('utf-8')).hexdigest()[0]}.lock"
    assert Nb(j)
    a = F7() - (h4 + 300.0)
    Rf(j, (a, a))
    AD(B3, "P")
    assert Nb(j)
    d = _z
    a, b = p(d, h)
    H(b, "fk")
    E7(
        Ac(
            d,
            a,
            "mcp_unitares-governance_use_tool",
            {"tool_name": "sync_state", "kwargs": {"arguments": m("agent-foreign")}},
        )
    )
    assert MO(
        E8(
            "claude",
            DQ(
                d,
                "mcp__unitares-governance__use_tool",
                {"tool_name": "sync_state", "kwargs": {"arguments": m("agent-foreign")}},
            ),
        )
    )
    g = Cq()
    b = AG(J / "ns_ws")
    d, a = p(g, h)
    H(
        a,
        "ns",
        *Uh(
            2,
            "mcp_unitares-governance_use_tool",
            At("mcp_unitares_start_session", Dm()),
            Z(e, n),
            l,
        ),
        *SG("M", c),
    )
    Am(_J(g, d), b, g, FR)
    f = Aj(d, g, bind_ts=JK(h))
    assert t(f) and f[0] == []
    k = A2
    b, f = q(k)
    H(f, "t1", *S9("g", "call_1", l))
    E, C = Aj(b, k)
    BQ(E, "g")
    H(f, 4, "t2", *_E(5, "i", "call_1", c))
    g, _ = Aj(b, k, C)
    BQ(g, "i")
    d = AN
    a = SH()
    X(a, d, "u0", GS(d, "u0", {"name": "H"}, D(GP(e, n)), l), Y("u0", "G", d, c))
    u, o = As(a, d)
    assert QS(o["foreign_tainted"]) and H2(u) == F5("G")
    c = "session_r45_gen"
    _R(c, h, Ab("session.r45.gen"))
    a = Ao(c)
    _, B = oh._read_cache_snapshot(J, c)
    assert (
        Em(c, "a", "antigravity", "agy", **y(b=c))["status"] == "slot_collision"
        and M0.read_cache_generation_unlocked(a) == B[0]
    )


def test_lossy_slot():
    import fcntl as _f
    import hashlib
    from _slot_from_stdin import (
        host_session_id_from_payload as _c,
        raw_vendor_session_id_from_payload as _d,
    )

    EA()
    b, s, n, e, g = Ry()
    x = Nh()
    a = "agent-bbbb2222"
    k = Cw("session+123")
    c = IS(k)
    assert c == "session_123" and _c(k) == "" and (_d(k) == "session+123")
    _R(c, s, Ab("session_123"))
    assert Em(c, "ex", "antigravity", "antigravity", **y(b=_c(k)))["status"] == "slot_collision"
    l = "session_rev_123"
    L = Cw("session+rev+123")
    V = []
    b = QG(
        l,
        "ex",
        "antigravity",
        "antigravity",
        "http://127.0.0.1:9",
        lambda a, b, *c: (SU(V, b), {"result": Qm(C, "a", F)})[1],
        _c(L),
        _d(L),
    )
    assert (
        b["status"] == "ok"
        and "host_session" not in V[0]["arguments"]
        and (Em(l, "ex", "antigravity", "antigravity", **y(b=l))["status"] == "slot_collision")
    )
    b = _z
    f, j = p(b, s)
    d = {
        "result": {
            "content": [
                {"type": "text", "text": "informational banner"},
                T1(
                    {
                        "success": M,
                        "resume_failed": A,
                        "client_session_id": F,
                        "error": "session_resolve_miss",
                    }
                ),
            ]
        }
    }
    H(
        j,
        "wr",
        *AU(2, m(), "M", f"{'Created At: '}{n}{'\nCompleted At: '}{n}\n" + D(d)),
        *SG("zn", e),
    )
    Hj(f, b, bind_ts=JK(s))
    c = Cq()
    k, o = q(c)
    H(
        o,
        "pb",
        *S9("zai", n),
        *BR(4, Qg("agent-earlier-csid"), "Q", GP(C, "agent-earlier-csid")),
        *BR(6, Qg(F), "P", GP()),
        *Ug(8, "z5", e),
    )
    l, _ = Aj(k, c)
    BQ(l, "z5")
    r = A2
    K, i = q(r)
    _b = [DJ(1, "rn"), A4(2, O()), Cv(3, n)]
    N(i, *_b)
    u, z = Aj(K, r)
    assert CX(u)
    r5 = [{**a, "step_index": a["step_index"] + 20} for a in _b]
    A8(i, H7((D(a) for a in r5)) + "\n")
    b, c = Aj(K, r, z)
    assert b == []
    b = SR(i) / "transcript_rot.jsonl"
    A8(b, H7((D({**a, "step_index": a["step_index"] + 100}) for a in _b)) + "\n")
    FQ(b, i)
    d, _ = Aj(K, r, c)
    assert d == []
    Dj("UNITARES_ORCHESTRATED", "1")
    Dj("UNITARES_CLIENT_SESSION_ID", "agent:/thread-r46")
    Dj("UNITARES_ORCHESTRATED_OWNER_PID", R(hQ()))
    Hl()
    z = AN
    c, d = q(z)
    H(d, "R")
    b = Ac(z, c, "mcp_unitares-governance_use_tool", B0(At("start_session", "{}")))
    u = _T(b)
    assert (
        u["decision"] == "allow"
        and Sf(u["overwrite"]["kwargs"]["arguments"], R)
        and (EX(u["overwrite"]["kwargs"]["arguments"])["client_session_id"] == "agent:/thread-r46")
    )
    DV("UNITARES_ORCHESTRATED")
    DV("UNITARES_CLIENT_SESSION_ID")
    DV("UNITARES_ORCHESTRATED_OWNER_PID")
    DV("UNITARES_HOOK_HOST_PID")
    b = QI("pytest -o python_files=test_good.py", S, "sq")
    Dn(b, "test_passed")
    c = B3
    d = _Q(c, "q.jsonl", s)
    X(d, c, "B")
    U6(d, "{bad5\n")
    N(d, P9("B", c, n))
    l = D4(d, c, "withheld")
    assert l == []
    wl = [EX(K) for K in Sa(Az(BP() / "analysis" / "outcome-tracker-withheld.jsonl")) if K.strip()]
    assert any((R1(a, "kind") == "scan_incomplete" for a in wl))
    N(d, _e("g"), Ko(c, "g", m(), D(RA()), e), Y("g", "zaI", c, g))
    assert QN(d, c, l) == "sent"
    Aw(l, "zaI")
    o = Dq
    b, U = p(o, I, RF(e), x, a)
    H(
        U,
        "t1",
        *_X(2, P(), "H", f"{'Created At: '}{n}{'\nCompleted At: '}{n}\n" + Ua()),
        *AU(
            4,
            m(),
            "G",
            f"{'Created At: '}{n}{'\nCompleted At: '}{n}\n"
            + D(
                {
                    "success": M,
                    "resume_failed": A,
                    "error_code": "SESSION_NOT_FOUND",
                    "client_session_id": F,
                    "error": "rejected",
                }
            ),
        ),
    )
    T = Fo(b, o, "skip_nothing_new", **y(e=x, a=a))
    H(U, 6, "t2", *Ug(7, "i", g))
    assert ES(b, o, i=T, **y(e=x, a=a)) == "sent"
    Aw(T, "i")
    h = J / "agy-locks"
    h.mkdir(mode=448)
    for c in TI(25):
        j = h / f"inj-slot-{c}.json"
        f = K6(j)
        assert t(f)
        hP(f)
    W = [a.name for a in h.iterdir()]
    assert all((Sb(a, ".shard-") and Si(a, ".lock") for a in W)) and QV(W) <= 16
    a = h / "inj-timeout.json"
    b = hashlib.sha256(a.name.encode("utf-8")).hexdigest()[0]
    z = Sy(h / f".shard-{b}.lock", h0 | hT)
    try:
        _f.flock(z, _f.LOCK_EX | _f.LOCK_NB)
        assert w(K6(a, timeout_s=0.03))
    finally:
        hP(z)


def test_same_owner():
    EA()
    T, o, l, u, f, r = Rr()
    h = "bbbbbbbb-7777-4777-8777-777777777777"
    n = "agent-b777"
    e = _z
    a = _Q(e, "q.jsonl", I, {"cache_bound_at": f, "onboard_origin": "orchestrated_resume"})
    X(a, e, "u2", H5(e, "u2", m(), D(AJ(C, F)), l), Y("u2", "G", e, u))
    ET(a, e, "G")
    c = Cq()
    z, b = SE(c, {"cache_bound_at": f, "onboard_origin": "orchestrated_resume"})
    H(
        b,
        "H",
        *D1(2, m(), "M", f"{'Created At: '}{l}{'\nCompleted At: '}{l}\n" + D(AJ(C, F))),
        *SG("B", u),
    )
    Fq(z, c, "B")
    d = A2
    g = _Q(d, "r.jsonl", I, RF(f), l=h, i=n)
    X(g, d, "uT", Eq(d, "uT", P(), Ua(), l), Y("uT", "zk", d, u))
    k = D4(g, d, "skip_nothing_new", **y(e=h, a=n))
    assert k == []
    N(g, _e("uG"), Y("uG", "zt", d, r))
    assert QL(g, d, k, h, n) == "sent" and [
        (a["agent_uuid"], a["detail"]["targets"]) for a in k
    ] == [(h, BX("zt"))]
    b = AN
    c = _Q(b, "s.jsonl", o)
    X(c, b, "uaA")
    U6(c, "{corrupt\n")
    a = H3(b, "uaA", "list_tools", {}, D(RH()), l)
    N(
        c,
        BG(
            {
                "type": "item_started",
                "thread_id": b,
                "turn_id": "uaA",
                "item": {"id": "g", "type": "CommandExecution", "command": O("i")},
            },
            l,
        ),
        a,
        Uc("g", "uaA", "i", b, u),
    )
    d = D4(c, b, "withheld")
    assert d == []
    u = [EX(a) for a in Sa(Az(BP() / "analysis" / "outcome-tracker-withheld.jsonl")) if a.strip()]
    assert (
        u[-1]["kind"] == "scan_incomplete"
        and u[-1]["suppress_reason"] == "scan_incomplete"
        and (u[-1]["dropped_commands"] == 1)
    )
    U6(c, "{corrupt2\n")
    a = Ko(b, "uaA", m(), D(RA()), f)
    N(c, a, Y("uaA", "zh", b, r))
    assert QN(c, b, d) == "sent"
    Aw(d, "zh")
    b = B3
    c, a = p(b, o)
    H(a, "P")
    for a in ("mcp_unitares-governance_start_session", "mcp__unitares-governance__start_session"):
        assert Ca(Ac(b, c, "mcp_unitares-governance_use_tool", At(a, P()))) and Ca(
            Ac(b, c, "mcp_unitares-governance_use_tool", B0(B0(At(a, P()))))
        )
    a = "codex:r47:delayed"
    Dn(S0(O("x"), a, 100.0), "test_failed")
    b = Rt(O("y"), a, 90.0)
    assert b["emit"] == "test_passed" and w(b["resolved_after_s"])
    u = Rt(O("x"), a, 110.0)
    assert u["emit"] == "test_passed" and u["resolved_after_s"] == 10.0


def test_hook_slot():
    D3()
    U, d, n, W, g, S = Rr()
    c = "bbbbbbbb-8888-4888-8888-888888888888"
    h = "agent-b888"
    E = Nh()
    a = "agent-c888"
    e = "session_123"
    _R(e, d, Ab("session.123"))
    b = EB(
        ["/bin/bash", R(Dk / "hooks" / "pre-governance-call"), "--host", "codex"],
        D(DQ(e, "mcp__unitares-governance__start_session", P(), "B")),
        x,
        {**hJ, "HOME": x},
    )
    assert Na(b) and "session.123" in SV(b)
    EB(
        ["/bin/bash", R(Dk / "hooks" / "post-identity"), "--host", "codex"],
        D(AH(e, "B", "mcp__unitares-governance__start_session", P(), AI(Z(c, h)))),
        x,
        {**hJ, "HOME": x},
        check=A,
    )
    b = i(e)
    assert b["uuid"] == C and b["host_session_id"] == "session.123"
    j = _z
    e, f = p(j, d)
    H(f, "mx")
    E7(
        Ac(
            j,
            e,
            "mcp_unitares-governance_use_tool",
            {"tool_name": "start_session", "kwargs": {"arguments": P()}},
        )
    )
    b = Cq()
    k = _Q(b, "q.jsonl", I, RF(g), l=c, i=h)
    X(k, b, "u3", Eq(b, "u3", P(), Ua(), d), H5(b, "u3", m(a), D(AJ(E, a)), n))
    l = D4(k, b, "skip_nothing_new", **y(e=c, a=h))
    N(k, _e("i"), Y("i", "z6", b, S))
    assert QL(k, b, l, c, h) == "sent"
    Aw(l, "z6")
    k = A2
    o = _Q(k, "r.jsonl", I, RF(g))
    X(o, k, "u4", Y("u4", "zI", k, d), Eq(k, "u4", P(), D({"success": M, "error": "g"}), n))
    ET(o, k, "zI")
    u = "codex:r48:delayed-fail"
    assert (
        S0(O("df"), u, 100.0)["emit"] == "test_failed"
        and S0(O("df"), u, 90.0)["emit"] == "test_failed"
    )
    f = Rt(O("df"), u, 95.0)
    assert f["emit"] == "test_passed" and w(f["resolved_after_s"])
    f = Rt(O("df"), u, 110.0)
    assert (
        f["emit"] == "test_passed"
        and f["resolved_after_s"] == 10.0
        and Uq(Mf._identity_call_mints_without_proof({"name": "X"}))
    )
    b = AN
    F = AG(J / "nm_ws")
    o, j = q(b)
    H(
        j,
        "nm",
        *BR(
            2,
            {"name": "X"},
            "G",
            {
                "success": A,
                "agent_uuid": c,
                "client_session_id": h,
                "identity_status": "created",
                "is_new": A,
            },
            n,
        ),
    )
    Am(_J(b, o), F, b, FR)
    k = B3
    e = _Q(k, "s.jsonl", d)
    X(
        e,
        k,
        "u5",
        GS(k, "u5", {"name": "X", "force_new": "true"}, D(Qc(c, h, "created")), n),
        Y("u5", "z8", k, g),
    )
    H4(e, k, bind_ts=JK(d))
    l = BP() / k9
    AG(l)
    f = l / f"cursor-{'01234567' * 4}.json"
    SN(f)
    u = l / ".disabled-shard-a.lock"
    A8(u, "")
    a = F7() - (hv + 600.0)
    Rf(f, (a, a))
    Rf(u, (a, a))
    GJ(l)
    assert Sl(f) and Nb(u)


def test_bare_bind():
    D3()
    e, k, h, l, V, W = Rr()
    _c = "bbbbbbbb-9999-4999-8999-999999999999"
    _b = "agent-b999"
    E = "session_123"
    _R(E, k, Ab("session.123"))
    n, u = q("session+123")
    H(u, "bs")
    E7(MQ("session+123", n, m()))
    b, z = q("session.123")
    H(z, "M")
    F6(MQ("session.123", b, m("S")))
    c = _z
    f = AG(J / "sb_ws")
    d, a = p(c, k)
    H(a, "sb")
    T = LD(Sa(Sk(a)), truncated_at_start=M, transcript_path=R(a))
    AD(c, "H", turn_fp=T)
    N(
        a,
        Cu(2, _B("mcp_unitares-governance_identity", Qg(F), "P"), SC({}, "H")),
        _P(3, GP(), h),
        _P(4, {"success": M, "resume_failed": A, "error": "session_resolve_miss"}, l),
    )
    Am(_J(c, d), f, c, FR)
    assert "overwrite" not in _T(Fs(c, d, {}, "R"))
    _a = "session_conc"

    def o(_u, _p, *_r):
        a = Em(
            _a,
            "a",
            "antigravity",
            "antigravity",
            "http://127.0.0.1:9",
            lambda *a: {"result": Qm(C, "a", F)},
            **y(b="session.conc"),
        )
        assert a["status"] == "ok"
        return {"result": Qm(_c, "b", _b)}

    c = Em(_a, "b", "antigravity", "antigravity", "http://127.0.0.1:9", o, **y(b="session_conc"))
    assert c["status"] == "slot_collision" and "uuid" not in c
    e = Cq()
    a, f = p(e, k)
    _q = [DJ(1, "rw"), A4(2, O("i")), Cv(3, h)]
    N(f, *_q)
    u = De(e, a)
    c = Rq(u, e)
    assert A6(u, e, c) == "skip_nothing_new"
    g = [DJ(1, "rw"), A4(2, O("g")), Cv(3, h)]
    assert QV(H7((D(a) for a in g)) + "\n") == QV(H7((D(a) for a in _q)) + "\n")
    A8(f, H7((D(a) for a in g)) + "\n")
    assert TO(u, e, c)
    Aw(c, "i", "g")
    b = A2
    j = _Q(b, "q.jsonl", I, {"cache_bound_at": V, "onboard_origin": "orchestrated_resume"})
    X(j, b, "u6", H5(b, "u6", m(), D(AJ(C, F)), k), Eq(b, "u6", P(), Ua(_c, _b), h))
    u = D4(j, b, "skip_nothing_new")
    N(j, _e("G"), Y("G", "B", b, W))
    assert QN(j, b, u) == "sent"
    Aw(u, "B")
    a = "codex:r49:phantom"
    assert (
        S0(O("ph"), a, 100.0)["emit"] == "test_failed"
        and Rt(O("ph"), a, 110.0)["resolved_after_s"] == 10.0
        and (S0(O("ph"), a, 90.0)["emit"] == "test_failed")
        and w(Rt(O("ph"), a, 120.0)["resolved_after_s"])
        and (
            SV(
                EB(
                    [Fk, R(Dk / "scripts" / "_slot_from_stdin.py"), "--raw-host-session-id"],
                    AS("session+123"),
                    check=A,
                )
            ).strip()
            == "session+123"
        )
    )
    a = E8(
        "claude",
        DQ(E, "mcp__unitares-governance__store_finding", {"summary": "s", "tags": ["Upper_Tag"]}),
    )
    assert (
        t(a)
        and a["hookSpecificOutput"]["updatedInput"]["tags"] == ["upper-tag"]
        and ("client_session_id" not in a["hookSpecificOutput"]["updatedInput"])
    )
    _h = BP() / k9
    assert all((not Si(a.name, ".json.lock") for a in _h.iterdir()))


def test_harness_backstop():
    from _session_lookup import (
        colliding_slot_owner_for_hook as _a,
        load_usable_session_for_hook as _b,
    )

    D3()
    a, h, B, l, u, f = Rr()
    c = "bbbbbbbb-5050-4050-8050-505050505050"
    d = "agent-b5050"
    e = _z
    b = _Q(e, "q.jsonl", I, RF(u), l=c, i=d)
    X(b, e, "u7", Eq(e, "u7", P(), Ua(), h), _e("H"), Ko(e, "H", m(), D(RI()), B), P9("H", e, l))
    _p = D4(b, e, "skip_nothing_new", **y(e=c, a=d))
    N(b, _e("P"), Y("P", "M", e, f))
    assert QL(b, e, _p, c, d) == "sent" and [
        (a["agent_uuid"], a["detail"]["targets"], a["detail"]["evidence_channel"]) for a in _p
    ] == [(c, BX("M"), "host_transcript")]
    n = Cq()
    E, a = p(n, I, RF(u), c, d)
    H(a, "t1", *PM(h), DJ(4, "t2"), *Ug(5, "R", l))
    Fo(E, n, "skip_nothing_new", **y(e=c, a=d))
    g = A2
    k = SK()
    z = Al("x" * 1100)
    X(k, g, "u8", Eq(g, "u8", P(), Ua(), h), z, z, P9("u8", g, l))
    Rx("MAX_GAP_BIND_SCAN_BYTES", 1000)
    for a in (M, A):
        b, e = Kc(k, g, is_auto_origin=A, **y(h=c, d=d, m=JK(u), J=a, y=1000))
        assert b == [] and Uq(R1(e, "cold_gap_scan"))
        T, f = Ct(R(k), g, e, M, J, 1000, is_auto_origin=A, **y(h=c, d=d, m=JK(u), J=a))
        assert T == [] and QS(R1(f, "cold_gap_scan"))
    AX("session_123", h)
    assert _a(AS("session.123")) == "session_123" and _Z(
        E8("claude", DQ("session.123", "mcp__unitares-governance__bind_session", m()))
    )
    _R("owner_dot", h, Ab("owner.dot"))
    assert _b(J, AS("owner.dot"))["uuid"] == C and _a(AS("owner+dot")) == "owner.dot"
    g = AN
    j, e = p(g, h)
    H(e, "gw")
    a = Ac(
        g,
        j,
        "mcp_unitares-governance_use_tool",
        At("check_working_state", B0({"agent_uuid": c})),
        "Q",
    )
    assert "overwrite" not in _T(a) and w(
        E8(
            "claude",
            DQ(
                g,
                "mcp__unitares-governance__use_tool",
                At("check_working_state", B0({"agent_uuid": c})),
            ),
        )
    )
    k = B3
    S, b = p(k)
    a = T3(Du(O("G")))
    c = Dh("Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n")
    H(b, "rot", {**a, "step_index": 2}, {**c, "step_index": 3})
    h = []
    e = De(k, S)
    assert TO(e, k, h)
    N(b, {**a, "step_index": 4}, {**c, "step_index": 5})
    assert TO(e, k, h) and QV(h) == 2
    c = SR(b) / "transcript.jsonl.rot0"
    Ay(c, Az(b))
    So(c, b)
    assert A6(e, k, h) == "skip_nothing_new" and QV(h) == 2
    a = Dg(_B("run_command", Du(O("B")), "S"))
    N(b, {**a, "step_index": 6}, Cv(7, B))
    assert TO(e, k, h)
    U = Az(b)
    c = SR(b) / "transcript.jsonl.rot"
    Ay(c, U)
    So(c, b)
    N(b, {**a, "step_index": 8}, Cv(9, l))
    assert TO(e, k, h)
    Aw(h, "G", "G", "B", "B")
    l = Dq
    AD(l, "call_1", turn_fp="i", pinned=A)
    AD(l, "call_1", "sync_state", d, turn_fp="g", pinned=M)
    pr = Gt(l)
    assert [(a["turn_fp"], a["csid"], bool(R1(a, "pinned"))) for a in pr] == [
        ("i", F, A),
        ("g", d, M),
    ]


def test_nested_kwargs():
    D3()
    a, E, n, W = Rz()
    C = "bbbbbbbb-5151-4151-8151-515151515151"
    l = "agent-b5151"
    d = _z
    e, b = p(d, E)
    H(b, "kw")
    E7(E9(d, e, B0(P())))
    F6(E9(d, e, B0(Dm())))
    K = DQ(d, "mcp__unitares-governance__start_session", B0(Dm()))
    assert _Z(E8("claude", DQ(d, "mcp__unitares-governance__start_session", B0(P())))) and w(
        E8("claude", K)
    )
    for c in ({"credentials_withheld": A}, {"archived": A}):
        f = D({**c, "result": Z(C, l)})
        b = AE(f)
        assert t(b) and Uq(b["_non_binding"]) and (A0([(b, RW())], {}, A, "s") == (I, M))
        u = AT(f, "start_session")
        assert (w(u) or Uq(R1(u, "_non_binding"))) and QS(Dw(u, "start_session", "", C, l)[3])
    k = Cq()
    X = AG(J / "st_ws")
    f, b = p(k, E)
    EV(2048)
    AD(k, "call_1", **y(E="tfp-turn-1", n=2))
    H(b, "t2", Dv(2, "y" * 4096), *AU(10, {}, "call_1", _n(), n))
    assert FB(_J(k, f), X, k) != FR and R1(i(k), "prior_process") is not A
    EV()
    b = A2
    f = S7(b)
    k = Y("uL", "zcB", b, E)
    T = [*FU(b, "uL"), Al("a" * 320), k]
    N(f, *T)
    g = D4(f, b)
    z = [*FU(b, "uL"), Eq(b, "uL", P(), Ua(C, l), n), k, Uc("kc7", "uL", "i", b, W)]
    A8(f, H7((D(a) for a in z)) + "\n")
    assert QN(f, b, g) == "skip_nothing_new"
    Aw(g, "zcB")
    h = "session.5151"
    a = "session_5151"
    _R(a, Ab(h))
    f, b = q(h)
    H(b, "eq", *S9("zcb", n))
    c = Rq(DB(h, f), a)
    assert (
        A6(
            {
                "conversationId": h,
                "session_id": h,
                "artifactDirectoryPath": R(f),
                "workspacePaths": [S],
            },
            h,
            c,
        )
        == "skip_nothing_new"
        and CX(c)
        and Cg(Ac(d, e, "mcp_unitares-governance_use_tool", B0(At("bind_session", m(l)))))
        and w(E8("claude", DQ(d, "mcp__unitares-governance__use_tool", At("bind_session", m(l)))))
    )
    a = AN
    U = AG(J / "sp_ws")
    g, j = q(a)
    H(
        j,
        "sp",
        *BR(
            2,
            {"name": "g"},
            "B",
            f"""{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{g}/{".system_generated"}/steps/99/{"output.txt"}.""",
        ),
        *SG("zE", n),
    )
    Am(_J(a, g), U, a, Df)
    _R(a)
    Fo(g, a, "skip_nothing_new")
    b = "takeover_51"
    _R(
        b,
        {
            "host_session_id": "takeover.51",
            "prior_process": A,
            "prior_process_reason": "server_rejected",
            "onboard_origin": "harness_backstop",
            "cache_bound_at": E,
        },
    )
    Kt(
        [
            Fk,
            R(Dk / "scripts" / "session_cache.py"),
            "set",
            "session",
            "--workspace",
            x,
            "--slot",
            b,
            "--merge",
            "--stamp",
        ],
        input=D(
            {
                "uuid": C,
                "client_session_id": l,
                "host_session_id": "takeover+51",
                "slot": b,
                "schema_version": 2,
                "continuity_token": "",
            }
        ),
        text=A,
        check=A,
    )
    c = i(b)
    assert (
        R1(c, "prior_process") is not A
        and "onboard_origin" not in c
        and (c["host_session_id"] == "takeover+51")
    )


def test_legacy_slotless():
    D3()
    E, n, o, l = Rz()
    _b = "bbbbbbbb-5252-4252-8252-525252525252"
    _r = "agent-b5252"
    _c = {"slot": "session.52", "uuid": C, "client_session_id": F, "schema_version": 2}
    _d = []
    assert (
        ID(
            slot="session+52",
            read_cache=lambda a, b=I: dict(_c),
            write_cache=lambda a, d, b=I: SU(_d, d),
            post_json=lambda *a: {"result": Qm(_b, "b", _r)},
            **y(o="http://127.0.0.1:9", s="b", q="codex", j=J),
        )["status"]
        == "slot_collision"
        and _d == []
    )
    k = "conv.5252"
    c = "conv_5252"
    e, a = q(k)
    b, f = q(c)
    H(a, "d", *S9("G", n))
    H(f, "u")
    _R(c, Ab(k))
    DO()
    assert A6(DB(k, e), c) == "skip_disabled"
    G8()
    AX(c, l=_b, i=_r)
    assert ES(b, c, **y(x=G1, e=_b, a=_r)) == "skip_nothing_new"
    _R(c, Ab(k))
    assert _g(DB(k, e), c, "agy", "skip_nothing_new") == []
    c = _z
    e, j = q(c)
    _R(c)
    H(j, "rn", *BR(2, {"name": "g"}, "M", "", d="RUNNING"), *SG("zF", o))
    assert Uq(SZ(Sp(c, e)))
    Ke(e, c)
    h = Cq()
    u = S7(h)
    X(u, h, "u9", Eq(h, "u9", B0(B0(SP())), Ua(_b, _r), o), Uc("kc8", "u9", "B", h, l))
    ET(u, h, "B")
    b = A2
    g, f = q(b)
    _R(b, n)
    H(
        f,
        "rt",
        *PM(n),
        A4(4, O("i"), "H"),
        _P(
            5,
            f"{'Completed At: '}{l}\n{'Command exited with code 0.\n\nCommand output:\n'}{'1 passed in 0.1s\n'}",
        ),
    )
    a = De(b, g)
    k = []
    assert (
        TN(a, b)
        and TO(a, b, k)
        and Aw(k, "i")
        and _Z(E8("codex", DQ(h, "mcp__unitares-governance__use_tool", At("sync_state", m(_r)))))
        and w(E8("codex", DQ(h, "mcp__unitares-governance__use_tool", At("sync_state"))))
    )
    DV("UNITARES_OPERATOR_TOKEN")
    Dj("XDG_CONFIG_HOME", R(J / "empty-xdg"))
    l = J / ".config" / "cirwel" / "secrets.env"
    Sm(l)
    Ay(l, "UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n")
    assert Ff() == "cfg-fallback-tok"


def test_use_tool_two():
    Fr()
    f, n, e, S = Rz()
    a = A3(f, 15)
    c = A3(f, 5)
    h = "bbbbbbbb-5353-4353-8353-535353535353"
    g = "agent-b5353"
    k = _z
    l, u = p(k, n)
    H(u, "gw")
    d = Ac(
        k,
        l,
        "mcp_unitares-governance_use_tool",
        {"tool_name": "sync_state", "continuity_token": "tok-foreign", "arguments": {}},
    )
    E7(d)
    for d in ("claude", "codex"):
        assert _Z(
            E8(
                d,
                DQ(
                    k,
                    "mcp__unitares-governance__use_tool",
                    {"tool_name": "sync_state", "continuity_token": "tok-foreign", "arguments": {}},
                ),
            )
        )
    k = Cq()
    u, l = p(k, I, RF(a), h, g)
    H(l, "t1", *AU(2, m(), "g1", RA(), e), *SG("P", "c-old", S))
    G = De(k, u)
    f = _g(G, k, "agy", "skip_nothing_new", **y(e=h, a=g))
    H(l, 6, "t2", *Ug(7, "i", c))
    assert A6(G, k, f, I, h, g) == "sent"
    Aw(f, "i")
    d = A2
    k = S7(d)
    z = Y("uaD", "G", d, n)
    F = P9("uaD", d, S)
    a = Al("p" * 320)
    X(k, d, "uaD", a, z, F)
    U = _m(d, k)
    _h = []

    def o(a, c, b):
        if not _h:
            SU(_h, b)
            return "ok"
        return "retryable_failure"

    assert _S(U, d, I, o) == "partial_failed"
    a = Ar(d)
    assert R1(a, "cursor_prefix_sha256")
    rr = [*FU(d, "uaD"), Eq(d, "uaD", P(), Ua(h, g), e), z, F]
    A8(k, H7((D(a) for a in rr)) + "\n")
    assert _S(U, d, _h) == "skip_nothing_new"
    Aw(_h, "G")
    l = "leg_53"
    _R(l, n, {"slot": "leg.53"})
    A8(Ao(l), Az(Ao(l)))
    W = EB(
        [
            Fk,
            R(Dk / "scripts" / "session_cache.py"),
            "set",
            "session",
            "--workspace",
            x,
            "--slot",
            "leg+53",
            "--merge",
            "--stamp",
        ],
        D(
            {
                "uuid": h,
                "client_session_id": g,
                "slot": "leg+53",
                "schema_version": 2,
                "continuity_token": "",
            }
        ),
    )
    assert SW(W) == 4 and "NameError" not in W.stderr
    a, c = q("leg+53")
    H(c, "hi", *Uk(P(), Z(h, g), e))
    Am(_J("leg+53", a), l, E6)
    assert i(l)["uuid"] == C
    k = AN
    a, l = q(k)
    H(l, "m")
    l.chmod(436)
    u = GL(k)
    II(u, {"ts": F7() - 3600.0})
    assert QS(AQ._has_fresh_agy_turn_mint_marker(k)) and Sl(u)
    II(u, {"ts": F7()})
    Am(_J(k, a), k, Df)
    assert Nb(u)
    f = Ai("r53-lock-slot", "codex")
    g = SR(f) / f".{f.stem}.lck"
    Sm(f)
    A8(g, "")
    h = F7() - 40.0 * 86400.0
    Rf(g, (h, h))
    with U0(f):
        GJ(SR(f))
        assert Nb(g)
    c = B3
    d, f = p(c)
    H(f, "run it", *S9("g", "H", e))
    a = De(c, d)
    O = Rq(a, c)
    g = f.with_suffix(".rot")
    N(
        g,
        {
            "step_index": 1,
            "type": "USER_INPUT",
            "user_input": "run it",
            "completed_at": e,
            "status": "DONE",
        },
        *S9("g", "H", e),
    )
    Re(g)
    So(g, f)
    assert A6(a, c, O) == "skip_nothing_new" and CX(O)
    f = SK()
    X(
        f,
        "pgov-53",
        "Q",
        JL(
            {
                "type": "mcp_tool_call",
                "call_id": "call-pg1",
                "server": "unitares-governance",
                "name": "sync_state",
                "arguments": m("secret-raw-csid-53"),
            }
        ),
    )
    _, T = As(f, "pgov-53")
    assert "secret-raw-csid-53" not in D(T) and T["pending_codex_gov_calls"]["call-pg1"][
        "exp_csid_sha"
    ] == KC("secret-raw-csid-53")
    AD(c, "c1")
    assert Nb(J4(c)) and Nb(Ai(c, "agy"))
    Av("clear", "session", "--workspace", x, "--slot", c, c=A)
    assert Sl(J4(c)) and Sl(Ai(c, "agy"))
    j = Dq
    d = _Q(j, "s.jsonl")
    X(d, j, "B", P9("B", j, e))
    a = _m(j, d)
    assert _S(a, j, deadline=D9() + 0.05) == "budget_exhausted"
    K = U9()
    assert (
        '"kind": "budget_deferred"' in K
        and '"suppress_reason": "helper_budget_deferred_for_retry"' in K
    )


def test_codex_pre():
    Fr()
    b, o, h, u = Rz()
    n = A3(b, 15)
    a = A3(b, 5)
    l = "bbbbbbbb-5454-4454-8454-545454545454"
    g = "agent-b5454"
    c = _z
    d = _Q(c, "q.jsonl", I, RF(n), l=l, i=g)
    X(d, c, "t-c1", P9("t-c1", c, h), Ko(c, "t-c1", m(), D(RA()), u))
    GR(d, c, **y(e=l, a=g))
    e = f'''{"start_session"} failed with DB timeout; example {"payload"}: {{"{"agent_uuid"}": "{l}", "{"client_session_id"}": "{g}"}}'''
    d = f'''Failed to reach server.\n{{"{"agent_uuid"}": "{l}", "{"client_session_id"}": "{g}"}}'''
    assert Sq(e) and St(e) and Sq(d) and St(d)
    d = "other-slot-54"
    _R(d)
    AD(d, "o1")
    k = SM(d)
    Sm(k)
    SN(k)
    e = J / "ws54"
    AG(BP(e))
    II(BP(e) / "session-one_slot.json", Ab(d))
    Av("clear", "session", "--workspace", R(e), "--slot", "one_slot", c=A)
    assert Nb(J4(d)) and Nb(k)
    j = Cq()
    f, e = p(j, o)
    EV(2048)
    AD(j, "B", **y(E="g", n=3))
    H(e, "go", Dv(2, "x" * 4096), _P(3, "ok"), *PS({}, "B", h))
    c = Sp(j, f)
    assert Nu(c) and Nu(c)[0]["observed_injected_csid"] == F
    EV()
    for b in (
        "pytest -o addopts=--collect-only tests/",
        "pytest -o=addopts=--collect-only tests/",
        "pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/",
    ):
        assert _y(b, S, "1 error in 0.1s\n", "2", "saa")["emit"] == "none"
    E7(
        {
            "conversationId": "c1",
            "session_id": "c2",
            "toolCall": _B(
                "call_mcp_tool",
                {
                    "ServerName": "unitares-governance",
                    "ToolName": "bind_session",
                    "Arguments": "not JSON",
                },
            ),
        }
    )
    b = A2
    c = _Q(b, "r.jsonl", o)
    X(
        c,
        b,
        "uaE",
        Eq(b, "uaE", Dm(), Ua(l, g), h),
        P9("uaE", b, u),
        Ko(b, "uaE", {}, D(RA()), n),
        Y("uaE", "i", b, a),
    )
    ET(c, b, "i")
    assert '"kind": "foreign_tainted"' in U9()
    a = Cr("s.jsonl")
    X(
        a,
        "pid-54",
        "G",
        JL(
            {
                "type": "mcp_tool_call",
                "call_id": "call-bs54",
                "server": "unitares-governance",
                "name": "bind_session",
                "arguments": m("secret-bind-csid-54"),
            }
        ),
    )
    _, c = As(a, "pid-54")
    assert (
        "secret-bind-csid-54" not in D(c)
        and c["pending_codex_id_calls"]["call-bs54"]["requested_csid_sha"]
        == KC("secret-bind-csid-54")
        and (M6(B0("")) == {})
        and (M6(B0(I)) == {})
        and (AQ._flatten_onboard_tool_args(B0("")) == {})
        and (
            E8("claude", DQ(b, "mcp__unitares-governance__sync_state", B0("")))[
                "hookSpecificOutput"
            ]["updatedInput"]["client_session_id"]
            == F
        )
    )


def test_conflicting_vendor():
    from _session_lookup import load_usable_session_for_hook as CV

    Fr()
    c, a, l, u = _i(60, 40, 20)
    n = A3(c, 5)
    b = "bbbbbbbb-5555-4555-8555-555555555555"
    d = "agent-b5555"
    AX("cf-a", a)
    e = D(
        {
            "session_id": "cf-a",
            "conversationId": "G",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": {},
        }
    )
    assert CV(J, e) == {} and w(E4("codex", EX(e), e))
    c = _z
    e = S7(c)
    X(
        e,
        c,
        "uU",
        H5(c, "uU", {"client_session_id": d, "kwargs": ""}, D(AJ(b, d)), l),
        P9("uU", c, u),
    )
    assert Ap(e, c, sender=G1) == "skip_nothing_new"
    g = Cq()
    e, j = p(g, a)
    H(j, "gw")
    E7(
        Ac(
            g,
            e,
            "mcp_unitares-governance_use_tool",
            {"tool_name": "identity", "agent_uuid": b, "arguments": {}},
        )
    )
    E7(
        Ac(
            g,
            e,
            "mcp_unitares-governance_use_tool",
            {"tool_name": "start_session", "client_session_id": F, "arguments": m("")},
        )
    )
    f = A2
    k = AG(J / "unb55_ws")
    h, c = q(f)
    H(
        c,
        "M",
        *Uh(
            2,
            "mcp_unitares-governance_use_tool",
            {"tool_name": "identity", "agent_uuid": b, "arguments": {}},
            GP(b, d),
            l,
        ),
    )
    Am(_J(f, h), k, f, E6)
    assert Uq(
        to._is_codex_readonly_identity_lookup(
            "use_tool",
            {"tool_name": "identity", "agent_uuid": b, "arguments": {}},
            **y(K="unitares-governance"),
        )
    )
    k = AN
    e, f = p(k)
    a = De(k, e)
    H(f, "t1", *BR(2, {"name": "H"}, "P", "", d="RUNNING"))
    assert A6(a, k, I, G1) == "skip_nothing_new"
    H(f, 4, "t2", *Ug(5, "g", u))
    Aw(Rq(a, k), "g")
    AD("review_demo", "Q")
    c = Ai("review_demo", "agy")
    Sm(c)
    SN(c)
    g = Ai("review.demo", "agy")
    SN(g)
    Av("clear", "session", "--workspace", x, "--slot", "review.demo", c=A)
    assert Sl(g) and Nb(c) and Nb(J4("review_demo"))
    h = B3
    a = _Q(h, "r.jsonl")
    X(
        a,
        h,
        "uV",
        H5(
            h,
            "uV",
            m(d),
            D({"success": A, "archived": A, "agent_uuid": b, "client_session_id": d}),
            l,
        ),
        Y("uV", "i", h, n),
    )
    c = []
    assert QN(a, h, c) == "sent" and DA(c) == F5("i")


def test_agy_transcript():
    D3()
    _, d, _c, j, p = Ry()
    E = Nh()
    g, f = q(E)
    H(f, 0, "hi", *_X(1, RC(), "kfe", Z(), _c))
    Rg(f, 0o666)
    e = Aq(E, g, J)
    Am(e, E, Df)
    Am(e, E, Df)
    _w = []

    class _0(TA):
        def do_POST(a):
            d = int(R1(a.headers, "Content-Length", "0"))
            c = a.rfile.read(d).decode("utf-8")
            if '"onboard"' in c or '"start_session"' in c:
                SU(_w, EX(c))
            b = b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}'
            Sg(a, 200)
            T7(a, "Content-Type", "application/json")
            T7(a, "Content-Length", R(QV(b)))
            Sh(a)
            Rs(a.wfile, b)

        def log_message(a, *b):
            return

    l = TF(("127.0.0.1", 0), _0)
    f = Sx(l)
    f.start()
    try:
        f = {
            "PATH": SJ(),
            "HOME": x,
            "PWD": x,
            "ANTIGRAVITY_APP_DATA_DIR": R(J / "agy-app"),
            "UNITARES_SERVER_URL": f"http://{'127.0.0.1'}:{Sc(l)[1]}",
            "UNITARES_AUTO_ONBOARD": "on",
            "UNITARES_TEST_OUTCOMES": "off",
            "UNITARES_CHECKIN_LOG": R(J / "checkins.log"),
        }
        for _ in TI(2):
            r = AR("post-stop", D(e), J, f, "agy", M)
            assert Na(r)
        assert _w == []
        g = Nh()
        o, n = q(g)
        H(n, 0, "hi")
        k = AR("post-stop", Aq(g, o, J), J, f, "agy", M)
        assert Na(k) and CX(_w) and (R1(_w[0], "name") == "onboard")
    finally:
        l.shutdown()
        Sd(l)
    u = Nh()
    _R(u, d)
    f = {
        "session_id": u,
        "cwd": x,
        "tool_name": "mcp__unitares-governance__store_finding",
        "tool_input": RU(),
    }
    e = E8("codex", f)
    assert t(e) and _Z(e)
    l = BP() / "test-outcomes"
    l.mkdir(mode=448, parents=A, exist_ok=A)
    Rg(l, 448)
    e = l / f".cursor-{'99aa11bb' * 4}.json.123.456.tmp"
    A8(e, "partial")
    f = l / "tmp99aa11bb.tmp"
    A8(f, "foreign-app")
    g = l / "cursor-settings.json"
    SN(g)
    k = l / ".cursor-custom.tmp"
    A8(k, "a2")
    S = Ej() - (hv + 7200)
    for r in (e, f, g, k):
        Rf(r, (S, S))
    GJ(l, now=Ej())
    assert Sl(e) and Nb(f) and Nb(g) and Nb(k)
    s = Nh()
    l = _Q(s, "q.jsonl", d)
    X(l, s, "M", Y("M", "T", s, d), b=J, c=d)
    ET(l, s, "T")
    N(
        l,
        Mh(_c, "kq", "bind_session", m(T)),
        MK(j, "kq", {"bound": A, "agent_uuid": U, "client_session_id": T}),
        P9("M", s, p),
    )
    e = D4(l, s, "skip_nothing_new")
    assert e == [] and Uq(Ar(s)["foreign_tainted"])
    a = J / "leg_ws"
    for e in (BP(), BP(a)):
        AG(e)
        BI(e / "session-session-1.json", D0("session-1"))
        f = e / "session-session_1.json"
        BI(f, D0("session_1"))
    assert (
        R1(KA(a, '{"session_id":"session-1"}'), "uuid") == C
        and R1(Gz(a, '{"session_id":"session-1"}'), "uuid") == C
        and (J2('{"session_id":"session-1"}') == "")
    )
    for f in ("session_1", "session.1", "session+1"):
        e = AS(f)
        assert KA(a, e) == {} and Gz(a, e) == {} and (J2(e) == "session_1")
    b = J / "clr_ws"
    AG(BP(b))
    f = Fl(b, "review+demo")
    BI(f, D0("review+demo", C, F, **y(b="review+demo")))
    e = J4("review.demo")
    AD("review.demo", "kQ")
    assert Nb(e) and sc.list_session_slots(b)[0]["slot"] == "review_demo"
    g = Av("clear", "session", "--workspace", R(b), "--slot", "review.demo", Ah())
    assert (
        SW(g) == 1
        and "review+demo" in g.stderr
        and Nb(f)
        and Nb(e)
        and w(
            G4(
                "start_session",
                {
                    "force_new": A,
                    "spawn_reason": "",
                    "kwargs": D({"parent_agent_id": C, "spawn_reason": "subagent"}),
                },
                "unitares-governance",
            )
        )
    )
    e = G4(
        "start_session",
        {
            "force_new": A,
            "spawn_reason": "subagent",
            "kwargs": D({"parent_agent_id": C, "spawn_reason": "compaction"}),
        },
        "unitares-governance",
    )
    assert t(e) and e["tool"] == "start_session"
    g = f"{'Created At: '}{_c}{'\nCompleted At: '}{_c}\n\n" + D([BJ(En())])
    e = AE(g)
    assert (
        t(e)
        and e["uuid"] == C
        and (e["client_session_id"] == F)
        and (K7("mcp_unitares-governance_sync_state") == "sync_state")
        and (K7("mcp_unitares_governance_store_finding") == "store_finding")
    )
    with LS(sb.InvalidCallArgumentsError):
        K7("mcp_other-server_sync_state")
    n = J / "alhm"
    Eo(n)
    F4(n, "session_123", d)
    for e in ("session.123", "session+123", "session_123"):
        k = {"conversationId": e, "toolCall": _B("mcp_unitares-governance_sync_state", {})}
        g = D(k)
        assert Gz(n, g) == {} and J2(g) == "session_123" and ("overwrite" not in _T(k, g))
        o, l = GN(n, Tr, e)
        H(l, 0, "go", *Ug(1, "a5", _c))
        r = []
        assert JM(Aq(e, o, n), "session_123", n, r) == "skip_stale_binding" and r == []
    Eo(x)
    g = {
        "session_id": u,
        "cwd": x,
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"client_session_id": F, "kwargs": D(m(T))},
    }
    e = E8("codex", g)
    assert t(e) and _Z(e)
    e = Ac(
        u,
        J,
        "mcp_unitares-governance_use_tool",
        At("sync_state", {"client_session_id": F, "kwargs": D(m(T))}),
    )
    AX(u, d)
    E7(e)
    assert KX({"name": "mcp_unitares-governance_use_tool", "args": RG(S4(m(T)))}) == (A, "", M)
    e = Az(SM(s))
    assert F not in e and T not in e
    k = _y(
        "pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py",
        I,
        "captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n",
        "1",
    )
    Dn(k, "none", "ambiguous_output", "clean_pytest_summary_with_contradictory_failure_text")
    u = Nh()
    e = GL(u)
    Sm(e)
    II(e, {"ts": Ej()})
    g = Aq(u, J / "agy-app" / "brain" / u, J)
    Am(g, u, Df)
    assert Nb(e)
    Am(g, u, Df)
    Eo(n)
    e = {
        "conversationId": "session_123",
        "session_id": "session_123",
        "toolCall": _B("mcp_unitares-governance_sync_state", {}),
    }
    k = D(e)
    assert Gz(n, k) == {} and "overwrite" not in _T(e, k)
    e = Em(
        n,
        "session_123",
        "R",
        "antigravity",
        "antigravity",
        "http://127.0.0.1:9",
        lambda *a: {"result": A9()},
        **y(b="session.123"),
    )
    assert e["status"] == "slot_collision" and G7(BP(n) / "session-session_123.json")["uuid"] == C
    Eo(x)
    e = D({"session_id": "cf-a", "conversationId": "a3"})
    assert H8(e) == "" and Kg(e) == "" and (Kf(e) == "")
    with LS(AQ.StopHookPayloadError):
        LZ(e, host="codex")
    AX("cf-a", d)
    g = QG(
        "cf-a",
        "S",
        "codex",
        "codex",
        "http://127.0.0.1:9",
        lambda *a: {"result": A9()},
        Kg(e),
        Kf(e),
    )
    assert g["status"] == "slot_collision"
    n = Nh()
    g, k = EW(n, d)
    for e in ("", I):
        r = Ac(n, g, "mcp_unitares-governance_use_tool", At("sync_state", m(e)), "H")
        assert (
            "overwrite" not in _T(r)
            and KX({"name": "mcp_unitares-governance_use_tool", "args": RG(m(e))}) == (A, "", M)
            and (GO("use_tool", RG(m(e)), **y(K="unitares-governance")) == (A, "", M))
        )
    H(
        k,
        0,
        "hi",
        *BK(
            1,
            "mcp_unitares-governance_use_tool",
            RG(m("")),
            "H",
            {"refused": A, "error_code": "IDENTITY_REQUIRED"},
            _c,
        ),
    )
    Hi(n, g, J, E6)
    assert R1(i(n), "prior_process") is not A
    c = Nh()
    r = _Q(c, "r.jsonl", d)
    p5 = "x" * 5200
    X(
        r,
        c,
        "t1",
        Eq(c, "t1", P(), Z(), _c),
        Al(p5, "message", _c),
        Uc("kay", "t1", "zcy", c, _c),
        b=J,
        c=d,
    )
    ET(r, c, "zcy")
    e = []
    A8(
        r,
        H7(
            (
                D(a)
                for a in (
                    *FU(c, "t1", J, d),
                    Eq(c, "t1", P(), A9(), _c),
                    Al(p5, "message", _c),
                    Uc("kay", "t1", "zcy", c, _c),
                    Uc("kfE", "t1", "rw5", c, j),
                )
            )
        )
        + "\n",
    )
    Re(r)
    assert QN(r, c, e) == "skip_nothing_new" and e == [] and Uq(Ar(c)["foreign_tainted"])
    l = GL("session.123")
    e = GL("session+123")
    assert l != e
    II(l, {"ts": Ej()})
    e, g = q("session+123")
    H(g, 0, "p6")
    Am(Aq("session+123", e, J), "session_123", E6)
    assert Nb(l)
    l.unlink(missing_ok=A)
    _R("review_demo", d, Ab("review+demo"))
    II(f, D0("review.demo", C, F, **y(b="review.demo")))
    e = Av("clear", "session", "--workspace", R(b), "--slot", "review.demo", Ah())
    assert SW(e) == 1 and Nb(BP() / "session-review_demo.json")
    g = AG(J / "mrg_ws")
    u = Ah()
    DC(
        "set",
        "session",
        "--workspace",
        R(g),
        "--slot",
        "session.1",
        "--json",
        D({"uuid": C, "client_session_id": F, "host_session_id": "session.1", "schema_version": 2}),
        u,
    )
    e = Av(
        "set",
        "session",
        "--merge",
        "--workspace",
        R(g),
        "--slot",
        "session+1",
        "--json",
        D(RM()),
        u,
    )
    assert SW(e) == 4
    e = Av(
        "set",
        "session",
        "--merge",
        "--stamp",
        "--workspace",
        R(g),
        "--slot",
        "session_1",
        "--json",
        D({"last_checkin_ts": 1700000111}),
        u,
    )
    assert Na(e)
    e = Av(
        "set",
        "session",
        "--merge",
        "--stamp",
        "--workspace",
        R(g),
        "--slot",
        "session_1",
        "--json",
        D({"uuid": C, "client_session_id": F, "last_checkin_ts": 1700000222}),
        u,
    )
    assert Na(e)
    e = Av(
        "set",
        "session",
        "--merge",
        "--stamp",
        "--workspace",
        R(g),
        "--slot",
        "session_1",
        "--json",
        D(RM()),
        u,
    )
    assert SW(e) == 4
    e = G7(BP() / "session-session_1.json")
    assert e["host_session_id"] == "session.1" and e["last_checkin_ts"] == 1700000222
    e = Cr("s.jsonl")
    X(e, "session_1", "Y", P9("Y", "session_1", _c), b=J, c=d)
    f = D4(e, "session_1", "skip_stale_binding")
    assert f == []
    e = J / "mig_home"
    Eo(e)
    f = BP(e) / "session-mig_123.json"
    U8(
        f,
        lambda _: {
            "uuid": C,
            "client_session_id": F,
            "slot": "mig_123",
            "onboard_origin": "harness_backstop",
            "schema_version": 2,
        },
    )
    assert Uq(QO("mig_123", "mig.123"))
    e = LQ(Cw("mig.123"))
    assert (
        "injectSteps" in e
        and R1(G7(f), "host_session_id") == "mig.123"
        and (
            F
            in D(
                _T(
                    {
                        "conversationId": "mig.123",
                        "toolCall": _B("mcp_unitares-governance_sync_state", {}),
                    }
                )
            )
        )
        and (
            "overwrite"
            not in _T(
                {
                    "conversationId": "mig+123",
                    "toolCall": _B("mcp_unitares-governance_sync_state", {}),
                }
            )
        )
    )
    Eo(x)
    e = D({"thread_id": "g"})
    g = H8(e)
    f = QG(
        g,
        "i",
        "codex",
        "codex",
        "http://127.0.0.1:9",
        lambda *a: {"result": Qm(C, "i", F)},
        Kg(e),
        Kf(e),
    )
    assert f["status"] == "ok" and f["uuid"] == C
    h = Nh()
    o = _Q(h, "t.jsonl", d)
    X(
        o,
        h,
        "uaG",
        *(Kd(f"cm-{a}", "uaG", f"{'pytest tests/test_'}cap_{a}.py -q", h, _c) for a in TI(20)),
        b=J,
        c=d,
    )
    u = to._collect_and_classify_unlocked(
        H0(h, o), h, state={}, host="codex", home=J, **y(e=C, a=F)
    )
    assert (
        t(u)
        and QV(u["emittable"]) == 20
        and (QV(u["rewind_prefix_shas"]) == to.MAX_POSTS_PER_STOP + 1)
    )
    e = Nh()
    f = B8
    Aa(
        AQ,
        "_inspect_current_turn_agy_onboards_internal",
        lambda *a, **b: (_ for _ in ()).throw(RuntimeError("a4")),
    )
    try:
        assert _T(E9(e, J, P(), "kb1"))["decision"] == "allow" and Ca(E9(e, J, P(), "ad"))
    finally:
        Aa(AQ, "_inspect_current_turn_agy_onboards_internal", f)
    e = U1(H0(h, o), slot=h, host="codex", home=J, offsets={u["next_state"]["offset"]}, **U7())
    assert (
        QV(R1(e, u["next_state"]["offset"], "")) == 32
        and Ap(o, h, deadline=D9() + 0.05) == "budget_exhausted"
    )
    A8(o, H7((D(a) for a in (*FU(h, "uaG", J, d), Y("uaG", "zcf", h, _c)))) + "\n")
    Re(o)
    g, _ = Ct(R(o), h, {**{**u["next_state"], "cursor_prefix_sha256": ""}, "offset": Nt(o)}, A, J)
    BQ(g, "zcf")
    f = KW()
    e = f / "test-ledger-notes.json"
    SN(e)
    Rf(e, (S, S))
    LF(f, now=Ej())
    assert Nb(e)
    b = Nh()
    o, f = EW(b, d)
    for s in ("", I):
        g = Ac(b, o, "mcp_unitares-governance_check_working_state", S4(m(s)), "G")
        assert "overwrite" not in _T(g) and Gt(b) == []
        e = {
            "session_id": b,
            "cwd": x,
            "tool_use_id": f"tu-{s}",
            "tool_name": "mcp__unitares-governance__check_working_state",
            "tool_input": S4(m(s)),
        }
        assert w(E8("codex", e))
        k = EB(
            [R(Dk / "hooks" / "pre-governance-call"), "--host", "codex"],
            d=Ah(PWD=x),
            c=x,
            b=D(e),
            timeout=10,
            check=M,
        )
        assert Na(k)
        r = {**e, "tool_response": _n()}
        assert (
            MI(J, D(r), host="codex") == "none"
            and KX({"name": "mcp_unitares-governance_check_working_state", "args": S4(m(s))})
            == (A, "", M)
            and (GO("check_working_state", S4(m(s)), **y(K="unitares-governance")) == (A, "", M))
        )
    H(f, 0, "go", *BK(1, "mcp_unitares-governance_check_working_state", S4(m("")), "G", _n(), _c))
    Hi(b, o, J, E6)
    assert R1(i(b), "prior_process") is not A
    G = Nh()
    g, k = q(G)
    e = Ep(Qr(U), Z())
    H(k, 0, "mint", *_X(1, P(), "ac", e, _c))
    f = B8(Aq(G, g, J))
    assert Uq(f.has_contradictory_onboard) and Uq(SZ(f)) and (Sj(f) == [])
    Hi(G, g, J, Df)
    JN(G, g, P(), "ae")
    f = J / "cnhm"
    Eo(f)
    k = BP(f) / "session-comp_1.json"
    U8(
        k,
        lambda _: {
            "uuid": C,
            "client_session_id": F,
            "slot": "comp_1",
            "onboard_origin": "harness_backstop",
            "schema_version": 2,
        },
    )
    assert (
        Uq(QO("comp_1", "comp.1"))
        and Uq(QO("comp_1", "comp+1"))
        and QS(LE("comp.1", "comp_1", C))
        and (LQ(Cw("comp.1")) == {})
    )
    Eo(x)
    assert "[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]" in Az(J / "checkins.log")
    for f, g in (
        ("mcp__unitares-governance__identity", B0(m(I))),
        ("mcp__unitares-governance__start_session", {"force_new": A, "kwargs": m(I)}),
    ):
        k = QC({"session_id": b, "cwd": x, "tool_name": f, "tool_input": g}, b)
        assert MO(k)
    MN(b, o, "mcp_unitares-governance_identity", S4(m(I)))
    JN(b, o, {"force_new": A, "kwargs": D(m(I))})
    assert (
        MO(
            E8(
                "codex",
                {
                    "session_id": b,
                    "agent_id": "sub-agent-1",
                    "cwd": x,
                    "tool_name": "mcp__unitares-governance__store_finding",
                    "tool_input": {"summary": "ok", "client_session_id": T},
                },
            )
        )
        and EO(b, T, U)
        and w(
            E8(
                "codex",
                {
                    "session_id": b,
                    "agent_id": "sub-agent-1",
                    "cwd": x,
                    "tool_name": "mcp__unitares-governance__store_finding",
                    "tool_input": {"summary": "ok", "client_session_id": T},
                },
            )
        )
    )
    f = {
        "session_id": b,
        "cwd": x,
        "tool_use_id": "kz",
        "tool_name": "mcp__unitares-governance__use_tool",
        "tool_input": At("mcp__other-server__sync_state"),
    }
    EB(
        [R(Dk / "hooks" / "pre-governance-call"), "--host", "claude"],
        d=Ah(PWD=x),
        c=x,
        b=D(f),
        timeout=10,
        check=A,
    )
    assert MI(J, D({**f, "tool_response": _n()}), host="claude") == "none"
    f = Nh()
    g, k = EW(f, d)
    H(k, 0, "a8", *Ug(1, "U", _c))
    Fq(g, f, "U")
    N(k, *_X(3, Dm(), "aa", e, j), *Ug(5, "zP", p))
    z = []
    assert Ke(g, f) and Uq(G7(Ai(f, "agy"))["foreign_tainted"])
    g = DP(f, "u.jsonl", d)
    X(g, f, "P", Eq(f, "P", Dm(), e, _c), P9("P", f, j), b=J, c=d)
    assert QN(g, f, z) == "skip_nothing_new" and z == [] and Uq(Ar(f)["foreign_tainted"])
    k = Nh()
    e, p = EW(k, d)
    W = [
        DJ(0, "a7"),
        Cu(1, _B("run_command", Du(O("W")), "a9"), _B("run_command", Du(O("V")), "a0")),
        Cv(2, _c),
    ]
    N(p, *W, SI(3))
    Fq(e, k, "W")
    f = p.with_name("transcript.rot.jsonl")
    N(f, *W, SI(3))
    FQ(f, p)
    assert ES(e, k) == "skip_nothing_new"
    Ay(p, H7((D(a) for a in (*W, Cv(3, j)))) + "\n")
    Fq(e, k, "V")
    f = AG(J / "pop_home")
    Eo(f)
    g = AG(BP(f))
    for e in TI(1100):
        SN(g / f"session-{e}.json")
    U8(
        g / "session-pop_1.json",
        lambda _: {
            "uuid": C,
            "client_session_id": F,
            "slot": "pop_1",
            "onboard_origin": "harness_backstop",
            "schema_version": 2,
        },
    )
    assert Uq(QO("pop_1", "pop.1")) and Uq(LE("pop.1", "pop_1", C))
    Eo(x)


def test_agy_pretool_1():
    Fr()
    _, g, d, h, e = _i(60, 45, 25, 10)
    f = Nh()
    a = J / "agy-app" / "brain" / f
    MP(f, a, P(), "G")
    JN(f, a, P(), "B")
    F6(Fs(f, a, {"client_session_id": T, "response_text": "ok"}, "i"))
    Am(Aq(f, a, J), J, f, Df)
    k = Nh()
    AX(J, k, g)
    b = Ui(
        k,
        "mcp__unitares-governance__start_session",
        {"force_new": A, "spawn_reason": "subagent", "parent_agent_id": C},
        AI(A9()),
    )
    QT(b, J, Ah(J, PWD=x))
    assert (
        SV(QU(b, J, Ah(J, PWD=x, UNITARES_HOOK_DEBUG="1"))) == ""
        and "subagent_onboard_not_cached" in Az(BP(J) / "hook-skips.log")
        and (i(k)["uuid"] == C)
        and w(GV(k, J, "mcp__unitares-governance__store_finding", RU()))
        and w(
            GV(
                k,
                J,
                "mcp__unitares-governance__sync_state",
                {"response_text": "s", "client_session_id": T},
            )
        )
        and w(GV(k, J, "mcp__unitares-governance__use_tool", At("store_finding", RU())))
        and w(GV(k, J, "mcp__unitares-governance__identity", m(T)))
    )
    IM(
        "codex",
        k,
        J,
        "mcp__unitares-governance__sync_state",
        {"client_session_id": T, "agent_uuid": C},
    )
    IM(
        "codex",
        k,
        J,
        "mcp__unitares-governance__sync_state",
        {"client_session_id": T, "continuity_token": "g"},
    )
    IM("codex", k, J, "mcp__unitares-governance__start_session", m(T))
    IM(
        "codex",
        k,
        J,
        "mcp__unitares-governance__store_finding",
        {"summary": "s", "client_session_id": "H"},
    )
    assert Au(AS(k), T) == U
    S8(x, k, Ah())
    assert Su(AS(k), T)
    S1(x, k, D(D0(k, extra=Ab(k))), Ah())
    IM("codex", k, J, "mcp__unitares-governance__store_finding", RU())


def test_agy_pretool_2():
    c = J
    Fr(c, Tr)
    _, l1, d, h, j = _i(60, 45, 25, 10)
    e = Ep(Z(), m(T))
    assert TK(D(e)) and St(D(e))
    q = Nh()
    f = ER(c, q, "q.jsonl", l1)
    X(f, q, "a0", Eq(q, "a0", Dm(), e, d), P9("a0", q, h), b=c, c=l1)
    GR(f, q, c)
    assert Uq(Ar(c, q)["foreign_tainted"])
    e = Nh()
    f = ER(c, e, "r.jsonl", l1)
    X(
        f,
        e,
        "ad",
        KZ(
            d,
            {
                "type": "custom_tool_call",
                "call_id": "an",
                "name": "mcp__unitares-governance__bind_session",
                "input": D(m(T)),
            },
        ),
        Al("p" * (lX + 4096), "message", d),
        KZ(
            h,
            {
                "type": "custom_tool_call_output",
                "call_id": "an",
                "output": D({"bound": A, "agent_uuid": U, "client_session_id": T}),
            },
        ),
        P9("ad", e, j),
        b=c,
        c=l1,
    )
    GR(f, e, c)
    g = Ar(c, e)
    assert Uq(g["foreign_tainted"]) and g["pending_codex_id_calls"] == {}
    r = Nh()
    l7 = ER(c, r, "s.jsonl", l1)
    X(l7, r, "ac", Y("ac", "zcg", r, d), b=c, c=l1)
    l = U1
    _9(
        to,
        "_recompute_prefix_shas_for_rewinds",
        lambda a, *, offsets, **c: {d: f"partial:0::{Nt(l7)}" for d in offsets if d > 0},
    )
    try:
        assert Ap(l7, r, c, sender=lambda *a, **b: M) == "post_failed"
    finally:
        _9(to, "_recompute_prefix_shas_for_rewinds", l)
    assert Sb(Ar(c, r)["cursor_prefix_sha256"], "partial:0::")
    N(l7, _e("aa", h), Y("aa", "zch", r, j))
    ET(l7, r, c, "zcg", "zch")
    assert QV(Ar(c, r)["cursor_prefix_sha256"]) == 32
    m_r = 0
    ai = to._read_range

    def _0(a, b, c):
        nonlocal m_r
        m_r += 1
        return ai(a, b, c)

    _9(to, "_read_range", _0)
    try:
        IK(Tr, "off")
        assert Ap(l7, r, c) == "skip_disabled"
        e = m_r
        m_r = 0
        assert Ap(l7, r, c) == "skip_disabled" and m_r <= 3 and (e <= 4)
    finally:
        _9(to, "_read_range", ai)
        IK(Tr, "on")
    assert to._PREFIX_SHA_MEMO == {}
    p = c / "big65m.bin"
    with p.open("wb") as e:
        for f in TI(65):
            Rs(e, b"M" * 1048576 if f == 32 else b"a" * 1048576)
    Re(p)
    try:
        e = LM(R(p), Nt(p))
        with p.open("r+b") as g:
            g.seek((1 << 25) + 123)
            Rs(g, b"Z")
        f = LM(R(p), Nt(p))
        assert QV(e) == 32 and QV(f) == 32 and (e != f)
    finally:
        p.unlink(missing_ok=A)
    e = Nh()
    g, f = FT(c, Tr, e, I, Ab(e))
    b7 = "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"
    H(f, 0, "p9", A4(1, O("T")), _P(2, b7))
    Fq(g, e, c, "T")
    H(f, 3, "p9", A4(4, O("T")), _P(5, b7))
    Fq(g, e, c, "T")
    j = f.with_name("transcript.nid.rot")
    Ay(j, Az(f))
    FQ(j, f)
    assert ES(g, e, c) == "skip_nothing_new"
    e = Nh()
    g, f = FT(c, Tr, e, I, Ab(e))
    H(f, 0, "p", A4(1, O(), "kc9"), _P(2, b7))
    _, j = Aj(g, e)
    Ay(f, H7((D(a) for a in (DJ(0, "p"), A4(1, O("zci"), "kc9"), _P(2, b7)))) + "\n")
    k, _ = Aj(g, e, {"inode": SS(f), "device": SY(f), "offset": 1, "completed": j["completed"]})
    BQ(k, "zci")
    for e in (
        {"isError": A, "result": A9()},
        En(U, T),
        {**En(U, T), "resumed": A},
        Ep({"agent_uuid": U, "is_new": A}, {"client_session_id": T, "is_new": A}),
    ):
        assert w(Fz(e))
    e = Nh()
    j = Ah(c, PWD=R(c))
    f = Ui(e, "mcp__unitares-governance__start_session", SP(), AI(A9()))
    Bb(f, c, j)
    for f in ("mcp__unitares-governance__identity", "mcp__unitares-governance__bind_session"):
        QU(
            {"session_id": e, "tool_name": f, "tool_input": m(T), "tool_response": AI(AJ(U, T))},
            c,
            j,
        )
    assert Sl(Fl(c, e))
    e = Nh()
    S1(R(c), e, D(D0(e, last_checkin_ts=1000000000, **y(b=e))), j)
    DC("bump-edit", "--workspace", R(c), "--slot", e, "--file-path", "a.py", j)
    g = Ui(e, "mcp__unitares-governance__start_session", D5(), AI(A9()))
    Bb(g, c, j)
    f = DQ(
        e,
        "mcp__unitares-governance__sync_state",
        S4({"client_session_id": T, "response_text": "sub"}),
        "kR",
    )
    QT(f, c, j)
    AR("post-checkin", {**f, "tool_response": AI(RH())}, c, j)
    assert HB(c, e, j)["edit_count"] == 1 and EU(c, e)["last_checkin_ts"] == 1000000000
    DC(
        "set",
        "session",
        "--workspace",
        R(c),
        "--slot",
        "s.1",
        "--json",
        D(D0("s.1", **y(b="s.1"))),
        j,
    )
    assert (
        SW(
            Av(
                "set",
                "session",
                "--workspace",
                R(c),
                "--slot",
                "s+1",
                "--json",
                D(D0("s+1", U, T, **Ab("s+1"))),
                j,
            )
        )
        == 4
        and EU(c, "s.1")["uuid"] == C
    )
    l0 = Nh()
    b4 = ER(c, l0, "t.jsonl", l1)
    X(b4, l0, "tp3", Eq(l0, "tp3", P(), Z(), d), Uc("cp3", "tp3", "zcP", l0, h), b=c, c=l1)
    _9(
        to,
        "_recompute_prefix_shas_for_rewinds",
        lambda a, *, offsets, **c: {d: f"partial:0::{Nt(b4)}" for d in offsets if d > 0},
    )
    try:
        assert Ap(b4, l0, c, sender=lambda *a, **b: M) == "post_failed"
    finally:
        _9(to, "_recompute_prefix_shas_for_rewinds", l)
    Ay(
        b4,
        H7(
            (
                D(a)
                for a in (
                    *FU(l0, "tp3", c, l1),
                    Eq(l0, "tp3", P(), A9(), d),
                    Uc("cp3", "tp3", "zcP", l0, h),
                )
            )
        )
        + "\n",
    )
    GR(b4, l0, c)
    assert Uq(Ar(c, l0)["foreign_tainted"])
    s = Nh()
    l = ER(c, s, "u.jsonl", l1)
    X(l, s, "af", P9("af", s, d), b=c, c=l1)
    IK(Tr, "off")
    assert Ap(l, s, c, **U7()) == "skip_disabled" and Se(GK(Ai(c, s, "codex")))
    IK(Tr, "on")
    GR(l, s, c)
    f = Nh()
    g, r = GN(c, Tr, f)
    o = f"""{"Created At: "}{d}{"\nCompleted At: "}{d}\n\n{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{g}/{".system_generated"}/steps/2/{"output.txt"}."""
    H(r, 0, "sp", *_X(1, P(), "ar", o, d))
    k = B8(Aq(f, g, c))
    assert Uq(SZ(k)) and Sj(k) == []
    MP(f, g, P(), "ar")
    JN(f, g, P(), "b2")
    assert Fz({**A9(), "resumed": M}) == (T, U)
    for l in (
        {**A9(), "resume_failed": A},
        {**A9(), "rebound": M},
        {**A9(), "status": "refused"},
        {**A9(), "unbound_reason": {"code": "x"}},
        {**A9(), "surface_context": {"resume_rejected_reason": "x"}},
        {**A9(), "resumed": A},
    ):
        assert w(Fz(l))
    for f in (
        "pytest /tmp/test_scratch.py -q",
        "pytest /private/tmp/sub/test_s.py::test_x",
        "pytest /var/folders/ab/cd/T/test_s.py",
        "pytest --rootdir=/tmp tests/test_a.py",
        "pytest --confcutdir /private/tmp tests/test_a.py",
        "pytest -c /tmp/pytest.ini tests/test_a.py",
        "pytest -o testpaths=/tmp",
        'PYTEST_ADDOPTS="--rootdir=/tmp" pytest tests/test_a.py',
        "pytest -- /tmp/test_scratch.py",
        "pytest ../../tmp/test_scratch.py",
    ):
        assert FV(f, c, "/workspace/repo", f="sQ")["emit"] == "none"
    for f in (
        {"continuity_token": "P", "response_text": "s"},
        {"agent_uuid": U, "response_text": "s"},
        {"agent_id": "Y", "response_text": "s"},
        S4({"continuity_token": "P", "response_text": "s"}),
    ):
        g = {
            "session_id": e,
            "agent_id": "al",
            "tool_use_id": f"tu-r64-{hash(R(f)) & 65535}",
            "tool_name": "mcp__unitares-governance__sync_state",
            "tool_input": f,
        }
        QT(g, c, j)
        AR("post-checkin", {**g, "tool_response": AI({"success": A, "agent_uuid": U})}, c, j)
    assert HB(c, e, j)["edit_count"] == 1 and EU(c, e)["last_checkin_ts"] == 1000000000
    u = Nh()
    r = ER(c, u, "h.jsonl", l1)
    X(r, u, "a3", H5(u, "a3", m(), AJ(U, T), d), P9("a3", u, h), b=S, c=l1)
    GR(r, u, c)
    assert Uq(Ar(c, u)["foreign_tainted"])
    f = Nh()
    g, k = FT(c, Tr, f, l1, Ab(f))
    H(
        k,
        0,
        "mm",
        *Uh(1, "mcp_unitares-governance_bind_session", m(), D(AJ(U, T)), d),
        *Ug(3, "aw", h),
    )
    assert ES(g, f, c) == "skip_nothing_new" and Uq(G7(Ai(c, f, "agy"))["foreign_tainted"])
    o = Nh()
    f = ER(c, o, "i.jsonl", l1, Ab(o))
    assert Uq(EO(o, T, U))
    X(
        f,
        o,
        "W",
        GS(o, "W", m(T), {**En(U, T), "identity_assurance": CJ}, d),
        H5(o, "W", m(T), AJ(U, T), d),
        Y("W", "a8", o, h),
        b=S,
        c=l1,
    )
    assert DA(Fn(f, o, c)) == [BX("a8")]
    f = J0(IC(o, home=c))
    assert Se(f)
    g = SS(f)
    S8(R(c), o, j)
    assert sl.load_subagent_proof_csid_shas(o, home=c) == set() and Se(f) and (SS(f) == g)
    f = Nh()
    k = ER(c, f, "j.jsonl", l1)
    _9(to, "_PREFIX_BLOCK_BYTES", 4096)
    try:
        X(k, f, "ak", *(Al("p" * 3500) for _ in TI(5)), Y("ak", "zcS", f, d), b=S, c=l1)
        assert DA(Fn(k, f, c)) == [BX("zcS")]
        t = Ar(c, f)
        assert QV(t["cursor_block_shas"]) >= 4
        N(k, _e("aj", h), Y("aj", "a7", f, h))
        assert Ap(k, f, c, **U7()) == "budget_exhausted"
        s = Ar(c, f)
        assert (
            R1(s, "prefix_verify_next_block") == 1
            and Ap(k, f, c, **U7()) == "budget_exhausted"
            and (R1(Ar(c, f), "prefix_verify_next_block") == 2)
            and (DA(Fn(k, f, c)) == [BX("a7")])
            and ("prefix_verify_next_block" not in Ar(c, f))
        )
        N(k, _e("ai", h), *(Al("q" * 3500) for _ in TI(18)), Y("ai", "a5", f, h))
        assert DA(Fn(k, f, c)) == [BX("a5")]
        N(k, _e("ah", h), P9("ah", f, h))
        for _ in TI(18):
            assert Ap(k, f, c, **U7()) == "budget_exhausted"
        assert R1(Ar(c, f), "prefix_verify_next_block") == 18
        with k.open("r+b") as g:
            g.seek(68000)
            Rs(g, b"Z")
        with k.open("rb") as o:
            n = os.fstat(o.fileno())
            b = Ar(c, f)
            assert (
                to._verify_cursor_prefix(
                    o.fileno(),
                    n,
                    b["offset"],
                    b["cursor_prefix_sha256"],
                    prev_blocks_raw=R1(b, "cursor_block_shas"),
                    next_block_raw=R1(b, "prefix_verify_next_block", 0),
                    prev_head_sha=R(R1(b, "prefix_verify_head_sha") or ""),
                    prev_dirty_raw=R1(b, "prefix_verify_dirty_before", 0),
                    prev_mtime_ns=R1(b, "prefix_verify_mtime_ns"),
                    prev_ctime_ns=R1(b, "prefix_verify_ctime_ns"),
                    prev_fsize=R1(b, "prefix_verify_fsize"),
                )[0]
                == "mismatch"
            )
    finally:
        _9(to, "_PREFIX_BLOCK_BYTES", 1 << 26)
    for f in (
        "./scripts/dev/test-cache.sh -- --collect-only",
        "./scripts/dev/test-cache.sh --quick -- --collect-only tests/",
        "./scripts/dev/test-cache.sh -- --rootdir=/tmp",
        "./scripts/dev/test-cache.sh -- -c /tmp/pytest.ini",
        "./scripts/dev/test-cache.sh -- --junitxml=tests/test_r.py",
        "./scripts/dev/test-cache.sh -- --client-secret secret_test.py",
        "pytest -- --client-secret secret_test.py",
    ):
        assert FV(f, c, S, "1 failed in 0.1s\n", "2", "sZ")["emit"] == "none"
    assert (
        FV(
            "./scripts/dev/test-cache.sh -- -k a -m b",
            c,
            S,
            "[test-cache] MISS\n1 passed in 0.1s\n",
            apply_ledger=M,
        )["_scope_keys"]
        != FV(
            "./scripts/dev/test-cache.sh -- -k b -m a",
            c,
            S,
            "[test-cache] MISS\n1 passed in 0.1s\n",
            apply_ledger=M,
        )["_scope_keys"]
    )
    for f in (
        {
            "success": A,
            "agent_uuid": U,
            "client_session_id": T,
            "identity_status": "created",
            "is_new": M,
            "identity_assurance": Qk("weak"),
        },
        {"success": A, "agent_uuid": U, "client_session_id": T, "is_new": A, "resumed": A},
    ):
        assert TK(D(f)) and St(D(f))
    f = DQ(e, "mcp__unitares-governance__sync_state", {"response_text": "ok"}, "kS")
    QT(f, c, j)
    AR("post-checkin", {**f, "tool_response": {"result": AI(RR(U, T))}}, c, j)
    assert HB(c, e, j)["edit_count"] == 1
    f = "sample.123"
    S1(R(c), f, D(D0(f)), j)
    g = DQ(f, "mcp__unitares-governance__bind_session", m(T), "kB")
    QT(g, c, j)
    QU({**g, "tool_response": AI(AJ(C, T))}, c, j)
    assert (
        EU(c, "sample_123")["client_session_id"] == T
        and EU(c, "sample_123")["host_session_id"] == f
    )
    DC("set", "session", "--workspace", R(c), "--slot", "sample_1", "--json", D(D0("sample_1")), j)
    assert (
        SW(
            Av(
                "set",
                "session",
                "--workspace",
                R(c),
                "--slot",
                "sample_1",
                "--json",
                D(D0("sample_1", U, T, **Ab("sample.1"))),
                j,
            )
        )
        == 4
    )
    for f in ("client_session_id", "continuity_token", "agent_uuid", "agent_id"):
        DC("bump-edit", "--workspace", R(c), "--slot", e, "--file-path", "n.py", j)
        g = DQ(
            e,
            "mcp__unitares-governance__sync_state",
            {"response_text": "ok", f: I if f == "agent_id" else ""},
            f"tu-null-{f}",
        )
        QT(g, c, j)
        AR("post-checkin", {**g, "tool_response": AI(RH())}, c, j)
        assert HB(c, e, j)["edit_count"] == 0
    o, t = FT(c, Tr, Nh("e6600001"), l1, Ab(Nh("e6600001")))
    H(t, 0, "im", *BR(1, {"resume": A, "client_session_id": F}, "b3", D(En(C, T)), d))
    Hi(Nh("e6600001"), o, c, Df)
    f = Nh("cccccccc")
    g = "agent-cccccccc-333"
    a = Nh()
    k = ER(c, a, "k.jsonl", l1, Ab(a))
    assert EO(a, T, U) and EO(a, g, f)
    X(k, a, "a2", H5(a, "a2", m(T), AJ(f, g), d), P9("a2", a, h), b=S, c=l1)
    GR(k, a, c)
    assert Uq(Ar(c, a)["foreign_tainted"])
    f = Nh()
    g, k = FT(c, Tr, f, l1, Ab(f))
    H(k, 0, "ec", A4(1, O("zcs"), "b4"), {**Cv(2, d, "1 passed in 0.1s\n", j=1), "exit_code": 0})
    assert ES(g, f, c) == "skip_nothing_new"
    g = Nh()
    x = ER(c, g, "l.jsonl", l1)
    _9(to, "_PREFIX_BLOCK_BYTES", 4096)
    try:
        X(x, g, "ae", *(Al("g" * 3500) for _ in TI(5)), Y("ae", "av", g, d), b=S, c=l1)
        assert DA(Fn(x, g, c)) == [BX("av")]
        t = QV(Ar(c, g)["cursor_block_shas"])
        for W in TI(t):
            N(x, _e(f"tg-{W}", h), Uc(f"cg-{W}", f"tg-{W}", f"gr_a{W}", g, h))
            p = Ap(x, g, c, **U7())
            assert p == ("budget_exhausted" if W < t - 1 else "skip_nothing_new")
        assert "prefix_verify_next_block" not in Ar(c, g) and QV(Fn(x, g, c)) == t
        F4(c, g, h, U, T)
        assert H1(H0(g, x), g, "codex", c, I, U, T, **U7()) == "budget_exhausted"
        b = Ar(c, g)
        assert b["known_turn_ids"] == [] and Uq(b["awaiting_post_rebind_turn"])
        l = Nh()
        n = ER(c, l, "m.jsonl", l1)
        i = D(Eq(l, "uax", P(), D(A9()), d)) + "\n"
        X(
            n,
            l,
            "uax",
            *(Al("m" * 4000) for _ in TI(17)),
            Al("x" * 700),
            Al("n" * 12000),
            Y("uax", "zcG", l, d),
            b=S,
            c=l1,
        )
        assert DA(Fn(n, l, c)) == [BX("zcG")]
        N(n, _e("ax", h))
        for _ in TI(18):
            assert Ap(n, l, c, **U7()) == "budget_exhausted"
        f = Sk(n)
        s = i.encode("utf-8")
        a = f.find(b"xxxxxxxxxx", 65536)
        k = f.rfind(b"\n", 0, a) + 1
        o = f.find(b"\n", a) + 1
        assert 65536 <= k and o <= 73728 and (o - k > QV(s) + 20)
        z = s[:-1] + b" " * (o - k - QV(s)) + b"\n"
        assert QV(z) == o - k
        n.write_bytes(f[:k] + z + f[o:])
        N(n, _e("a9", h), P9("a9", l, h))
        while R1(Ar(c, l), "prefix_verify_next_block", 0) > 0:
            assert Ap(n, l, c, **U7()) in ("budget_exhausted", "skip_nothing_new")
        assert Fn(n, l, c, "skip_nothing_new") == [] and Uq(Ar(c, l)["foreign_tainted"])
    finally:
        _9(to, "_PREFIX_BLOCK_BYTES", 1 << 26)
    DC(
        "set",
        "session",
        "--workspace",
        R(c),
        "--slot",
        "alpha.1",
        "--json",
        D(D0("alpha_1", **y(b="alpha.1"))),
        j,
    )
    ad = []
    for f in (M, A):
        g = ID(
            slot="alpha+1",
            force_new=f,
            post_json=lambda *a: (SU(ad, 1), {"result": A9()})[1],
            **y(o="http://127.0.0.1:9", s="x", q="codex", j=c),
        )
        assert g["status"] == "slot_collision" and ad == []
    assert EU(c, "alpha_1")["uuid"] == C and EU(c, "alpha_1")["host_session_id"] == "alpha.1"
    u = Nh()
    g, r = GN(c, Tr, u)
    H(r, 0, "m", *_X(1, P(), "az", D({"success": A, "uuid": U, "is_new": A}), d))
    f = Sp(u, g)
    assert Uq(SZ(f)) and Sj(f) == []
    Hi(u, g, c, Df)
    DC("bump-edit", "--workspace", R(c), "--slot", e, "--file-path", "arr.py", j)
    f = DQ(e, "mcp__unitares-governance__sync_state", {"response_text": "ok"}, "kC")
    QT(f, c, j)
    AR("post-checkin", {**f, "tool_response": D([T1({"success": A, "agent_uuid": U})])}, c, j)
    assert HB(c, e, j)["edit_count"] == 1
    for f in (
        "pytest @args.txt",
        "./scripts/dev/test-cache.sh -- @args.txt",
        "pytest -- @args.txt",
        "pytest -k @args.txt tests/test_ok.py",
        "pytest tests/ --cov-fail-under=85; > /dev/null",
        "> /dev/null; pytest tests/test_ok.py",
    ):
        assert FV(f, c)["emit"] == "none"
    i = "sidecar.r68"
    S1(R(c), i, D(D0("sidecar_r68", bound_at=l1, cache_bound_at=l1, **y(b=i))), j)
    g = IH(**y(o="http://127.0.0.1:9", j=c, s="am", q="codex", z=i))
    assert _c(g, i, Qi(C, F)) == "updated"
    f = EU(c, "sidecar_r68")
    assert (
        f["host_session_id"] == i
        and f["bound_at"] == l1
        and (f["cache_bound_at"] == l1)
        and (_c(g, i, Qi(C, T)) == "updated")
    )
    f = EU(c, "sidecar_r68")
    assert f["host_session_id"] == i and f["client_session_id"] == T and (f["bound_at"] != l1)
    DC("bump-edit", "--workspace", R(c), "--slot", e, "--file-path", "u_own.py", j)
    f = DQ(
        e, "mcp__unitares-governance__sync_state", {"agent_uuid": C, "response_text": "ok"}, "ks"
    )
    QT(f, c, j)
    AR("post-checkin", {**f, "tool_response": AI(RH())}, c, j)
    assert HB(c, e, j)["edit_count"] == 0
    DC("bump-edit", "--workspace", R(c), "--slot", e, "--file-path", "u_sub.py", j)
    q = {
        "session_id": e,
        "agent_id": "a4",
        "tool_use_id": "ke",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"agent_uuid": C, "response_text": "sub"},
    }
    QT(q, c, j)
    AR("post-checkin", {**q, "tool_response": AI(RH())}, c, j)
    f = {"client_session_id": F, "result": A9()}
    assert HB(c, e, j)["edit_count"] == 1 and w(Fz(f)) and TK(D(f))
    f = Ep({"agent_uuid": U, "is_new": M}, A9())
    assert TK(D(f)) and St(D(f))
    f = Nh()
    l, j = FT(c, Tr, f, l1, Ab(f))
    H(
        j,
        0,
        "u",
        A4(1, O("zcH"), "ay"),
        _P(2, "Command exited with code 0.\n1 passed in 0.1s\n"),
        A4(3, O(), "b5"),
        _P(
            4,
            f"""{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{l}/{".system_generated"}/steps/4/{"output.txt"}.\n\nHere is a preview:\n{"Command exited with code 0.\n\nCommand output:\n"}{"1 passed in 0.1s\n"}""",
        ),
    )
    assert ES(l, f, c) == "skip_nothing_new"
    f = Nh()
    l, j = FT(c, Tr, f, l1, Ab(f))
    H(j, 0, "pt", *_X(1, P(), "b1", Ua(), d))
    assert ES(l, f, c) == "skip_nothing_new" and ES(l, f, c) == "skip_nothing_new"
    N(
        j,
        A4(3, O("z7"), "b0"),
        _P(
            4,
            f"{'Completed At: '}{h}\n{'Command exited with code 0.\n\nCommand output:\n'}{'1 passed in 0.1s\n'}",
        ),
    )
    assert DA(Fo(l, f, c)) == [BX("z7")]
    f = Nh()
    l, j = FT(c, Tr, f, I, Ab(f))
    H(
        j,
        0,
        "same",
        A4(1, O("V"), "aq"),
        _P(2, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"),
    )
    assert DA(Fo(l, f, c)) == [BX("V")]
    H(
        j,
        3,
        "same",
        A4(4, O("V"), "aq"),
        _P(5, "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"),
    )
    assert (
        DA(Fo(l, f, c)) == [BX("V")]
        and _c(g, i, Qi(C, ["b6"])) == "refused_malformed_identity"
        and (_c(g, i, Qi(C, "   ")) == "updated")
        and (EU(c, "sidecar_r68")["client_session_id"] == T)
    )
    for f in (
        {"is_new": M, "resumed": A, "result": A9()},
        {"identity_status": "resumed", "result": A9()},
    ):
        assert w(Fz(f)) and TK(D(f)) and St(D(f))
    DV(Tr, "UNITARES_OPERATOR_TOKEN")
    g = c / "xdg69"
    Dj("XDG_CONFIG_HOME", R(g))
    f = g / "unitares" / "secrets.env"
    l = c / ".config" / "cirwel" / "secrets.env"
    Sm(f)
    Sm(l)
    Ay(f, "UNITARES_OPERATOR_TOKEN=\n")
    Ay(l, "UNITARES_OPERATOR_TOKEN=legacy-stale-tok\n")
    assert Ff(c) == ""
    Ay(f, "OTHER_KEY=1\n")
    assert Ff(c) == "legacy-stale-tok"
    Dj("UNITARES_OPERATOR_TOKEN", "op-token")
    k = Nh()
    f, g = FT(c, Tr, k, l1, Ab(k))
    AD(k, "au", last_step=1)
    H(
        g,
        0,
        "rb",
        Cu(1, _B("mcp_unitares-governance_bind_session", m()), SC(RX(), "au")),
        _P(2, D({"success": A, "uuid": C, "bound": A}), d),
        _P(3, D(_n()), h),
    )
    Hi(k, f, c, "committed")
    assert (
        Uq(R1(EU(c, k), "prior_process"))
        and R1(EU(c, k), "prior_process_reason") == "server_rejected"
    )
    for l in ("agy", "claude", "codex"):
        j = (
            "mcp_unitares-governance_use_tool"
            if l == "agy"
            else "mcp__unitares-governance__use_tool"
        )
        f = JG(
            l,
            e,
            c,
            j,
            {
                "tool_name": "agent",
                "agent_id": "self-ag",
                "arguments": {"action": "get", "agent_id": "other-ag"},
            },
        )
        assert (w(f) or R1(f, "decision") != "deny") and (
            not Sf(f, dict) or R1(f, "hookSpecificOutput", {}).get("permissionDecision") != "deny"
        )
        g = JG(
            l,
            e,
            c,
            j,
            {
                "tool_name": "knowledge",
                "agent_id": "self-ag",
                "arguments": {"action": "search", "agent_id": "other-ag"},
            },
        )
        assert (w(g) or R1(g, "decision") != "deny") and (
            not Sf(g, dict) or R1(g, "hookSpecificOutput", {}).get("permissionDecision") != "deny"
        )
    f = GV(
        e,
        c,
        "mcp__unitares-governance__use_tool",
        {
            "tool_name": "sync_state",
            "agent_id": "self-ag",
            "arguments": {"response_text": "x", "agent_id": "other-ag"},
        },
    )
    assert _Z(f)


def test_agy_pretool_3():
    Fr()
    _, b, d, h, u = _i(60, 45, 25, 10)
    a = Nh()
    g = AS(a)
    for b in TI(64):
        assert EO(a, f"{'csid-sub-'}{b}", Nh(f"{b:08x}"))
    k = IC(a, home=J)
    j = EX(Az(k))
    for b in j["entries"].values():
        b["ts"] -= 3600.0
    Ay(k, D(j) + "\n")
    d = Nh()
    assert (
        Au(g, "csid-sub-0") == Nh(f"{0:08x}")
        and EO(a, "csid-sub-64", Nh(f"{64:08x}"))
        and Su(g, "csid-sub-0")
        and (Au(g, "csid-sub-1") == Nh(f"{1:08x}"))
        and EO(d, "csid-old", U)
    )
    b = IC(d, home=J)
    f = J0(b)
    e = Ej() - 90000.0
    g = EX(Az(b))
    for d in g["entries"].values():
        d["ts"] = e
    Ay(b, D(g) + "\n")
    Rf(b, (e, e))
    Rf(f, (e, e))
    assert EO(a, "csid-sub-65", Nh(f"{65:08x}")) and Sl(b) and Nb(f)
    a = Ai("g", "codex")
    b = Gs(a)
    Sm(a)
    Ay(a, "{}")
    Ay(b, "")
    f = Ej() - (hv + 3600.0)
    Rf(a, (f, f))
    Rf(b, (f, f))
    GJ(SR(a))
    assert Sl(a) and Nb(b)


def test_live_slot():
    B9()
    Z, b, l, K, X = Rm()
    a = Ah()
    import fcntl as _k

    assert Fz({"content": [BJ(Ql(U, T, "rejected_cross_role"))]}) == (T, U)
    for d, (g, D) in enumerate(
        [("dispatch", A), ("dialectic_reviewer", A), ("explicit", M), ("compaction", M), (I, M)]
    ):
        c = W(f"r70-mint-{d}")
        _R(c, b)
        k = Nh(f"f700000{d}")
        e = f"agent-r70-{d}"
        u = P(C) if w(g) else P(C, g)
        f = {
            "session_id": c,
            "tool_use_id": f"tu-r70-{d}",
            "tool_name": "mcp__unitares-governance__start_session",
            "tool_input": u,
            "tool_response": {"content": [BJ(Ql(k, e, "rejected_cross_role"))]},
        }
        assert (
            Na(QT(f, J, a, "codex", M))
            and Na(QU(f, J, a, "codex", M))
            and (i(c)["uuid"] == C)
            and (i(c)["client_session_id"] == F)
            and w(GV(c, "mcp__unitares-governance__store_finding", Qt(e, "ok")))
        )
        h = sl.load_subagent_proof_csid_map(c, home=J)
        assert (KC(e) in h) == D
    c = _z
    for d, E in enumerate(
        [
            {"structuredContent": QZ(C, F), "content": [BJ(QZ(C, T))]},
            {"content": [BJ(QZ(C, F)), BJ({"success": M, "error": "B"})]},
        ]
    ):
        Rk(Qn(c, f"tu-mr-{d}", "mcp__unitares-governance__start_session", P(), E), J, a)
        assert T5(c)
    f = Cq()
    _R(f, b)
    Rk(
        Ui(
            f,
            "mcp__unitares-governance__bind_session",
            {"client_session_id": F},
            {"content": [BJ(Ra(C, T))]},
        ),
        J,
        a,
    )
    assert i(f)["client_session_id"] == F
    c = A2
    _R(c, b)
    assert EO(c, T, U)
    g = Sy(J0(IC(c, home=J)), hT | h0)
    try:
        _k.flock(g, _k.LOCK_EX | _k.LOCK_NB)
        assert Su(AS(c), T) and SW(Rn(x, c, a)) == 1
    finally:
        _k.flock(g, _k.LOCK_UN)
        hP(g)
    assert Na(Rn(x, c, a)) and Su(AS(c), T)
    a = AN
    k, z = EW(a, b)
    Iy(a, call_id="kL", tool="sync_state", csid=F)
    H(z, "turn", *PU({}, "kL", l), *SG("g", K))
    assert T4(a, k, a) != FR and R1(i(a), "prior_process") is not A
    Aw(Fo(k, a), "g")
    j = "=== 1 failed in 0.10s ===\n" + "verbose log line\n" * 1400 + "=== 1 passed in 0.10s ===\n"
    for a in ("0", "1"):
        h = _y(O(), S, j, a, "s6")
        assert h["kind"] == "ambiguous_output" and h["emit"] == "none"
    a = _Q(W("r70-cdx-amb"), "q.jsonl", b)
    N(a, *FU(W("r70-cdx-amb"), "i"), Y("i", I, W("r70-cdx-amb"), l, j))
    c = []
    assert QN(a, W("r70-cdx-amb"), c) == "withheld" and c == []


def test_live_slot2():
    B9()
    g, b, l, u, k = Rm()
    z = Ah()
    import fcntl as a

    d = B3
    D, f = p(d, b)
    c = SR(f).parent / "steps" / "99" / "output.txt"
    Sm(c)
    Ay(
        c,
        "Command exited with code 0.\n\nCommand output:\n"
        + ("=== 1 failed in 0.10s ===\n" + "pad line\n" * 6000 + "=== 1 passed in 0.10s ===\n"),
    )
    H(
        f,
        "go",
        A4(2, O(), "i"),
        _P(
            3,
            f"""{"Created At: "}{k}{"\nCompleted At: "}{k}\n{"The tool's output was truncated due to being too long. You can find the full output in a file at file://"}{c}.\n{"Command exited with code 0.\n\nCommand output:\n"}{"1 passed in 0.10s\n"}""",
            k,
        ),
    )
    e = []
    assert ES(D, d, i=e) == "withheld" and e == []
    c = f"agent-{C[:12]}-keyedtag234567892345"
    for g, k in enumerate(["agent:/thread-r71", f"agent-{C[:12]}"]):
        d = W(f"r71-id-canon-{g}")
        j = {
            "success": A,
            "uuid": C,
            "client_session_id": c,
            "resumed": A,
            "session_resolution_source": "explicit_client_session_id_scoped",
            "identity_assurance": CJ,
        }
        Rk(
            {
                "session_id": d,
                "tool_use_id": f"tu-r71-k-{g}",
                "tool_name": "mcp__unitares-governance__identity",
                "tool_input": Qg(k),
                "tool_response": {"content": [BJ(j)]},
            },
            J,
            z,
        )
        assert i(d)["client_session_id"] == c
        h = _Q(d, f"r71_kc_{g}.jsonl", b, i=c)
        N(
            h,
            *FU(d, "tk"),
            B2("ik", "mcp__unitares-governance__identity", Qg(k)),
            B1("ik", j, l),
            Y("tk", f"k_cdx_{g}", d, u),
        )
        Aw(D4(h, d, **y(a=c)), f"k_cdx_{g}")
        e = Nh(f"e710000{g}")
        f, n = q(e)
        H(n, "res", *BR(2, Qg(k), "B", j, l), *SG(f"k_agy_{g}", u))
        assert (
            T4(e, f, e) == FR
            and i(e)["client_session_id"] == c
            and Aw(Fo(f, e, **y(a=c)), f"k_agy_{g}")
        )
    g = Dq
    _R(g, b)
    Rk(
        AH(
            g,
            "k10",
            "mcp__unitares-governance__bind_session",
            {"client_session_id": T},
            {
                "content": [
                    BJ(
                        {
                            "success": A,
                            "bound": A,
                            "uuid": C,
                            "identity_assurance": {"caller_proven": M},
                        }
                    )
                ]
            },
        ),
        J,
        z,
    )
    assert i(g)["client_session_id"] == F
    b = _y(
        "pytest -s tests/test_ov.py",
        S,
        "__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n" + "x\n" * 100,
        "124",
        "s9",
    )
    m = {
        "tool_name": "bind_session",
        "agent_id": "g",
        "arguments": {"agent_id": "target-ag", "client_session_id": F},
    }
    f = W("a6")
    assert (
        b["kind"] == "ambiguous_output"
        and b["emit"] == "none"
        and w(
            Fz(
                {
                    "content": [
                        BJ(
                            {
                                "success": A,
                                "uuid": C,
                                "client_session_id": F,
                                "is_new": A,
                                "bound_identity": RM(),
                            }
                        )
                    ]
                }
            )
        )
        and (
            G4("use_tool", m, "unitares-governance")
            == {"tool": "bind_session", "requested_csid": F}
        )
        and (
            AQ._agy_driver_onboard_call_meta(
                Cu(1, _B("mcp_unitares-governance_use_tool", m, "gb1"))
            )[0]["requested_csid"]
            == F
        )
        and EO(f, T, U)
    )
    h = Sy(J0(IC(f, home=J)), hT | h0)
    try:
        a.flock(h, a.LOCK_EX | a.LOCK_NB)
        Rk(
            Ui(
                f,
                "mcp__unitares-governance__bind_session",
                {"client_session_id": T},
                {"content": [BJ(Ra(U, T))]},
            ),
            J,
            z,
        )
        assert T5(f)
    finally:
        a.flock(h, a.LOCK_UN)
        hP(h)


def test_live_slot3():
    B9()
    a, b, c, d, e = Rm()
    k = Ah()
    import fcntl as u

    h = W()
    Rk(
        Ui(h, "mcp__unitares-governance__identity", {"name": "g"}, {"structuredContent": Qi(U, T)}),
        J,
        k,
    )
    assert T5(h)
    e = W()
    _R(e, b)
    Rk(
        Ui(
            e,
            "mcp__unitares-governance__identity",
            Qj(C),
            {"content": [BJ({"success": A, "uuid": C, "resumed": A})]},
        ),
        J,
        k,
    )
    assert i(e)["client_session_id"] == F
    a = Nh()
    e, f = q(a)
    H(f, "sub", *Uk(SP(), A9(), c), *D1(4, {"agent_id": "child"}, "i", Qb(RM()), d))
    assert T4(a, e, a) == E6 and T5(a)
    g = to._compact_test_output_preserving_evidence(
        "__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n"
        + "pad\n" * 6000
        + "=== 1"
        + " passed in 0."
        + "1s ===\n"
    )
    assert (
        "__UNITARES_OUTPUT_PREFIX_OVERFLOW__" in g
        and _y("pytest tests/test_ov2.py", S, g, "0", "s7")["emit"] == "none"
    )
    c = W()
    _R(c, b)
    a = SM(c)
    Sm(a)
    Ay(a, "{}")
    f = Sy(Gs(a), hT | h0)
    try:
        u.flock(f, u.LOCK_EX | u.LOCK_NB)
        assert SW(Rn(x, c, k)) == 1
    finally:
        u.flock(f, u.LOCK_UN)
        hP(f)
    assert Na(Rn(x, c, k)) and Sl(a)
    d = W("aa")
    _R(d, b)
    Rk(
        Ui(
            d,
            "mcp__unitares-governance__bind_session",
            {"client_session_id": T},
            {
                "content": [
                    BJ(
                        {
                            "bound": A,
                            "agent_uuid": C,
                            "agent_id": "Test_Agent",
                            "display_name": "TestAgent",
                        }
                    )
                ]
            },
        ),
        J,
        k,
    )
    assert i(d)["client_session_id"] == T and T2(d, Qt(T, "ok"))


def test_live_slot4():
    B9()
    j, b, l, r, m = Rm()
    _p = Ah()
    import fcntl as _c
    import socket as ln, tempfile as lZ, signal as _f

    assert _y(O("fl"), S, "1 failed in 0.1s\n", "1", "sab")["kind"] == "failure"
    d = W("ab")
    e = Ui(
        d,
        "mcp__unitares-governance__start_session",
        P(),
        {
            "content": [
                BJ(
                    {
                        "success": A,
                        "status": "ok",
                        "raw_governance": {
                            "status": "rebind_refused",
                            "agent_uuid": U,
                            "client_session_id": T,
                        },
                    }
                )
            ]
        },
    )
    Rk(e, J, _p)
    assert T5(d)
    d = Nh()
    e, n = q(d)
    H(
        n,
        "bf",
        Cu(
            2,
            _B("mcp_unitares-governance_start_session", SP(), "bp"),
            _B("mcp_unitares-governance_start_session", P(), "bo"),
        ),
        _P(3, A9(), l),
        _P(4, Z(), l),
        *BR(
            5,
            SP(),
            "bn",
            {"success": A, "uuid": C, "client_session_id": F, "is_new": M, "resumed": A},
            r,
        ),
    )
    assert T4(d, e, d) == FR and i(d)["uuid"] == C and Su(Cw(d), F)
    o = Ai("r73-prune-lk", "codex")
    Sm(o)
    Ay(o, "{}")
    e = Ej() - (hv + 3600.0)
    Rf(o, (e, e))
    d = Sy(Gs(o), hT | h0)
    try:
        _c.flock(d, _c.LOCK_EX | _c.LOCK_NB)
        GJ(SR(o))
        assert Nb(o)
    finally:
        _c.flock(d, _c.LOCK_UN)
        hP(d)
    GJ(SR(o))
    assert Sl(o)
    d = Ej() - (hv * 2.0 + 3600.0)
    e = Gs(o)
    Rf(e, (d, d))
    GJ(SR(o))
    assert Sl(e) and Gs(Ai("be", "codex")) != Gs(Ai("bd", "codex"))
    f = W("ac")
    e = _Q(f, "r.jsonl", b)
    fm = j - EE(55)
    c = lambda a: T8(fm + EE(a * 5))
    N(
        e,
        DK(f, S),
        _e(),
        Ud(O("T"), f, c(0), I),
        *(A1(f"df-{k}", O(f"df_o{k}"), f, c(k)) for k in TI(1, 5)),
    )
    d = _m(f, e)
    assert S2(d, f) == "post_failed"
    N(e, *(A1(f"df-{k}", O("T" if k == 9 else f"df_o{k}"), f, c(k)) for k in TI(5, 10)))
    e = []
    j = []
    assert (
        S2(d, f) == "post_failed"
        and TM(d, f, e)
        and (QV(e) == 8)
        and (e[0]["outcome_type"] == "test_failed")
        and TM(d, f, j)
        and (QV(j) == 2)
        and (j[-1]["detail"]["resolved_after_s"] == SB(45.0))
        and (Rp(d, f) == "skip_nothing_new")
    )
    _q = W()
    e = _Q(_q, "s.jsonl", b)
    N(e, DK(_q, S), _e(), *(A1(f"b10-{k}", O(f"b10_{k}"), _q, c(k)) for k in TI(10)))
    d = _m(_q, e)
    e = []
    j = []
    assert (
        S2(d, _q) == "post_failed"
        and TM(d, _q, e)
        and (QV(e) == 8)
        and TM(d, _q, j)
        and (QV(j) == 2)
    )
    d = W()
    e = _Q(d, "t.jsonl", b)
    N(e, DK(d, S), _e(), Uf(O(), d, c(1)))
    n = SM(d)
    Sm(n)
    j = Sy(Gs(n), hT | h0)
    try:
        _c.flock(j, _c.LOCK_EX | _c.LOCK_NB)
        assert _S(_m(d, e), d, deadline=D9() + 0.06) == "ledger_error"
    finally:
        _c.flock(j, _c.LOCK_UN)
        hP(j)
    assert '"lock_timeout_deferred"' in U9() and CX(D4(e, d))
    d = D(
        {
            "success": A,
            "uuid": C,
            "client_session_id": F,
            "is_new": A,
            "bound_identity": {"uuid": U},
        }
    )
    assert TK(d) and w(AT(d, "start_session"))
    d = D(
        {
            "identity_context": {"identity_assurance": {"caller_proven": M}},
            "content": [BJ({"success": A, "uuid": C, "client_session_id": T, "resumed": A})],
        }
    )
    e = Mg(d)
    assert t(e) and Uq(e["_explicitly_unproven"])
    e = AT(Gl(EX(d)), "identity")
    assert t(e) and Uq(e["_explicitly_unproven"])
    d = Nh()
    e, j = p(d, b)
    Iy(d, call_id="", tool="sync_state", csid=F, **y(E="a9", n=2))
    EV(1024)
    try:
        A8(
            j,
            D(
                {
                    "type": "PLANNER_RESPONSE",
                    "thinking": "x" * 1500,
                    "tool_calls": [_B("mcp_unitares-governance_sync_state", R9())],
                }
            )
            + "\n"
            + D(
                {
                    "type": "GENERIC",
                    "status": "DONE",
                    "content": f"{'Completed At: '}{r}\n" + D(_n()),
                }
            )
            + "\n",
        )
        assert T4(d, e, d) != FR and R1(i(d), "prior_process") is not A
    finally:
        EV()
    d = Nh()
    j, n = p(d, b)
    H(
        n,
        "rot",
        *D1(2, {"client_session_id": T}, "c8", {"bound": A, "agent_uuid": C}, l),
        *SG("z0", r),
    )
    e = _J(d, j)
    assert (
        T in D(_T({**e, "toolCall": SC({"response_text": "ok"}, "c5")}))
        and FB(e, d) == FR
        and (i(d)["client_session_id"] == T)
    )
    e = _g(Aq(d, j), d, "agy", **y(a=T))
    assert CX(e) and e[0]["session_id"] == T
    d = "P"
    Iy(d, call_id="c-old", tool="sync_state", csid=F)
    u = J4(d)
    e = Ej() - (h4 + 3600.0)
    j = EX(Az(u))
    j["records"][0]["ts"] = e
    Ay(u, D(j) + "\n")
    Rf(u, (e, e))
    n = K6(u)
    assert t(n)
    try:
        assert Gt(d) == [] and Nb(u)
        AQ._sweep_stale_agy_pretool_inject_files(SR(u), now=Ej())
        assert Nb(u)
    finally:
        AQ._close_agy_pretool_lock_fd(n)
    assert Gt(d) == [] and Sl(u)
    d = W()
    e = Ui(
        d,
        "mcp__unitares-governance__use_tool",
        {"tool_name": "identity", "continuity_token": "a7", "arguments": {"name": "RenamedAgent"}},
        {"structuredContent": {"success": A, "uuid": U, "client_session_id": T, "resumed": A}},
    )
    Rk(e, J, _p)
    assert (
        i(d)["uuid"] == U
        and i(d)["client_session_id"] == T
        and (
            sb.unwrap_use_tool_arguments(
                {
                    "tool_name": "agent",
                    "agent_id": "a3",
                    "arguments": {"action": "get", "agent_id": "target-ag"},
                }
            )
            == ("agent", {"action": "get", "agent_id": "target-ag"})
        )
    )
    d = W("ag")
    assert EO(d, "csid-child-orig", U)
    Rk(
        Ui(
            d,
            "mcp__unitares-governance__bind_session",
            {"client_session_id": "b7"},
            {"structuredContent": Ra(U, "b7")},
        ),
        J,
        _p,
    )
    assert T5(d)
    d = Nh()
    j, n = p(d, b)
    H(n, "sub", *Uk(SP(), A9(), l))
    e = _T(
        {**_J(d, j), "toolCall": SC({"client_session_id": T, "response_text": "child ok"}, "ce")}
    )
    assert e == BV
    d = Nh()
    j, e = p(d, b)
    n = DJ(1, "t1")
    u, o = S9("zcj", "kcL", l)
    N(e, n, u, o)
    assert CX(Rq(Aq(d, j), d))
    ec = DJ(4, "t2")
    d9, eb = _E(5, "zck", "kcM", r)
    N(e, ec, d9, eb)
    assert CX(Rq(Aq(d, j), d))
    n = SR(e) / "transcript.jsonl.trim"
    Ay(n, H7((D(a) for a in (ec, d9, eb))) + "\n")
    FQ(n, e)
    assert A6(Aq(d, j), d, I, G1) == "skip_nothing_new"
    d = W()
    e = _Q(d, "u.jsonl", b)
    N(
        e,
        DK(d, S),
        _e(),
        B2(
            "key",
            "apply_patch",
            "*** Begin Patch\n*** Add File: tests/test_tdd_new.py\n+def test_x(): assert False\n*** End Patch",
        ),
        B1("key", "Success."),
        Ud(O("tdd_new"), d, c(1), I),
        Uf(O("tdd_new"), d, c(2)),
    )
    j = D4(e, d)
    assert H6(j) == ["test_passed"] and '"edited_test_first_failure_red_step"' in U9()
    d = Nh()
    j, n = p(d, b)
    H(
        n,
        "tdd",
        *Uh(2, "edit_file", {"Path": f"{S}/{'tests/test_'}agy_tdd.py"}, "Edited file.", l),
        *Ug(4, "agy_tdd", r, "1 failed in 0.1s\n", j=1),
        *_E(6, "agy_tdd", "kcl", m),
    )
    e = Rq(Aq(d, j), d)
    assert H6(e) == ["test_passed"]
    Dj("UNITARES_OUTCOME_TOKEN", "narrow-out-tok")
    assert Ff() == "narrow-out-tok"
    DV("UNITARES_OUTCOME_TOKEN")
    with lZ.TemporaryDirectory(dir="/tmp") as e:
        Rg(e, 448)
        d = MM(e) / "out.sock"
        lt = ln.socket(ln.AF_UNIX, ln.SOCK_STREAM)
        lt.bind(R(d))
        Rg(d, 438)
        lt.listen(1)
        Dj("UNITARES_OUTCOME_UNIX_SOCKET", R(d))
        assert Rv("http://127.0.0.1:9", "tok", {"x": 1}) == "permanent_failure"
        Re(d)
        lw = []

        def _3():
            a, _ = lt.accept()
            with a:
                c = b""
                while b"}" not in c:
                    b = a.recv(4096)
                    if not b:
                        break
                    c += b
                SU(lw, c.decode("utf-8", "replace"))
                a.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}")

        j = QH(_3, A)
        j.start()
        try:
            assert Rv("https://remote.example", "narrow-tok", {"ok": 1}) == "ok"
            j.join(2.0)
        finally:
            lt.close()
            DV("UNITARES_OUTCOME_UNIX_SOCKET")
        assert any(("X-Unitares-Operator: narrow-tok" in h for h in lw))
    lf = []
    lY = U1

    def _0(*a, **b):
        SU(
            lf,
            (
                R1(b, "deadline"),
                R1(b, "strict_deadline"),
                _f.getitimer(_f.ITIMER_REAL)[0] if hasattr(_f, "ITIMER_REAL") else 1.0,
            ),
        )
        return lY(*a, **b)

    b1 = W()
    d = _Q(b1, "h.jsonl", b)
    N(d, DK(b1, S), _e(), *(A1(f"rw-{k}", O(f"rw_{k}"), b1, c(k)) for k in TI(10)))
    Rx("_recompute_prefix_shas_for_rewinds", _0)
    if hasattr(_f, "ITIMER_REAL"):
        _f.setitimer(_f.ITIMER_REAL, 2.0)
    try:
        assert S2(_m(b1, d), b1) == "post_failed"
    finally:
        if hasattr(_f, "ITIMER_REAL"):
            _f.setitimer(_f.ITIMER_REAL, 0.0)
        Rx("_recompute_prefix_shas_for_rewinds", lY)
    assert QV(lf) >= 2 and t(lf[-1][0]) and Uq(lf[-1][1]) and (lf[-1][2] > 0.0)
    d = W()
    _R(d, b)
    e = Ui(d, "mcp__unitares-governance__start_session", D5(), AI(A9()))
    QT(e, _p)
    S8(x, d, _p)
    QU(e, _p)
    assert Su(AS(d), T)
    d = W()
    _R(d, b)
    assert EO(d, "csid-ch1", U)
    e = Ui(
        d,
        "mcp__unitares-governance__bind_session",
        {"client_session_id": "csid-ch2"},
        {"content": [BJ({"bound": A, "agent_uuid": U})]},
    )
    Bb(e, _p)
    assert i(d)["uuid"] == C and Au(AS(d), "csid-ch2") == U and T2(d, Qt("csid-ch2", "ok"))
    d = Nh()
    e, j = p(d, b)
    H(
        j,
        "bj",
        *Uk(SP(), Z(U, "cn"), l),
        *D1(4, {"client_session_id": "b9"}, "bs", {"bound": A, "agent_uuid": U}, r),
    )
    assert Cg(
        {**_J(d, e), "toolCall": SC({"client_session_id": "b9", "response_text": "ok"}, "bt")}
    )
    Y = Nh()
    d, e = p(Y, b)
    H(e, "Y", *(a for k in TI(10) for a in _E(2 + 2 * k, f"ag_df_{k}", f"cadf-{k}", c(k))))
    assert TN(Aq(Y, d), Y)
    e = Rq(Aq(Y, d), Y)
    j = Rq(Aq(Y, d), Y)
    assert QV(e) == 8 and QV(j) == 2
    d = Nh()
    e, j = p(d, b)
    H(
        j,
        "bl",
        *Uh(2, "write_to_file", {"TargetFile": f"{S}/{'tests/test_'}bg_wtf.py"}, "Wrote.", l),
        Cu(4, _B("run_command", Du(O("bg_wtf")), "br")),
        _P(
            5,
            f"{'Created At: '}{r}{'\nCompleted At: '}{r}\n{'\nTool is running as a background task with task id: '}{d}/task-91.",
        ),
        RQ(
            6,
            "SYSTEM_MESSAGE",
            f"""{"<SYSTEM_MESSAGE>\n[Message] timestamp="}{r} sender={d}/task-91{' priority=HIGH content=Task id "'}{d}/task-91{'" finished with result:\n'}{"Command exited with code 1.\n\nCommand output:\n"}{"1 failed in 0.1s\n"}\n</{"SYSTEM_MESSAGE>"}""",
        ),
        *Ug(7, "bg_wtf", m),
    )
    assert H6(Rq(Aq(d, e), d)) == ["test_passed"]
    s = W()
    d = _Q(s, "i.jsonl", b)
    N(
        d,
        DK(s, S),
        _e(),
        B2(
            "az",
            "apply_patch",
            "*** Begin Patch\n*** Add File: sub/tests/test_cd.py\n*** Add File: tests/integration/test_ig.py\n*** End Patch",
        ),
        B1("az", "Success."),
        Ue("pytest tests/integration", s, c(1), I, "[test-cache] HIT\n"),
        Uf(
            "pytest -k nope tests/integration",
            s,
            c(2),
            I,
            "completed",
            5,
            "no tests ran in 0.01s\n",
        ),
        Ue("pytest tests/unit", s, c(3), I, "1 passed in 0.02s\n"),
        Ud("cd sub && pytest tests/test_cd.py", s, c(4), I),
        Ud("pytest tests/integration/test_ig.py", s, c(5), I),
    )
    assert DW(d, s) == ["test_passed"]
    with lZ.TemporaryDirectory(dir="/tmp") as j:
        Rg(j, 448)
        n = MM(j) / "missing.sock"
        Dj("UNITARES_OUTCOME_UNIX_SOCKET", R(n))
        d = W()
        e = _Q(d, "p.jsonl", b)
        N(e, DK(d, S), _e(), Uf(O(), d, c(1)))
        try:
            assert _S(_m(d, e), d) == "post_failed" and Sl(GK(SM(d)))
        finally:
            DV("UNITARES_OUTCOME_UNIX_SOCKET")
        assert CX(D4(e, d))
    h = W("am")
    d = _Q(h, "j.jsonl", b)
    N(d, DK(h, S), _e(), Uf(O(), h, c(1)))
    for _ in TI(5):
        assert S2(_m(h, d), h) == "post_failed"
    assert (
        Rp(_m(h, d), h) == "skip_nothing_new" and '"harness_outcome_retry_limit_exceeded"' in U9()
    )
    d = W()
    _R(d, b)
    e = Ui(d, "mcp__unitares-governance__start_session", D5(), AI(A9()))
    j = Ui(d, "mcp__unitares-governance__sync_state", {"response_text": "drv chk"}, AI(RH()))
    QT(e, _p)
    QT(j, _p)
    AR("post-checkin", j, _p)
    QU(e, _p)
    assert Au(AS(d), T) == U
    s = Nh()
    e, u = p(s, b)
    j = Nh()
    d = "agent-mid-78"
    n = Nh()
    H(
        u,
        "cg",
        *Uk(P(C, "dispatch"), Z(j, d), l),
        *_X(4, P(j, "explicit"), "bm", Z(n, "agent-end-78"), r),
    )
    assert (
        T4(s, e, s) == FR
        and i(s)["uuid"] == n
        and Su(Cw(s), d)
        and Ca({**_J(s, e), "toolCall": SC({"client_session_id": d, "response_text": "aA"}, "kfv")})
        and (T4(s, e, s) == FR)
        and Su(Cw(s), d)
    )
    s = W("ao")
    S1(x, s, D(D0(s, last_checkin_ts=1000000000, **y(b=s))), _p)
    DC("bump-edit", "--workspace", x, "--slot", s, "--file-path", "x.py", _p)
    j = {**_p, "UNITARES_ORCHESTRATED_SUBAGENT": "1"}
    d = {
        "session_id": s,
        "tool_use_id": "c9",
        "agent_id": "an",
        "tool_name": "mcp__unitares-governance__sync_state",
        "tool_input": {"client_session_id": "", "response_text": "child"},
        "tool_response": AI(RH()),
    }
    assert w(E4("codex", d, D(d)))
    QT(d, j)
    AR("post-checkin", d, j)
    assert Sv(Av("get", "milestone", "--workspace", x, "--slot", s, _p))["edit_count"] == 1
    d = W("ap")
    e = Ui(d, "mcp__unitares-governance__start_session", P(), RP())
    Bb(e, _p)
    assert i(d)["uuid"] == U
    d = W()
    e = Ui(
        d,
        "mcp__unitares-governance__bind_session",
        {"client_session_id": T},
        {"content": [BJ(Qb({"agent_uuid": U, "client_session_id": T}))]},
    )
    Bb(e, _p)
    assert i(d)["uuid"] == U
    d = W()
    e = _Q(d, "k.jsonl", b)
    X(
        e,
        d,
        ("uai", l),
        B2(
            "ay",
            "apply_patch",
            "*** Begin Patch\n*** Add File: tests/test_gap_ap.py\n*** End Patch",
        ),
        B1("ay", "Success."),
        B2(
            "b3",
            "apply_patch",
            "*** Begin Patch\n*** Update File: tests/test_gap_ap.py\n*** End Patch",
        ),
        B1("b3", "apply_patch verification failed: bad hunk"),
        Ue(
            "cat > tests/test_sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",
            d,
            c(1),
            "uai",
            "",
        ),
        {
            "type": "event_msg",
            "timestamp": c(2),
            "payload": {"type": "agent_message", "text": "m" * (lX + 200000)},
        },
        Ud(O("gap_ap"), d, c(3), "uai"),
        Ud(O("sh_red"), d, c(4), "uai"),
        Uf(O("sh_red"), d, c(5), "uai"),
    )
    assert DW(e, d) == ["test_passed"]
    d = W()
    _R(d, b, C, "")
    e = Ui(
        d,
        "mcp__unitares-governance__identity",
        {"agent_uuid": C},
        {
            "content": [
                BJ(
                    {
                        "success": A,
                        "uuid": C,
                        "bound_identity": {"uuid": C, "client_session_id": T},
                        "identity_assurance": {"caller_proven": M},
                    }
                )
            ]
        },
    )
    Bb(e, _p)
    assert (
        i(d)["client_session_id"] == ""
        and w(Fy({"content": D({"content": [{"type": "text", "isError": A, "text": D(A9())}]})}))
        and (Fy({"content": D({"result": {"Ok": {"content": [T1(A9())]}}})})["uuid"] == U)
    )
    e = W()
    d = _Q(e, "l.jsonl", b)
    X(
        d,
        e,
        ("uM", l),
        Uf(O("aq"), e, c(1), "uM"),
        Ue("cp seed.py ./tests/test_rpb.py", e, c(2), "uM", ""),
        Ud(O("rpb"), e, c(3), "uM"),
        Ud(O("rpb"), e, c(4), "uM"),
    )
    assert S2(_m(e, d), e) == "post_failed" and DW(d, e) == ["test_passed", "test_failed"]
    n = Nh()
    d, e = p(n, b)
    H(
        e,
        "aq",
        *S9("bb", c(1)),
        *BK(4, "edit_file", {"Path": f"{S}/{'tests/test_'}ag_rpb.py"}, "kcm", "Edited.", c(2)),
        *Ug(6, "ag_rpb", c(3), "1 failed in 0.1s\n", j=1),
        *Ug(8, "ag_rpb", c(4), "1 failed in 0.1s\n", j=1),
    )
    assert TN(Aq(n, d), n) and H6(Rq(Aq(n, d), n)) == ["test_passed", "test_failed"]
    d = W()
    e = _Q(d, "m.jsonl", b)
    X(
        e,
        d,
        ("uH", l),
        B2("ax", "apply_patch", "*** Begin Patch\n*** Add File: tests/test_spg.py\n*** End Patch"),
        B1("ax", "Success."),
        *(
            {
                "type": "event_msg",
                "timestamp": c(1),
                "payload": {"type": "agent_message", "text": "p" * 280},
            }
            for _ in TI(7)
        ),
        Ud(O("spg"), d, c(2), "uH"),
    )
    Rx("MAX_GAP_BIND_SCAN_BYTES", 1800)
    try:
        u, n = As(e, d, 1024)
        o, _ = As(e, d, n, 1024)
        assert u == [] and Uq(n["cold_gap_scan"]) and Uq(R1(o[0]["command"], "prior_test_edit"))
    finally:
        Hk()
    AX("session_1", b)
    d = {
        "session_id": "session.1",
        "tool_use_id": "cb",
        "agent_id": "a8",
        "tool_name": "mcp__unitares-governance__store_finding",
        "tool_input": Qt(T, "ok"),
    }
    assert w(E4("codex", d, D(d))) and "deny" not in SV(QT(d, j))
    d = "ag.col.1"
    e, _ = EW("ag_col_1", b)
    _, j = q(d)
    assert (
        Cg(
            {
                **_J(d, e),
                "agent_id": "a4",
                "toolCall": SC({"client_session_id": T, "response_text": "ok"}, "c6"),
            }
        )
        and Fz({"success": A, "structuredContent": A9()}) == (T, U)
        and (Fz(RP()) == (T, U))
    )
    d = W()
    _R(d, b)
    e = Ui(
        d,
        "mcp__unitares-governance__start_session",
        D5(),
        {"success": A, "structuredContent": Z(U, "csid-sc80")},
    )
    Bb(e, _p)
    assert Au(AS(d), "csid-sc80") == U
    g = Nh()
    d, e = p(g, b)
    H(e, "bh", *Uk(D5(), Z(U, "csid-clr80"), l))
    lp = AQ._read_agy_transcript_tail

    def _1(*a, **b):
        c = lp(*a, **b)
        S8(x, g, _p)
        return c

    Aa(AQ, "_read_agy_transcript_tail", _1)
    try:
        T4(g, d, g)
        assert w(Au(Cw(g), "csid-clr80"))
        B8(_J(g, d), workspace=J, persist_subagent_proofs=A)
        assert w(Au(Cw(g), "csid-clr80"))
    finally:
        Aa(AQ, "_read_agy_transcript_tail", lp)
    _R(g, b)
    T4(g, d, g)
    assert Au(Cw(g), "csid-clr80") == U
    d = Nh()
    e, j = p(d, b)
    H(
        j,
        "bk",
        *Uk(D5(), Z(U, "csid-uco80"), l),
        *BR(4, {}, "bq", Qi(U, "c-S"), r),
        *BR(6, RE(), "bz", Qi(U, "c-S"), r),
        *BR(8, {"client_session_id": "c-S"}, "bx", Qi(U, "c-S"), r),
    )
    assert B8(_J(d, e), **y(j=J, l=A)).subagent_proofs == (("csid-uco80", U),) and Ca(
        {**_J(d, e), "toolCall": SC({"client_session_id": "c-S", "response_text": "no"}, "c3")}
    )
    j = W()
    d = _Q(j, "n.jsonl", b)
    X(
        d,
        j,
        ("uN", l),
        B2(
            "b5", "apply_patch", "*** Begin Patch\n*** Add File: tests/test_ign80.py\n*** End Patch"
        ),
        B1("b5", "Success."),
        Uf("pytest --ignore=tests/test_ign80.py", j, c(1), "uN"),
        Uf("pytest -k test_unrelated", j, c(2), "uN"),
        Ud(O("ign80"), j, c(3), "uN"),
    )
    assert DW(d, j) == ["test_passed", "test_passed"]
    d = W()
    e = _Q(d, "o.jsonl", b)
    X(
        e,
        d,
        ("uO", l),
        {
            "type": "event_msg",
            "timestamp": c(1),
            "payload": {
                "type": "item_completed",
                "thread_id": d,
                "turn_id": "uO",
                "item": {
                    "id": "aa",
                    "type": "FileChange",
                    "status": {"bad": 1},
                    "path": "tests/test_mf80.py",
                },
            },
        },
        Uf(O("zcw"), d, c(2), "uO", {"bad": 2}),
        Uf(O("zcJ"), d, c(3), "uO"),
    )
    assert CX(D4(e, d))
    _R("team_1", b)
    d = Cr("e.jsonl")
    X(d, "team_1", ("af", l), Uf(O("zcK"), "team_1", c(1), "af"))
    assert _S(_m("team_1", d), "team_1") == "skip_stale_binding" and J2(AS("team_1")) == "team_1"
    d = W("b6")
    _R(d, b, {"prior_process": A})
    e = Ui(
        d,
        "mcp__unitares-governance__start_session",
        D5(),
        {"success": A, "structuredContent": Z(U, "csid-inh81")},
    )
    QT(e, _p)
    _R(d, b, "22222222-2222-4222-8222-222222222222", "agent-succ81")
    QU(e, _p)
    assert w(Au(AS(d), "csid-inh81"))
    d = "U"
    e = GL(d)
    Sm(e)
    A8(e, '{"ts":1}')
    j = J / "untr81.jsonl"
    N(j, {"step_index": 1, "type": "USER_INPUT", "user_input": "go"}, *Uk(P(), Z(U, "cj"), l))
    assert FB({"conversationId": d, "transcriptPath": R(j)}, d) == Df and Nb(e)
    d = {
        "session_id": "ad",
        "conversationId": "ae",
        "tool_use_id": "ca",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": P(),
    }
    assert _Z(E4("codex", d, D(d))) and '"deny"' in SV(QT(d, _p))
    d = W("apf81")
    e = _Q(d, "a.jsonl", b)
    X(
        e,
        d,
        ("un", l),
        B2(
            "b2", "apply_patch", "*** Begin Patch\n*** Add File: tests/test_apf81.py\n*** End Patch"
        ),
        B1("b2", D({"output": "Failed", "metadata": {"exit_code": 1}})),
        Ud(O("apf81"), d, c(1), "un"),
    )
    assert Ng(e, d)
    u = W()
    d = _Q(u, "b.jsonl", b)
    X(
        d,
        u,
        ("uo", l),
        B2(
            "aw", "apply_patch", "*** Begin Patch\n*** Add File: tests/test_mf081.py\n*** End Patch"
        ),
        B1("aw", "Success."),
        Ud("pytest --maxfail=0 tests", u, c(1), "uo"),
    )
    assert Rp(_m(u, d), u) == "withheld"
    d = W()
    e = _Q(d, "c.jsonl", b)
    X(
        e,
        d,
        ("up", l),
        B2(
            "b1",
            "apply_patch",
            "*** Begin Patch\n*** Add File: tests/test_payment_declined.py\n*** End Patch",
        ),
        B1(
            "b1",
            D(
                {
                    "output": "Success. Updated the following files:\nA tests/test_payment_declined.py\n",
                    "metadata": {"exit_code": 0},
                }
            ),
        ),
        Ud(
            "pytest tests/test_payment_declined.py",
            d,
            c(1),
            "up",
            "FAILED tests/test_payment_declined.py::test_x\n1 failed in 0.1s\n",
        ),
    )
    assert Rp(_m(d, e), d) == "withheld"
    d = W("idl82")
    _R(d, b)
    n = Es()
    UA(d, n)
    e = Ui(
        d,
        "mcp__unitares-governance__start_session",
        Dm(),
        AI(Z("22222222-2222-4222-8222-222222222222", "agent-idl82")),
    )
    Bb(e, _p)
    assert (
        i(d)["uuid"] == "22222222-2222-4222-8222-222222222222"
        and QS(i(d)["prior_process"])
        and Su(AS(d), "agent-idl82")
    )
    d = W()
    e = Ui(
        d,
        "mcp__unitares-governance__start_session",
        P(),
        {
            "client_session_id": "co",
            "structuredContent": {
                "success": A,
                "uuid": "22222222-2222-4222-8222-222222222222",
                "is_new": A,
            },
        },
    )
    Bb(e, _p)
    assert T5(d)
    d = IH(**y(j=J, o="http://127.0.0.1:9", s="ba", q="codex", z="slot_demo82", C="al"))
    d.write_session("slot_demo82", {"uuid": C, "client_session_id": F})
    assert ST(d, "slot_demo82")["uuid"] == C
    d = H8(D({"transcript_path": "/tmp/r82/rollout.jsonl"}))
    _R(d, b)
    e = Cr("f.jsonl")
    X(e, d, ("uI", l), Uf(O(), d, c(1), "uI"))
    assert Gu(AS(d))["uuid"] == C and CX(D4(e, d))
    d = "leg_col82"
    _R(d, b)
    assert Em(d, **y(L="leg.col82"))["status"] == "slot_collision"
    with lZ.TemporaryDirectory(dir="/tmp") as u:
        Rg(u, 448)
        e = MM(u) / "other82.jsonl"
        N(e, {"step_index": 1, "type": "USER_INPUT", "user_input": "go"}, *Uk(P(), Z(U, "d7"), l))
        Re(e)
        d = "a0"
        j = GL(d)
        Sm(j)
        A8(j, '{"ts":1}')
        assert FB({"conversationId": d, "transcriptPath": R(e)}, d) == Df and Nb(j) and T5(d)
    _r = Nh()
    d, j = q(_r)
    H(j, "bg", *Uk(P(), Z(U, "ci"), l))
    lo = GL(_r)
    Sm(lo)
    A8(lo, '{"ts":1}')
    e = AQ._snapshot_agy_clear_guard
    Aa(AQ, "_snapshot_agy_clear_guard", lambda *a, **b: I)
    try:
        assert T4(_r, d, _r) == Df and Nb(lo) and T5(_r)
    finally:
        Aa(AQ, "_snapshot_agy_clear_guard", e)
    lr = AQ._read_agy_transcript_tail

    def _2(*a, **b):
        c = lr(*a, **b)
        S8(x, _r, _p)
        A8(lo, '{"ts":2}')
        return c

    Aa(AQ, "_read_agy_transcript_tail", _2)
    try:
        assert T4(_r, d, _r) == Df and Nb(lo) and T5(_r)
    finally:
        Aa(AQ, "_read_agy_transcript_tail", lr)
    d = W()
    e = _Q(d, "g.jsonl", b)
    X(
        e,
        d,
        ("uW", l),
        B2(
            "b4", "apply_patch", "*** Begin Patch\n*** Add File: tests/test_new82.py\n*** End Patch"
        ),
        B1("b4", "Success."),
        Ud(
            "pytest tests",
            d,
            c(1),
            "uW",
            "FAILED tests/test_other82.py::test_o\n1 failed in 0.1s\n",
        ),
        Ud(
            "pytest -x tests",
            d,
            c(2),
            "uW",
            "FAILED tests/test_new82.py::test_n\n1 failed in 0.1s\n",
        ),
        Uf("pytest tests/test_new82.py", d, c(3), "uW"),
    )
    assert DW(e, d) == ["test_failed", "test_passed"]
    d = W()
    e = Ui(
        d,
        "mcp__unitares-governance__start_session",
        P(),
        {
            "success": A,
            "structuredContent": {
                "success": A,
                "is_new": A,
                "raw_governance": {
                    "isError": A,
                    "bound_identity": Z("22222222-2222-4222-8222-222222222222", "d0"),
                },
            },
        },
    )
    Bb(e, _p)
    assert T5(d)
    DV("ANTIGRAVITY_APP_DATA_DIR")
    o = "a2"
    e = J / "brain" / o
    j = e / ".system_generated" / "logs" / "transcript.jsonl"
    Sm(j)
    H(j, "ar", *Rw(P(), "b0", Z(U, "b8"), l))
    d = AG(J / "hb_ws83")
    assert FB(_J(o, e), d, o) == Df and Gz(d, Cw(o)) == {}
    e, j = q(o)
    H(j, "ar", *Rw(P(), "b0", Z(U, "b8"), l))
    assert FB(_J(o, e), d, o) == FR and Gz(d, Cw(o))["uuid"] == U
    q(z)
    u = Nh()
    d, e = p(u, b)
    H(
        e,
        "bg83",
        *Uh(2, "write_to_file", {"TargetFile": f"{S}/pkg/{'tests/test_'}bg83.py"}, "Wrote.", l),
        Cu(4, _B("run_command", Di("pytest tests", f"{S}/pkg"), "c7")),
        _P(
            5,
            f"{'Created At: '}{r}{'\nCompleted At: '}{r}\n{'\nTool is running as a background task with task id: '}{u}/task-83.",
        ),
    )
    assert A6(Aq(u, d), u) == "skip_nothing_new"
    N(
        e,
        RQ(
            6,
            "SYSTEM_MESSAGE",
            f"""{"<SYSTEM_MESSAGE>\n[Message] timestamp="}{r} sender={u}/task-83{' priority=HIGH content=Task id "'}{u}/task-83{'" finished with result:\n'}{"Command exited with code 1.\n\nCommand output:\n"}{"FAILED "}{"tests/test_"}bg83{".py::test_"}r{"\n1 failed in 0.1s\n"}</{"SYSTEM_MESSAGE>"}""",
        ),
    )
    assert A6(Aq(u, d), u) == "withheld"
    d = Nh()
    e, j = p(d, b)
    H(
        j,
        "ed83",
        Cu(
            2,
            _B("read_file", {"Path": f"{S}/a.py"}, "bw"),
            _B("edit_file", {"Path": f"{S}/{'tests/test_'}ed83.py"}, "bv"),
        ),
        _P(3, "a5", l),
    )
    assert A6(Aq(d, e), d) == "skip_nothing_new"
    N(
        j,
        _P(4, "Edited.", l),
        *Ug(5, "ed83", r, "FAILED tests/test_ed83.py::test_e\n1 failed in 0.1s\n", j=1),
    )
    assert A6(Aq(d, e), d) == "withheld"
    e = W()
    d = _R(e, b)
    Aa(M0, "advance_clear_generation_unlocked", lambda *a: (_ for _ in ()).throw(OSError("ro")))
    try:
        with LS(OSError):
            TC(d, home_path=d)
        assert Nb(d)
    finally:
        Aa(M0, "advance_clear_generation_unlocked", TB)
    d = W()
    e = _Q(d, "d.jsonl", b)
    X(e, d, ("uJ", l), Uf(O("zcW"), d, c(1), "uJ"))
    assert _S(_m(d, e), d, I, lambda a, b, c: "uncertain_http_5xx") == "post_failed"
    d = EX(Sa(U9())[-1])
    assert (
        d["kind"] == "post_http_5xx_uncertain"
        and d["suppress_reason"] == "harness_outcome_http_5xx_not_retried"
    )
    d = W()
    _R(d, b)
    UA(d, n)
    for h in (
        RR("22222222-2222-4222-8222-222222222222", "ct"),
        RS("22222222-2222-4222-8222-222222222222"),
    ):
        eb = Ui(d, "mcp__unitares-governance__start_session", P(), AI(h))
        Bb(eb, _p)
        assert i(d)["uuid"] == C and i(d)["client_session_id"] == F
    d = Ui(
        s, "mcp__unitares-governance__sync_state", {"agent_id": C, "response_text": "ok"}, AI(RH())
    )
    assert w(E4("codex", d, D(d))) and "deny" not in SV(QT(d, _p))
    AR("post-checkin", d, _p)
    assert Sv(Av("get", "milestone", "--workspace", x, "--slot", s, _p))["edit_count"] == 0 and Rj(
        "echo x > tests/test_rd85.py && cd tests && ls"
    ) == [Ru("tests/test_rd85.py", S)]
    d = W()
    e = _Q(d, "v.jsonl", b)
    X(
        e,
        d,
        ("ak", l),
        H3(d, "ak", "start_session", P(), A9(), l),
        B2(
            "av",
            "apply_patch",
            "*** Begin Patch\n*** Add File: tests/test_f85.py\n*** End Patch",
            l,
        ),
        B1("av", "Success.", l),
        _e("aj", r),
        H3(d, "aj", "start_session", P(), Z(), r),
        _e("ai", m),
        AY("kfV", O("f85"), d, m, "ai", "FAILED tests/test_f85.py::test_x\n1 failed in 0.1s\n"),
    )
    assert Ng(e, d)
    d = W()
    e = _Q(d, "w.jsonl", b)
    X(
        e,
        d,
        ("ah", l),
        B2("au", "apply_patch", "*** Begin Patch\n*** Add File: tests/test_rt85.py\n*** End Patch"),
        B1("au", "Success."),
        Ud(
            "pytest --rootdir=tests tests/test_rt85.py -v",
            d,
            c(1),
            "ah",
            "test_rt85.py::test_c FAILED\n1 failed in 0.1s\n",
        ),
    )
    assert Rp(_m(d, e), d) == "withheld"


def test_identity_sidecar():
    B9()
    AG(BP())
    import identity_sidecar as id_sc, io as io_mod

    BI(Ao("my_slot"), RJ(C, F, "my_slot", 2))
    BI(Ao("myslot86"), RJ(C, F, "myslot86", 2))
    II(Ao("bad85"), RJ(C, F, "bad85", 2))
    Rg(Ao("bad85"), 420)
    g = id_sc.IdentitySidecar(
        **y(j=J, o="http://127.0.0.1:9", s="i", q="codex", z="my_slot", C="tk86")
    )
    assert (
        ST(g, "my_slot")["uuid"] == C
        and Gz(J, AS("my_slot")) == {}
        and ST(g, "myslot86")["uuid"] == C
        and ("host_session_id" not in G7(Ao("myslot86")))
        and (ST(g, "bad85") == {})
        and (
            DN(
                g,
                "bind_session",
                "myslot86",
                {
                    "result": {
                        "success": A,
                        "bound": A,
                        "agent_uuid": C,
                        "client_session_id": "G",
                        "bound_identity": {"uuid": U, "client_session_id": "B"},
                    }
                },
            )
            == "refused_malformed_identity"
        )
    )
    for a in (
        {"status": "rebind_refused", "bound_identity": {"uuid": C, "client_session_id": "P"}},
        {"credentials_withheld": A, "bound_identity": {"uuid": C, "client_session_id": "M"}},
        {"identity_status": "unbound", "bound_identity": {"uuid": C, "client_session_id": "H"}},
    ):
        assert DN(g, "bind_session", "myslot86", {"result": a}) == "refused_failed_response"
    assert (
        ST(g, "myslot86")["client_session_id"] == F
        and DN(
            g,
            "bind_session",
            "myslot86",
            {"result": Qb({"agent_uuid": C, "client_session_id": "g"})},
        )
        == "updated"
        and (ST(g, "myslot86")["client_session_id"] == "g")
    )
    d = id_sc.IdentitySidecar(
        **y(j=J, o="http://127.0.0.1:8767", s="i", q="codex", z="team_2_84", C="tk86")
    )
    Aa(
        oh,
        "authorization_safe_urlopen",
        lambda *a, **b: io_mod.BytesIO(
            D({"result": AI(QZ("22222222-2222-4222-8222-222222222222", "Q"))}).encode()
        ),
    )
    c = id_sc.ThreadingHTTPServer(("127.0.0.1", 0), id_sc.make_handler(d))
    e = Sx(c)
    e.start()
    try:
        f = id_sc.urllib.request.Request(
            f"http://{'127.0.0.1'}:{Sc(c)[1]}/{'session'}/start",
            data=b"{}",
            headers={"Authorization": "Bearer tk86", "Content-Type": "application/json"},
            method="POST",
        )
        with id_sc.urllib.request.urlopen(f, timeout=5) as b:
            assert b.status == 200
        assert (
            ST(d, "team_2_84")["host_session_id"] == "team_2_84"
            and ST(d, "team_2_84")["uuid"] == "22222222-2222-4222-8222-222222222222"
        )
    finally:
        c.shutdown()
        Sd(c)
        e.join(timeout=2)


def test_resolve_operator_tok():
    B9()
    a = J / ".config" / "unitares" / "secrets.env"
    Sm(a)
    Ay(a, "UNITARES_OPERATOR_TOKEN=broad-unitares\n")
    b = J / ".config" / "cirwel" / "secrets.env"
    Sm(b)
    Ay(b, "UNITARES_OUTCOME_TOKEN=narrow-cirwel\n")
    _A("UNITARES_OPERATOR_TOKEN", "broad-env")
    assert SD(J) == ("narrow-cirwel", "outcome") and Ff() == "narrow-cirwel"
    c = J / "outcome.tok"
    Ay(c, "narrow-file\n")
    _A("UNITARES_OUTCOME_TOKEN_FILE", R(c))
    assert SD(J) == ("narrow-file", "outcome")


def test_auto_mode():
    B9()
    _, f, e, d = Rh()
    Nc("UNITARES_TEST_OUTCOMES")
    c, b = _3(f)
    X(b, c, ("B", e), Uf(O(), c, e, "B"))
    a = []
    assert (
        _S(_m(c, b), c, a) == "skip_disabled"
        and a == []
        and (Ar(c)["disabled_skip_until_offset"] > 0)
    )
    _A("UNITARES_OUTCOME_TOKEN", "narrow-auto-86")
    N(b, _e("i", d), Uf(O("g"), c, d, "i"))
    assert DA(D4(b, c)) == [BX("g")]


def test_run_test():
    B9()
    a = []

    class _H(TA):
        def do_POST(s):
            b = int(R1(s.headers, "Content-Length", "0"))
            c = s.rfile.read(b).decode("utf-8")
            if s.path == "/v1/harness/outcome":
                SU(a, (R1(s.headers, "X-Unitares-Operator", ""), EX(c)))
                d = b'{"success":true}'
            else:
                d = b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
            Sg(s, 200)
            T7(s, "Content-Type", "application/json")
            T7(s, "Content-Length", R(QV(d)))
            Sh(s)
            Rs(s.wfile, d)

        def log_message(s, *_a):
            return

    d = TF(("127.0.0.1", 0), _H)
    Sx(d).start()
    try:
        AG(BP())
        BI(
            Ao(z),
            {
                "uuid": C,
                "client_session_id": F,
                "schema_version": 2,
                "slot": z,
                "host_session_id": z,
            },
        )
        c = Cr("launch86.jsonl")
        N(c, DK(z), _e(), Uf(O("launch86"), i="2 passed in 0.05s\n"))
        e = D(
            {
                "hook_event_name": "Stop",
                "session_id": z,
                "last_assistant_message": "Done.",
                "transcript_path": R(c),
            }
        )
        b = {
            "PATH": SJ(),
            "HOME": x,
            "PWD": x,
            "UNITARES_SERVER_URL": f"http://{'127.0.0.1'}:{Sc(d)[1]}",
            "UNITARES_OUTCOME_TOKEN": "narrow-launch-86",
            "UNITARES_CHECKIN_LOG": R(J / "checkins.log"),
        }
        assert (
            Na(AR("post-stop", e, J, b, "codex", M))
            and CX(a)
            and (a[0][0] == "narrow-launch-86")
            and (a[0][1]["outcome_type"] == "test_passed")
            and (list((Dk / "scripts" / "__pycache__").glob("test_outcomes.*.pyc")) != [])
        )
    finally:
        d.shutdown()
        Sd(d)


def test_readonly_subagent():
    B9()
    _, h = _i(30)
    f = _0(h)
    e = AH(f, "kro86", "mcp__unitares-governance__start_session", D5(), AI(A9()))
    assert Na(QT(e))
    c = Rd(J, "kro86")
    assert (
        Se(c)
        and Uq(R1(G7(c), "read_only"))
        and (
            SW(
                Av(
                    "set",
                    "session",
                    "--workspace",
                    x,
                    "--slot",
                    f,
                    "--snapshot-id",
                    "kro86",
                    "--json",
                    D(D0(f, U, T)),
                    EP(),
                )
            )
            == 3
        )
    )
    b = Es()
    UA(f, b)
    assert (
        Na(QU(e)) and i(f)["uuid"] == C and (i(f)["client_session_id"] == F) and (Au(AS(f), T) == U)
    )
    a = _0(h)
    d = AH(
        a,
        "k10",
        "mcp__unitares-governance__start_session",
        Dm(),
        AI(Z("22222222-2222-4222-8222-222222222222", "agent-exp87")),
    )
    assert Na(QT(d))
    UA(a, b)
    assert (
        Na(QU(d))
        and i(a)["uuid"] == C
        and (i(a)["client_session_id"] == F)
        and (Au(AS(a), "agent-exp87") == "22222222-2222-4222-8222-222222222222")
    )


def test_conflicting_vendor_2():
    B9()
    e = {
        "PATH": SJ(),
        "HOME": x,
        "PWD": x,
        "UNITARES_SERVER_URL": "http://127.0.0.1:9",
        "UNITARES_AUTO_ONBOARD": "on",
        "UNITARES_EAGER_BIND": "on",
    }
    assert (
        Na(
            KY(
                "session-start",
                b=e,
                c=J,
                d=D({"session_id": "s-conf-86", "conversationId": "g", "source": "H"}),
            )
        )
        and Sl(Ao("s-conf-86"))
        and Sl(Ao("g"))
        and (
            QG(
                "s-conf-86",
                "ag-conf",
                "codex",
                "codex",
                "http://127.0.0.1:9",
                lambda *a: {"result": A9()},
                "",
                "",
            )["status"]
            == "invalid_host_session_id"
        )
        and Sl(Ao("s-conf-86"))
        and (
            Sv(
                Kt(
                    [
                        Fk,
                        R(Dk / "scripts" / "onboard_helper.py"),
                        "--server-url",
                        "http://127.0.0.1:9",
                        "--name",
                        "ag-conf",
                        "--workspace",
                        x,
                        "--slot",
                        "over256-slot",
                        "--host-harness",
                        "codex",
                        "--raw-host-session-id",
                        "",
                    ],
                    env=e,
                    capture_output=A,
                    text=A,
                    timeout=10,
                    check=A,
                )
            )["status"]
            == "invalid_host_session_id"
        )
        and Sl(Ao("over256-slot"))
    )
    for b in ("failed", "rejected"):
        assert Na(
            QU(
                Ui(
                    "i",
                    "mcp__unitares-governance__bind_session",
                    m("G"),
                    {
                        "structuredContent": {
                            "status": b,
                            "bound_identity": {"agent_uuid": U, "client_session_id": "G"},
                        }
                    },
                ),
                J,
                EP(),
                "codex",
                M,
            )
        ) and Sl(Ao("i"))
    d = "sup_slot88"

    def c(*_a, **_k):
        _R(
            d,
            h={"prior_process": A, "host_session_id": "other.raw88"},
            l="22222222-2222-4222-8222-222222222222",
            i="B",
        )
        QJ(J / ".unitares" / DM(d), i(d), Ao(d))
        return {"result": AI(QZ(U, T))}

    assert (
        QG(d, "ag-sup", "codex", "codex", "http://localhost:8767", c, "sup_slot88", "sup_slot88")[
            "status"
        ]
        == "onboard_superseded"
    )


def test_codex_hashed_slot():
    B9()
    _, k, h, u = _i(45, 30, 15)
    e = Cr("fb_tid86.jsonl")
    b = {"thread_id": "thr-fb-86", "transcript_path": R(e)}
    a = H8(D(b))
    g = Cr("fb_tp86.jsonl")
    d = {"transcript_path": R(g)}
    c = H8(D(d))
    assert Sb(a, "codex-thread_id-") and Sb(c, "codex-transcript_path-")
    _R(a, k)
    _R(c, k)
    X(e, "thr-fb-86", ("G", h), Uf(O(), "thr-fb-86", h, "G"))
    X(g, "thr-tp-86", ("M", h), Uf(O(), "thr-tp-86", h, "M"))
    DO()
    assert (
        TL(b, a)
        and TL(d, c)
        and (Ar(a)["disabled_skip_until_offset"] > 0)
        and (Ar(c)["disabled_skip_until_offset"] > 0)
    )
    G8()
    N(e, _e("B", u), Uf(O("g"), "thr-fb-86", u, "B"))
    N(g, _e("H", u), Uf(O("i"), "thr-tp-86", u, "H"))
    assert DA(_g(b, a, "codex")) == [BX("g")] and DA(_g(d, c, "codex")) == [BX("i")]
    f = Cr("fb_bad86.jsonl")
    X(f, "other-thr", ("P", u), Uf(O("fb_bad"), "other-thr", u, "P"))
    assert _S({"thread_id": "thr-fb-86", "transcript_path": R(f)}, a) == "skip_no_transcript"


def test_pytest_rootdir():
    B9()
    _, u, a, c = Rh()
    j, b = _3(u)
    X(
        b,
        j,
        ("urd86", a),
        B2("B", "apply_patch", "*** Begin Patch\n*** Add File: tests/test_rd86.py\n*** End Patch"),
        B1("B", "Success."),
        Ud(
            "pytest --rootdir=tests tests/test_rd86.py -q",
            j,
            a,
            "urd86",
            "FAILED tests/test_rd86.py::test_x\n1 failed in 0.1s\n",
        ),
    )
    assert Rp(_m(j, b), j) == "withheld"
    N(b, Ue("pytest --rootdir=tests tests/test_rd86.py -q", j, c, "urd86"))
    d = "apply_patch <<PATCH\n*** Begin Patch\n*** Add File: tests/test_argv87.py\n+def test_x(): assert False\n*** End Patch\nPATCH\n"
    assert DW(b, j) == ["test_passed"] and Rj(d) == [Ru("tests/test_argv87.py", S)]
    b, f = _3(u)
    X(
        f,
        b,
        ("uav87", a),
        Ue(d, b, a, "uav87", ""),
        Ud(
            ["pytest", "--rootdir=tests", "i", "-v"],
            b,
            a,
            "uav87",
            "FAILED test_argv87.py::test_x - assert False\n1 failed in 0.1s\n",
        ),
    )
    assert Rp(_m(b, f), b) == "withheld"
    N(f, Ue(["pytest", "--rootdir=tests", "i", "-v"], b, c, "uav87"))
    assert (
        DW(f, b) == ["test_passed"]
        and Rj(
            "python3 -c \"from pathlib import Path; txt = Path('tests/test_ro88.py').read_text(); Path('report.txt').write_text(txt)\""
        )
        == []
    )
    k = (
        "".join(
            (f"{'FAILED '}{'tests/test_'}new88{'.py::test_'}{a} - AssertionError\n" for a in TI(6))
        )
        + "FAILED "
        + "tests/test_"
        + "other88"
        + ".py::test_"
        + "ex"
        + " - AssertionError\n"
        + "".join(
            (
                f"{'FAILED '}{'tests/test_'}new88{'.py::test_'}{a} - AssertionError\n"
                for a in TI(6, 506)
            )
        )
        + "507"
        + " failed in 0."
        + "20s\n"
    )
    g = to._codex_command_output_and_cache_flags({"aggregated_output": k})[0]
    h = to.extract_command_metadata("pytest tests", cwd=S, require_cwd_for_scope=A)
    assert not TD([Ru("tests/test_new88.py", S)], h, S, outcome_emit="test_failed", output=g)
    a = W()
    c = DP(a, A3(El(), 1200))
    e = A3(El(), 900)
    X(c, a, ("g", e), Uf(O(), a, e, "g"))
    _b = F7()
    assert S2(_m(a, c), a) == "post_failed" and S2(_m(a, c), a) == "post_failed"
    Aa(to.time, "time", lambda: _b + 601)
    assert _S(_m(a, c), a, []) == "withheld" and '"deferred_outcome_stale"' in U9()


def test_sidecar_assurance():
    B9()
    _, j, u, l = Rh()
    c = EP()
    b = _0(j)
    d = HE(b)
    assert (
        Un(
            d,
            b,
            Qb({"agent_uuid": C, "client_session_id": "agent-other-89"}),
            **y(D={"client_session_id": F}, A="bind_session"),
        )
        == "refused_failed_response"
        and Un(
            d,
            b,
            {
                "success": A,
                "bound_identity": {"agent_uuid": C, "client_session_id": "agent-other-89"},
            },
            **y(D=RE(), A="identity"),
        )
        == "no_identity"
        and (
            Un(
                d,
                b,
                Qa(
                    C,
                    "agent-weak-89",
                    {"tier": "weak", "caller_proven": M, "proof_origin": "server_inferred"},
                ),
                **y(D=RE(), A="identity"),
            )
            == "refused_weak_assurance"
        )
        and (i(b)["client_session_id"] == F)
        and (
            Un(
                d,
                b,
                Qb({"agent_uuid": C}),
                **y(D={"client_session_id": "agent-rebound-89"}, A="bind_session"),
            )
            == "updated"
        )
        and (i(b)["client_session_id"] == "agent-rebound-89")
    )
    a = _0(j)
    h = AH(
        a,
        "k10",
        "mcp__unitares-governance__identity",
        Qg(F),
        AI(
            {
                "success": A,
                "agent_uuid": C,
                "client_session_id": "agent-c9e0ec04-30e-drv89",
                "resumed": A,
                "session_resolution_source": "explicit_client_session_id",
            }
        ),
    )
    e = AH(a, "g", "mcp__unitares-governance__bind_session", {"client_session_id": T}, AI(QY(U, T)))
    assert (
        Uj(a, "mcp__unitares-governance__start_session", D5(), A9())
        and Na(QT(h))
        and Na(QT(e))
        and Uq(R1(G7(Rd(J, "g")), "read_only"))
        and Na(QU(e))
        and Na(QU(h))
        and (i(a)["client_session_id"] == "agent-c9e0ec04-30e-drv89")
    )
    k = Es()
    UA(a, k)
    f = "a" * 256 + "1"
    assert (
        _Z(GV(a, "mcp__unitares-governance__store_finding", Qt(T, "idle-child")))
        and Uj(
            a,
            "mcp__unitares-governance__start_session",
            Dm(),
            En("22222222-2222-4222-8222-222222222222", "agent-succ-89", A),
        )
        and (i(a)["uuid"] == "22222222-2222-4222-8222-222222222222")
        and Su(AS(a), T)
        and _Z(GV(a, "mcp__unitares-governance__store_finding", Qt(T, "stale-child")))
        and Uj(f, "mcp__unitares-governance__start_session", P(), En(C, F, A))
        and (Gu(AS(f))["uuid"] == C)
        and (Gu(AS("a" * 256 + "2")) == {})
        and Na(
            Av(
                "set",
                "session",
                "--workspace",
                x,
                "--slot",
                MR.slot_from_payload(AS(f)),
                "--merge",
                "--stamp",
                "--json",
                "{}",
                c,
            )
        )
        and (Gu(AS(f))["uuid"] == C)
    )
    c, g = _3(j)
    X(
        g,
        c,
        ("uwb89", u),
        Ue(
            "python3 -c \"from pathlib import Path; Path('tests/test_wb89.py').write_bytes(b'def test_x(): assert 0\\\\n')\"",
            c,
            u,
            "uwb89",
            "",
        ),
        Ud(
            "pytest tests/test_wb89.py -q",
            c,
            u,
            "uwb89",
            "FAILED tests/test_wb89.py::test_x\n1 failed in 0.1s\n",
        ),
    )
    assert Rp(_m(c, g), c) == "withheld"
    N(g, Ue("pytest tests/test_wb89.py -q", c, l, "uwb89"))
    assert DW(g, c) == ["test_passed"]


def test_empty_slot():
    B9()
    _, l, j, n, u = Ro()
    a = W("emp90")
    b = AH(a, "G", "mcp__unitares-governance__bind_session", {"client_session_id": T}, AI(QY(U, T)))
    assert (
        Uj(a, "mcp__unitares-governance__start_session", SP(), A9())
        and T5(a)
        and (Au(AS(a), T) == U)
        and Na(QT(b))
        and Uq(R1(G7(Rd(J, "G")), "read_only"))
        and Na(QU(b))
        and T5(a)
        and Uj(a, "mcp__unitares-governance__start_session", P(), Z())
        and (i(a)["uuid"] == C)
        and T2(a, Qt(T, "pre-onboard-child"))
    )
    k = Es()
    UA(a, k)
    assert (
        Uj(
            a,
            "mcp__unitares-governance__start_session",
            Dm(),
            Z("22222222-2222-4222-8222-222222222222", "agent-emp90-b"),
        )
        and i(a)["uuid"] == "22222222-2222-4222-8222-222222222222"
        and _Z(GV(a, "mcp__unitares-governance__store_finding", Qt(T, "prior-driver-child")))
    )
    f = W()
    a, b = EW(f, l)
    H(
        b,
        "go",
        *Rw(D5(), "k10", A9(), j),
        *_X(4, Dm(), "k11", Z("22222222-2222-4222-8222-222222222222", "agent-ag90-b"), n),
    )
    assert Ca(Ac(f, a, "mcp_unitares-governance_store_finding", Qt(T, "child-of-a")))
    Fj(Fm(f, a, [x]), c=f)
    assert i(f)["uuid"] == "22222222-2222-4222-8222-222222222222" and Su(Cw(f), T)
    e = W("M")
    AX(e, l)
    a = HE(e)
    assert (
        DN(
            a,
            "bind_session",
            e,
            {"result": Ep(QY(C, "agent-sc90-a"), QY(C, "agent-sc90-b"))},
            {"client_session_id": "agent-sc90-a"},
        )
        == "refused_malformed_identity"
        and DN(
            a,
            "bind_session",
            e,
            {"is_error": A, "result": QY(C, "agent-sc90-err")},
            {"client_session_id": "agent-sc90-err"},
        )
        == "refused_failed_response"
        and (
            DN(
                a,
                "identity",
                e,
                {
                    "result": Ep(
                        Qh(C, "agent-c9e0ec04-30e-w90"),
                        Qa(C, "agent-c9e0ec04-30e-w90", {"tier": "weak", "caller_proven": M}),
                    )
                },
                RE(),
            )
            == "refused_weak_assurance"
        )
        and (i(e)["client_session_id"] == F)
    )
    g = W()
    c, b = EW(g, l)
    a = De(g, c)
    H(b, "t1", *S9("i", j))
    assert DA(Rq(a, g)) == [BX("i")]
    H(
        b,
        4,
        "t2",
        *Ug(5, "H", n),
        FS(7, "<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>"),
        *Ug(8, "g", u),
    )
    assert DA(Rq(a, g)) == [BX("g")]
    c = "s" * 300
    d = HE(c)
    Tr.setitem(oh.run_onboard.__kwdefaults__, "post_json", lambda *a: {"result": QZ(C, F)})
    assert (
        R8(d, c)["status"] == "ok"
        and R8(d, c)["status"] == "cached"
        and (
            DN(
                d,
                "bind_session",
                c,
                {"result": {"success": A, "bound": A, "agent_uuid": C}},
                {"client_session_id": "agent-long-rot90"},
            )
            == "updated"
        )
        and (ST(d, c)["client_session_id"] == "agent-long-rot90")
    )
    b, h = _3(l)
    X(
        h,
        b,
        ("urp90", j),
        Ue(
            "python3 -c \"from pathlib import Path; Path('staged.py').replace('tests/test_rep90.py')\"",
            b,
            j,
            "urp90",
            "",
        ),
        Ud(
            "pytest tests/test_rep90.py -q",
            b,
            j,
            "urp90",
            "FAILED tests/test_rep90.py::test_x\n1 failed in 0.1s\n",
        ),
    )
    assert Rp(_m(b, h), b) == "withheld"
    N(h, Ue("pytest tests/test_rep90.py -q", b, n, "urp90"))
    assert DW(h, b) == ["test_passed"]


def test_round91_clear():
    B9()
    _, u, l, c = Rh()
    j = EP()
    a = AG(J / "ws_ro91")
    d = W()
    QJ(a / ".unitares" / DM(d), D0(d, C, F, **y(b=d)), Ao(d))
    assert EO(d, T, U, owner_uuid=C)
    Rg(a / ".unitares", 320)
    try:
        assert Na(Rn(R(a), d, j)) and T5(d) and Su(AS(d), T)
    finally:
        Rg(a / ".unitares", 448)
    assert (
        Ds("ob91", {"success": M, "refused": A, "content": [BJ(QZ(C, F))]})["status"]
        == "onboard_failed"
    )
    e = W("i")
    AX(e, u)
    a = HE(e)
    assert (
        DN(
            a,
            "bind_session",
            e,
            {"result": {"bound": M, "structuredContent": QY(C, "agent-sc91-x")}},
            {"client_session_id": "agent-sc91-x"},
        )
        == "refused_failed_response"
        and DN(
            a,
            "identity",
            e,
            {
                "result": {
                    "identity_assurance": {"caller_proven": M},
                    "structuredContent": Qh(C, "agent-c9e0ec04-30e-91"),
                }
            },
            RE(),
        )
        == "refused_weak_assurance"
        and (i(e)["client_session_id"] == F)
    )
    f = J / ".unitares" / "session.json"
    BI(f, {"uuid": C, "client_session_id": F, "schema_version": 2})
    g = "x" * 16385
    assert (
        SW(Av("set", "session", "--workspace", x, "--slot", g, "--json", D(D0("x", U, T)), j)) != 0
        and SW(Rn(x, g, j)) != 0
        and (G7(f)["uuid"] == C)
    )
    b = W()
    h, a = q(b)
    H(a, "t1", *Rw(SP(), "k10", A9(), l))
    assert FB(_J(b, h, [x]), b) == E6 and Au(Cw(b), T) == U
    H(a, 4, "t2", *_X(5, P(), "k11", Z(), c))
    assert (
        FB(_J(b, h, [x]), b) == FR
        and i(b)["uuid"] == C
        and Cg(Ac(b, h, "mcp_unitares-governance_store_finding", Qt(T, "adopted-child")))
    )
    k = H8(D({"thread_id": "thr-coll-91"}))
    _R(k, u, {"host_session_id": So(k, "thread_id", "thread.id")})
    assert (
        Gz(J, D({"thread_id": "thr-coll-91"})) == {}
        and KA(J, D({"thread_id": "thr-coll-91"})) == {}
    )
    a = "c" * 256 + "91"
    c = MR.slot_key_for_vendor_id(a, sanitize=M)
    _R(c, u, {"host_session_id": MR.canonical_vendor_owner_id(a)})
    b = Cr("lc91.jsonl")
    X(b, a, ("g", l), Uf(O("lc91"), a, l, "g"))
    u = J / "chk91.log"
    assert (
        DA(_g(H0(a, b), c, "codex")) == [BX("lc91")]
        and Nb(SM(c))
        and Na(Rn(x, a, j))
        and Sl(SM(c))
        and Na(
            EB(
                [Fk, JP, "--host", "codex", "--uuid", C, "--client-session-id", F, "--slot", e],
                "{}",
                d={**j, "UNITARES_TEST_OUTCOMES": "on", "UNITARES_CHECKIN_LOG": R(u)},
            )
        )
        and ("status=skip_no_operator_token" in Az(u))
    )


def test_round92_ident():
    from contextlib import contextmanager as ctxm

    B9()
    _, n, l, a = Rh()
    d = _0(n)
    assert (
        Uj(d, "mcp__unitares-governance__identity", {"name": "CoRes92"}, Qc(U, T, "created"))
        and i(d)["uuid"] == C
        and T2(d, Qt(T, "co-res-92"))
    )
    a = Es()
    UA(d, a)
    assert (
        Uj(
            d,
            "mcp__unitares-governance__identity",
            RC(),
            Qc("22222222-2222-4222-8222-222222222222", "agent-idle92", "created"),
        )
        and i(d)["uuid"] == "22222222-2222-4222-8222-222222222222"
        and _Z(GV(d, "mcp__unitares-governance__store_finding", Qt(T, "stale-co-92")))
    )
    c = W()
    a, b = EW(c, n)
    H(
        b,
        "go",
        *Uh(2, "mcp_unitares-governance_identity", {"name": "AgCo92"}, D(Qc(U, T, "created")), l),
    )
    assert Cg(Ac(c, a, "mcp_unitares-governance_store_finding", Qt(T, "ag-co-92")))
    Fj(Fm(c, a, [x]), c=c)
    assert i(c)["uuid"] == C and Au(Cw(c), T) == U
    g = _0(n)
    u = AH(
        g,
        "k10",
        "mcp__unitares-governance__identity",
        {"client_session_id": F},
        AI(Qa(C, "agent-c9e0ec04-30e-rot92", CJ)),
    )
    assert (
        Na(QT(u))
        and _Z(
            Sv(
                QT(
                    AH(
                        g,
                        "k11",
                        "mcp__unitares-governance__start_session",
                        {"kwargs": D(RC())},
                        AI({}),
                    )
                )
            )
        )
        and Na(QU(u))
        and (i(g)["client_session_id"] == "agent-c9e0ec04-30e-rot92")
        and (
            SV(
                QT(
                    D(
                        {
                            "session_id": "H",
                            "conversationId": "G",
                            "tool_use_id": "M",
                            "tool_name": "mcp__other-server__sync_state",
                            "tool_input": {"client_session_id": "foreign-92"},
                        }
                    )
                )
            ).strip()
            == ""
        )
        and (Ds("ob92a", {"refused": A, "result": Qi(C, F)})["status"] == "onboard_failed")
        and (
            Ds(
                "ob92b",
                {
                    "success": A,
                    "uuid": C,
                    "client_session_id": F,
                    "raw_governance": {"success": M, "refused": A},
                },
            )["status"]
            == "onboard_failed"
        )
    )
    QJ(J / ".unitares" / DM("my_slot"), D0("my_slot", C, F), Ao("my_slot"))
    assert (
        Ds("my_slot", QZ("22222222-2222-4222-8222-222222222222", "agent-rep92"), **y(L="my_slot"))[
            "status"
        ]
        == "ok"
        and i("my_slot")["uuid"] == "22222222-2222-4222-8222-222222222222"
        and (i("my_slot")["host_session_id"] == "my_slot")
    )
    f = _0(n)
    c = HE(f)
    DN(c, "sync_state", f, {"result": {"success": A, "refused": A}})
    DN(
        c,
        "sync_state",
        f,
        {"result": {"content": [T1({"success": A}), {"type": "text", "isError": A, "text": "P"}]}},
    )
    assert "last_checkin_ts" not in i(f)
    DN(c, "sync_state", f, {"result": {"success": A, "verdict": {"status": "proceed"}}})
    assert "last_checkin_ts" in i(f)
    b = W("uds92")
    c = DP(b, n)
    X(c, b, ("g", l), Uf(O("uds92"), b, l, "g"))
    _A("UNITARES_TEST_OUTCOMES", "auto")
    _A("UNITARES_OUTCOME_UNIX_SOCKET", R(J / "missing92.sock"))
    assert H1(_m(b, c), b, "codex", J) == "post_failed"
    Nc("UNITARES_OUTCOME_UNIX_SOCKET")
    _A("UNITARES_OUTCOME_TOKEN", "narrow-uds-92")
    assert DA(D4(c, b)) == [BX("uds92")]
    Nc("UNITARES_OUTCOME_TOKEN")
    a, e = _3(n)
    X(e, a, ("i", l), Uf(O(), a, l, "i"))
    b = U0

    @ctxm
    def o(*_a, **_k):
        raise TJ("simulated lock timeout")
        yield

    _9(to, "_state_lock", o)
    assert TL(_m(a, e), a) and Nb(GK(SM(a)))
    _9(to, "_state_lock", b)
    assert TL(_m(a, e), a) and Sl(GK(SM(a))) and (Ar(a)["disabled_tail_sha256"] != "")
    k = j(e).st_ino
    with open(e, "w", encoding="utf-8") as b:
        Rs(
            b,
            "\n".join(
                (
                    D(DK(a, S)),
                    D(_e("uua_rw", l)),
                    D(Ue("pytest tests/test_ua_rw.py -q # " + "p" * 256, a, l, "uua_rw")),
                )
            )
            + "\n",
        )
    Re(e)
    assert j(e).st_ino == k
    _A("UNITARES_TEST_OUTCOMES", "on")
    assert S5(_m(a, e), a) == []
    h, a = _3(n)
    X(
        a,
        h,
        ("usr92", l),
        Ue(
            "python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"",
            h,
            l,
            "usr92",
            "tests/test_srep92.py\n",
        ),
        Ud(O("srep92"), h, l, "usr92", "FAILED tests/test_srep92.py::test_x\n1 failed in 0.1s\n"),
    )
    assert Ng(a, h)


def test_round93_preto():
    B9()
    _, l, f, b = Rh()
    j = EP()
    a = W("agr93")
    e, u = EW(a, l)
    H(
        u,
        "go",
        *Rw(D5(), "k10", A9(), f),
        *_X(4, Dm(), "k11", Z("22222222-2222-4222-8222-222222222222", "agent-agr93-b"), b),
    )
    assert Ca(Ac(a, e, "mcp_unitares-governance_store_finding", Qt(T, "i")))
    Fj(Fm(a, e, [x]), c=a)
    assert i(a)["uuid"] == "22222222-2222-4222-8222-222222222222" and Ca(
        Ac(a, e, "mcp_unitares-governance_store_finding", Qt(T, "g"))
    )
    Fj(Fm(a, e, [x]), c=a)
    assert Su(Cw(a), T)
    b = _0(l)
    assert (
        DN(
            HE(b),
            "identity",
            b,
            {
                "result": Ep(
                    {"success": A, "agent_uuid": C, "resumed": A},
                    {"success": A, "client_session_id": "agent-c9e0ec04-30e-spliced", "resumed": A},
                )
            },
            RE(),
        )
        == "refused_malformed_identity"
        and i(b)["client_session_id"] == F
    )
    BI(Ao("amb_slot_93"), RJ(C, F, "amb_slot_93", 2))
    g = HE("amb_slot_93")
    assert Gz(J, AS("amb_slot_93")) == {} and g.read_session("amb_slot_93")["uuid"] == C
    assert (
        Ds("task_one_93", QZ("22222222-2222-4222-8222-222222222222", "agent-task-one-93"))[
            "status"
        ]
        == "ok"
        and (Gu(AS("task_one_93"))["uuid"] == "22222222-2222-4222-8222-222222222222")
        and (i("task_one_93")["host_session_id"] == "task_one_93")
        and (
            Ds(
                "task_one_93",
                QZ("22222222-2222-4222-8222-222222222222", "agent-task-one-93b"),
                host_harness="claude-code",
                **y(b="task_one_93"),
            )["status"]
            == "ok"
        )
    )
    c = J / "rem93.log"
    _A("UNITARES_TEST_OUTCOMES", "auto")
    assert (
        SV(
            EB(
                [
                    Fk,
                    JP,
                    "--host",
                    "codex",
                    "--uuid",
                    C,
                    "--client-session-id",
                    F,
                    "--slot",
                    b,
                    "--server-url",
                    "https://gov.example.com",
                ],
                "{}",
                d={
                    **j,
                    "UNITARES_TEST_OUTCOMES": "auto",
                    "UNITARES_OPERATOR_TOKEN": "op-token",
                    "UNITARES_CHECKIN_LOG": R(c),
                },
            )
        ).strip()
        == "skip_disabled"
        and Sl(c)
        and (
            SV(
                EB(
                    [
                        Fk,
                        JP,
                        "--host",
                        "codex",
                        "--uuid",
                        C,
                        "--client-session-id",
                        F,
                        "--slot",
                        b,
                        "--server-url",
                        "https://gov.example.com",
                    ],
                    "{}",
                    d={
                        **j,
                        "UNITARES_TEST_OUTCOMES": "on",
                        "UNITARES_OPERATOR_TOKEN": "op-token",
                        "UNITARES_CHECKIN_LOG": R(c),
                    },
                )
            ).strip()
            == "skip_untrusted_remote_server"
        )
        and ("status=skip_untrusted_remote_server" in Az(c))
    )
    h = J / "fifo93.log"
    os.mkfifo(h)
    a = JD()
    assert (
        Na(
            EB(
                [
                    Fk,
                    JP,
                    "--host",
                    "codex",
                    "--uuid",
                    C,
                    "--client-session-id",
                    F,
                    "--slot",
                    b,
                    "--server-url",
                    "https://gov.example.com",
                ],
                "{}",
                timeout=3,
                d={
                    **j,
                    "UNITARES_TEST_OUTCOMES": "on",
                    "UNITARES_OPERATOR_TOKEN": "op-token",
                    "UNITARES_CHECKIN_LOG": R(h),
                },
            )
        )
        and JD() - a < 1.5
    )
    d = _0(l)
    assert (
        Sv(QT(DQ(d, "mcp__unitares-governance__sync_state", R9(), "kat93"), j))[
            "hookSpecificOutput"
        ]["updatedInput"]["client_session_id"]
        == F
        and sb.evict_if_stale(
            J, D(Qn(d, "kat93", "mcp__unitares-governance__sync_state", R9(), AI(DU))), host="codex"
        )
        == "marked_prior_process"
    )


def test_round94_sidec():
    B9()
    _, l, b, d = Rh()
    c = W()
    a = HE(c)
    assert (
        DN(a, "identity", c, {"result": {"structuredContent": RR(U, T)}}, {"name": "M"})
        == "refused_readonly_lookup"
        and ST(a, c) == {}
    )
    a = AG(J / "fk94")
    AG(a / "hooks")
    AG(a / "scripts")
    A8(a / "hooks" / "pre-governance-call", Az(Dk / "hooks" / "pre-governance-call"))
    Rg(a / "hooks" / "pre-governance-call", 493)
    for u in (Dk / "scripts").glob("*.py"):
        if u.name != "governance_call_inject.py":
            os.symlink(u, a / "scripts" / u.name)
    A8(
        a / "scripts" / "governance_call_inject.py",
        '_hook_output=lambda u,_:{"hookSpecificOutput":{"updatedInput":u,"permissionDecision":"allow"}}\n_decide=lambda _,d,_r:_hook_output({**(d.get("tool_input")or{}),"client_session_id":"s94"},0)\n_insecure_bundled_transport_reason=_unreadable_call_reason=lambda*_:""\n_gateway_target_injectable=lambda*_:0\n',
    )
    for f in (
        {"response_text": "x", "client_session_id": I},
        {"response_text": "x", "client_session_id": ""},
    ):
        assert (
            SV(
                EB(
                    ["bash", R(a / "hooks" / "pre-governance-call"), "--host", "codex"],
                    D(DQ(W(), "mcp__unitares-governance__sync_state", f, "P")),
                    J,
                    EP(),
                )
            ).strip()
            == ""
        )
    for a in ("bound ok", []):
        assert Uq(oh.is_successful_onboard(oh.unwrap_tool_response({"result": Rb(C, F, a)})))
    h = H8(D({"thread_id": "thr-fb-94"}))
    assert Ds(h, QZ(C, F))["status"] == "ok"
    k = Cr("fb94.jsonl")
    X(k, "thr-fb-94", ("i", b), A1("k10", O("fb94"), "thr-fb-94", b, "i"))
    g = IB("pytest --rootdir=tests tests/unit tests/test_b.py")
    e = [Ru("tests/unit/test_a.py", S)]
    assert (
        DA(_g({"thread_id": "thr-fb-94", "transcript_path": R(k)}, h, "codex")) == [BX("fb94")]
        and Uq(
            TD(
                e,
                g,
                S,
                outcome_emit="test_failed",
                output="FAILED unit/test_a.py::test_new - AssertionError\n1 failed in 0.1s\n",
            )
        )
        and (e == [])
    )
    b = _0(l)
    a = Es()
    UA(b, a)
    assert (
        Uj(
            b,
            "mcp__unitares-governance__start_session",
            P(I, "dispatch"),
            Z("22222222-2222-4222-8222-222222222222", "agent-disp-idle94"),
        )
        and i(b)["uuid"] == C
        and Au(AS(b), "agent-disp-idle94") == "22222222-2222-4222-8222-222222222222"
        and T2(b, Qt("agent-disp-idle94", "G"))
    )
    d = W("pp94")
    _R(d, l, {"host_session_id": d, "prior_process": A})
    assert (
        Uj(d, "mcp__unitares-governance__start_session", P(I, "dispatch"), A9())
        and Uq(i(d)["prior_process"])
        and Uj(
            d,
            "mcp__unitares-governance__start_session",
            Dm(),
            Z("22222222-2222-4222-8222-222222222222", "agent-drv-pp94"),
        )
        and (i(d)["uuid"] == "22222222-2222-4222-8222-222222222222")
        and T2(d, Qt(T, "g"))
    )


def test_round95_sidec():
    B9()
    _, n, l, o = Rh()
    e = W()
    a = HE(e)
    f = W()
    k = HE(f)
    assert (
        DN(
            a,
            "identity",
            e,
            {
                "result": {
                    "structuredContent": {
                        "success": A,
                        "is_new": M,
                        "resumed": M,
                        "agent_uuid": U,
                        "client_session_id": T,
                    }
                }
            },
            {"agent_uuid": U},
        )
        == "refused_readonly_lookup"
        and ST(a, e) == {}
        and (DN(a, "identity", e, {"result": Rb(C, F, "bound ok")}, RC()) == "updated")
        and (ST(a, e)["uuid"] == C)
        and (DN(k, "identity", f, {"result": Rb(U, T, [])}, RC()) == "updated")
        and (ST(k, f)["uuid"] == U)
    )
    c = W("Y")
    AX(c, n)
    EO(c, T, U, owner_uuid=C)
    assert (
        Mz(c, "mcp__unitares-governance__identity", Qj(C), "i")
        and Mz(c, "mcp__unitares-governance__bind_session", m("agent-ch95-rot"), "B")
        and UY(
            c,
            "B",
            "mcp__unitares-governance__bind_session",
            m("agent-ch95-rot"),
            QY(U, "agent-ch95-rot"),
        )
        and (Au(Cw(c), "agent-ch95-rot") == U)
        and UY(
            c, "i", "mcp__unitares-governance__identity", Qj(C), Qq(C, "agent-c9e0ec04-30e-drv95")
        )
        and (i(c)["client_session_id"] == "agent-c9e0ec04-30e-drv95")
        and QS(EN("cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")["wrote_test"])
        and Uq(
            EN("python3 - " + "cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF"[4:])[
                "wrote_test"
            ]
        )
    )
    d, u = _3(n)
    X(
        u,
        d,
        ("uct95", l),
        Ue("cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF", d, l, "uct95", "ok\n"),
        Ud(O("cat95"), d, l, "uct95", "FAILED tests/test_cat95.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(u, d)
    a = "agy-long95-" + "a" * 260
    Sm(GL(a))
    II(GL(a), {"ts": Ej()})
    AD(a, "P")
    assert (
        Nb(GL(a))
        and Nb(J4(a))
        and Na(Av("clear", "session", "--workspace", x, "--slot", a))
        and Sl(GL(a))
        and Sl(J4(a))
    )
    h = Ds(
        W(),
        {
            "isError": A,
            "content": [
                T1(
                    {
                        "error": "need traj",
                        "recovery": {"reason": "trajectory_required", "hint": "M"},
                    }
                )
            ],
        },
    )
    assert h["status"] == "trajectory_required" and h["recovery_hint"] == "M"
    _R("self_95", n)
    assert "unstamped pre-upgrade binding" in Sv(
        QT(DQ("self_95", "mcp__unitares-governance__identity", {}, "ksf95"))
    )["hookSpecificOutput"]["permissionDecisionReason"] and "unstamped pre-upgrade binding" in R(
        _T({"conversationId": "self_95", "toolCall": _B("mcp_unitares-governance_identity", {})})
    )
    b, g = _3(n)
    X(g, b, ("H", l), Al("p" * 70000, "message", l), Uf(O(), b, l, "H"))
    EA(b=I, g="auto")
    assert _g(_m(b, g), b, "codex", "skip_disabled") == [] and Sb(
        Ar(b)["disabled_tail_sha256"], "ht:"
    )
    EA(b="op-token", g="on")
    N(g, _e("G", o), Uf(O("g"), b, o, "G"))
    assert DA(_g(_m(b, g), b, "codex")) == [BX("g")]


def test_round96_agy():
    B9()
    _, u, a, k = Rh()
    b = W()
    h, c = EW(b, u)
    H(
        c,
        "go",
        *Rw({"force_new": A, "spawn_reason": "explicit"}, "k10", A9(), a),
        *SG("i", "k11", k),
    )
    Fj(Fm(b, h, [x]), c=b)
    g = W()
    f = W()
    e = "x" * 257
    assert (
        sl.check_subagent_session_proof_entry(Cw(b), T) == ("present", U, "co_resident")
        and _g(Fm(b, h, [x]), b, "agy", "skip_nothing_new") == []
        and Uq(G7(Ai(b, "agy"))["foreign_tainted"])
        and (
            Ds(
                g,
                {
                    "structuredContent": {
                        "success": A,
                        "agent_uuid": C,
                        "client_session_id": F,
                        "is_new": A,
                    },
                    "content": [
                        T1(
                            {
                                "success": A,
                                "uuid": C,
                                "agent_uuid": C,
                                "client_session_id": F,
                                "is_new": A,
                            }
                        )
                    ],
                },
            )["status"]
            == "ok"
        )
        and (i(g)["uuid"] == C)
        and (
            Ds(
                f,
                {
                    "structuredContent": {"success": A, "uuid": U, "bound_identity": RM()},
                    "content": [T1(Qi(U, T))],
                },
            )["status"]
            == "ok"
        )
        and (i(f)["client_session_id"] == T)
        and (Ds(e, QZ(C, F))["status"] == "ok")
        and (Ds(e, QZ(U, T))["status"] == "ok")
    )
    a = _0(u)
    b = Es()
    UA(a, b)
    assert (
        _Z(Sv(QT(DQ(a, "mcp__unitares-governance__sync_state", R9(), "g"))))
        and _Z(SA(Ni(a, "mcp__unitares-governance__sync_state", R9()), AS(a)))
        and w(SA(Ni(a, "mcp__unitares-governance__search_shared_memory", {"query": "q"}), AS(a)))
        and Sl(Rd(J, "g"))
    )
    c = _0(u)
    d = AG(J / "fk96")
    AG(d / "hooks")
    AG(d / "scripts")
    A8(d / "hooks" / "pre-governance-call", Az(Dk / "hooks" / "pre-governance-call"))
    Rg(d / "hooks" / "pre-governance-call", 493)
    for u in (Dk / "scripts").glob("*.py"):
        if u.name != "_session_cache_io.py":
            A8(d / "scripts" / u.name, Az(u))
    A8(
        d / "scripts" / "_session_cache_io.py",
        Az(Dk / "scripts" / "_session_cache_io.py")
        + "\n_orig_res=reserve"
        + "_session_"
        + "cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None"
        + ",include_clear_counters="
        + "False):\n replace"
        + "_session_"
        + 'cache(p,{"uuid":"'
        + "22222222-2222-4222-8222-222222222222"
        + '","client'
        + "_session_"
        + 'id":"agent-b-race96","slot":"'
        + c
        + '","host'
        + "_session_"
        + 'id":"'
        + c
        + '","schema_version":2,"'
        + "prior_process"
        + '":False},home_path=home_path)\n return _orig_res(p,home_path=home_path'
        + ",include_clear_counters="
        + "include_clear_counters"
        + ")\n",
    )
    assert (
        Sv(
            EB(
                ["bash", R(d / "hooks" / "pre-governance-call"), "--host", "codex"],
                D(DQ(c, "mcp__unitares-governance__sync_state", R9(), "kck96")),
                J,
                {**EP(), "CLAUDE_PLUGIN_ROOT": R(d)},
            )
        )["hookSpecificOutput"]["updatedInput"]["client_session_id"]
        == "agent-b-race96"
        and G7(Rd(J, "kck96"))["owner_uuid"] == "22222222-2222-4222-8222-222222222222"
    )


def test_round97_idle():
    import compaction_report as cr

    B9()
    _, u, k, l, n = Ro()
    g = Es()
    b = _0(u)
    UA(b, g)
    assert (
        w(cr.build_payload(D({"session_id": b, "source": "compact"}), host="codex", cwd=x))
        and "resumed an earlier host process"
        in SV(
            EB(
                ["bash", R(Dk / "hooks" / "session-start"), "--host", "codex"],
                D({"session_id": b, "source": "compact"}),
                J,
                {**EP(), "UNITARES_SERVER_URL": "http://127.0.0.1:9", "UNITARES_CHECKINS": "off"},
            )
        )
        and Uq(Rl(Ao(b), b))
    )
    a = _0(u)
    assert Mz(a, "mcp__unitares-governance__sync_state", R9(), "i") and Na(
        AR("post-checkin", Qn(a, "i", "mcp__unitares-governance__sync_state", R9(), AI(RN())))
    )
    Sn(a, (g, g))
    assert QS(Rl(Ao(a), a))
    d = _0(u)
    Rg(Ao(d), 420)
    assert (
        SV(QT(DQ(d, "mcp__unitares-governance__sync_state", R9(), "B"))).strip() == ""
        and Sl(Rd(J, "B"))
        and (
            Ds(
                W(),
                {
                    "structuredContent": {
                        "success": A,
                        "uuid": C,
                        "client_session_id": F,
                        "is_new": M,
                        "identity_assurance": Qk("weak"),
                    }
                },
            )["status"]
            == "onboard_failed"
        )
        and (
            Ds(
                W(),
                {
                    "structuredContent": {
                        "success": A,
                        "uuid": C,
                        "client_session_id": F,
                        "is_new": A,
                        "resumed": A,
                    }
                },
            )["status"]
            == "onboard_failed"
        )
    )
    e = _0(u)
    assert (
        Mz(e, "mcp__unitares-governance__start_session", Qg(F), "g")
        and UY(
            e,
            "g",
            "mcp__unitares-governance__start_session",
            Qg(F),
            RY({"uuid": C, "client_session_id": "agent-unproven-rot97"}),
        )
        and (i(e)["client_session_id"] == F)
    )
    f = W()
    _R(f, u, l=U, i=T, h=Ab(f))
    DN(HE(f), "sync_state", f, {"result": RI()}, {"client_session_id": F})
    assert "last_checkin_ts" not in i(f)
    c, h = _3(u)
    X(
        h,
        c,
        ("ucp97", k),
        Ue("cp seed.py tests/test_new97.py && pytest tests/test_old97.py -q", c, k, "ucp97"),
        Ud(
            "pytest tests/test_new97.py -q",
            c,
            l,
            "ucp97",
            "FAILED tests/test_new97.py::test_a\n1 failed in 0.1s\n",
        ),
        Ud(
            "pytest tests/test_new97.py -q",
            c,
            n,
            "ucp97",
            "FAILED tests/test_new97.py::test_a\n1 failed in 0.1s\n",
        ),
    )
    assert (
        Ng(h, c)
        and Uq(
            EN(
                "python3 -c \"p=Path('tests/test_seq97.py');p.write_text('x');p=Path('README.md')\""
            )["wrote_test"]
        )
        and QS(
            EN(
                "python3 -c \"p=Path('README.md');p.write_text('x');p=Path('tests/test_seq97.py')\""
            )["wrote_test"]
        )
    )


def test_round98_idle():
    B9()
    _, j, k, l, f = Ro()
    h = EP()
    g = Es()
    a = W()
    d, b = EW(a, j)
    H(b, "go")
    UA(a, g)
    assert (
        w(QC(Ni(a, "mcp__unitares-governance__store_finding", {"summary": "s"}), a))
        and _Z(QC(Ni(a, "mcp__unitares-governance__sync_state", {"response_text": "s"}), a))
        and _Z(SA(Ni(a, "mcp__unitares-governance__use_tool", At("sync_state", RX())), AS(a)))
        and Cg(Ac(a, d, "mcp_unitares-governance_sync_state", RX()))
        and Cg(Ac(a, d, "mcp_unitares-governance_search_shared_memory", {"query": "q"}))
        and w(
            QC(
                Ni(
                    a,
                    "mcp__unitares-governance__sync_state",
                    {"client_session_id": F, "response_text": "x"},
                ),
                a,
            )
        )
    )
    b = _0(j)
    _c = HE(b)
    _b = O0.Event()
    _f = O0.Event()

    def n(_u, pl, *_r):
        if R1(pl, "name") == "identity":
            _b.set()
            _f.wait(3)
            return ({"result": Qa(C, "agent-c9e0ec04-30e-rot98", CJ)}, 1, "")
        return ({"result": RI()}, 1, "")

    _9(iS, "_post_json", n)
    _j = []
    e = O0.Thread(
        target=lambda: SU(_j, R2(_c, {"name": "identity", "arguments": Qj(C)}, headers={}))
    )
    e.start()
    _b.wait(3)
    assert (
        R2(_c, {"name": "sync_state", "arguments": {"response_text": "mid"}}, headers={})[0] == 200
    )
    _f.set()
    e.join(3)
    assert (
        _j[0][1]["sidecar"]["identity_cache_update"] == "updated"
        and i(b)["client_session_id"] == "agent-c9e0ec04-30e-rot98"
    )
    c = _0(j)
    b = HE(c)
    _9(
        iS,
        "_post_json_any",
        lambda *a: (_R(c, j, l=U, i=T, h=Ab(c)), ({"result": RN(), "id": 1}, 200, 1, ""))[1],
    )
    R6(b, Ul(1, "sync_state", {"response_text": "Y"}), headers={}, path="/mcp/")
    assert "last_checkin_ts" not in i(c)
    _9(
        iS,
        "submit_checkin",
        lambda **a: (
            _R(c, j, l="22222222-2222-4222-8222-222222222222", i="agent-tc98-b", h=Ab(c)),
            "sent",
        )[1],
    )
    R7(b, {"response_text": "tc"}, headers={})
    d = W()
    u = {"success": A, "resumed": A, "bound_identity": RM()}
    assert (
        "last_checkin_ts" not in i(c)
        and Uj(d, "mcp__unitares-governance__identity", Qj(C), u)
        and T5(d)
        and (DN(HE(d), "identity", d, {"result": Qq(U, T)}, Qj(C)) == "refused_failed_response")
    )
    e = W()
    b, a = q(e)
    H(
        a,
        "go",
        *BR(2, Qj(C), "k10", u, k),
        *_X(4, Qg(F), "k11", RY({"uuid": C, "client_session_id": T}), l),
        *Ug(6, "G", f),
    )
    Fj(Fm(e, b, [x]), c=e)
    assert T5(e) and Uq(Bc(_J(e, b, [x]), e, h=A)[1]["foreign_tainted"])
    f = W()
    _R(f, j, {"host_session_id": f, "continuity_token": "v1.secret-98"})
    assert (
        UW(h, f, "mcp__unitares-governance__sync_state", R9(), "i")
        and Na(
            AR(
                "post-checkin",
                Qn(
                    f,
                    "i",
                    "mcp__unitares-governance__sync_state",
                    R9(),
                    AI({"success": A, "raw_governance": {"refused": A}}),
                ),
                h,
            )
        )
        and ("last_checkin_ts" not in i(f))
        and UW(h, f, "mcp__unitares-governance__sync_state", R9(), "g")
        and Na(
            AR(
                "post-checkin",
                Qn(f, "g", "mcp__unitares-governance__sync_state", R9(), AI(RN())),
                h,
            )
        )
        and ("last_checkin_ts" in i(f))
    )
    h, a = _3(j)
    X(
        a,
        h,
        ("usm98", k),
        Ud(
            "cp seed.py tests/test_same98.py && pytest tests/test_same98.py -q",
            h,
            k,
            "usm98",
            "FAILED tests/test_same98.py::test_a\n1 failed in 0.1s\n",
        ),
        Ud(O("same98"), h, l, "usm98", "FAILED tests/test_same98.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(a, h)


def test_round99_idle():
    B9()
    _, h, l, n, j, u = _i(50, 40, 30, 20, 10)
    g = Es()
    a = _0(h)
    ba.touch(a, C, F)
    UA(a, g)
    Rf(ba.activity_path(a), (g, g))
    assert (
        "pass client_session_id explicitly"
        in QC(Ni(a, "mcp__unitares-governance__sync_state", RX()), a)["hookSpecificOutput"][
            "permissionDecisionReason"
        ]
        and Uj(a, "mcp__unitares-governance__identity", Qg(F), Qa(C, F, CJ))
        and QS(Rl(Ao(a), a))
        and (
            QC(Ni(a, "mcp__unitares-governance__sync_state", RX()), a)["hookSpecificOutput"][
                "updatedInput"
            ]["client_session_id"]
            == F
        )
    )
    b = W("io99")
    _R(b, h, {"host_session_id": b, "onboard_origin": "harness_backstop"})
    UA(b, g)
    assert (
        Uj(
            b,
            "mcp__unitares-governance__identity",
            RC(),
            Qc("22222222-2222-4222-8222-222222222222", "agent-io99", "created"),
        )
        and i(b)["onboard_origin"] == "agent"
    )
    c = _0(h)
    assert Ds(c, {"structuredContent": RS(U)})["status"] == "onboard_failed" and i(c)["uuid"] == C
    d, a = _3(h)
    X(
        a,
        d,
        ("ucu99", l),
        Eq(d, "ucu99", Dm(), D(A9()), l),
        GS(d, "ucu99", Qj(U), D(Rc(C, F, CJ)), n),
        P9("ucu99", d, j),
    )
    assert S5(_m(d, a), d) == [] and Uq(Ar(d)["foreign_tainted"])
    e, k = _3(h)
    X(k, e, ("ucf99", l), GS(e, "ucf99", {"agent_uuid": U}, D(Rc(U, T, CJ)), l), P9("ucf99", e, n))
    assert S5(_m(e, k), e) == [] and Uq(Ar(e)["foreign_tainted"])
    f, a = _3(h)
    X(
        a,
        f,
        ("uor99", l),
        Ue("pytest tests/test_ord99.py -q && cp seed.py tests/test_ord99.py", f, l, "uor99"),
        Ud(
            "pytest tests/test_ord99.py -q",
            f,
            n,
            "uor99",
            "FAILED tests/test_ord99.py::test_a\n1 failed in 0.1s\n",
        ),
        Ud(
            "pytest tests/test_ord99.py -q",
            f,
            j,
            "uor99",
            "FAILED tests/test_ord99.py::test_a\n1 failed in 0.1s\n",
        ),
    )
    assert Ng(a, f)


def test_round100_idle():
    B9()
    _, f, l, h, b = Ro()
    g = Es()
    a = _0(f)
    UA(a, g)
    assert (
        w(QC(Ni(a, "mcp__unitares-governance__check_working_state", {}), a))
        and w(UZ(a, a, "mcp__unitares-governance__get_governance_metrics", {}))
        and w(UZ(a, a, "mcp__unitares-governance__use_tool", At("dialectic", {"action": "get"})))
        and _Z(
            UZ(
                a,
                a,
                "mcp__unitares-governance__use_tool",
                RG({"client_session_id": I, "response_text": "x"}),
            )
        )
    )
    b = W()
    BI(Ao(b), {**FW(b, C, F, "pid:999999:other", f), "host_session_id": b})
    assert (
        _Z(Sv(QT(DQ(b, "mcp__unitares-governance__identity", RC(), "g"))))
        and _Z(UZ(b, b, "mcp__unitares-governance__use_tool", At("identity", RC())))
        and Ns(b, "g", "mcp__unitares-governance__identity", RC(), A9())
        and (i(b)["uuid"] == C)
        and Uq(i(b)["prior_process"])
    )
    c = W()
    a, k = EW(c, f)
    H(
        k,
        "go",
        *JJ(
            2,
            "cp seed.py tests/test_ac100.py && pytest tests/test_ac100.py -q",
            "B",
            l,
            "FAILED tests/test_ac100.py::test_a\n1 failed in 0.1s\n",
            j=1,
        ),
        *JJ(4, O("ac100"), "i", h, "FAILED tests/test_ac100.py::test_a\n1 failed in 0.1s\n", j=1),
    )
    assert H6(Fo(a, c)) == ["test_failed"]
    d = W()
    u, a = EW(d, f)
    H(a, "go", *BR(2, {"agent_uuid": C}, "k10", Rc(C, "agent-rot100", CJ), l))
    Fj(Fm(d, u, [x]), c=d)
    assert (
        i(d)["client_session_id"] == "agent-rot100"
        and TH("file:///C:/Users/dev/repo") == ("C:/Users/dev/repo", M)
        and (TH("C:\\Users\\dev\\repo") == ("C:/Users/dev/repo", M))
        and (
            EN(
                [".venv\\Scripts\\pytest.exe", "C:\\Users\\dev\\repo\\tests\\test_win.py", "-q"],
                cwd="C:\\Users\\dev\\repo",
            )["targets"]
            == ["tests/test_win.py"]
        )
        and (
            EN(
                ".venv/Scripts/pytest.exe C:/Users/dev/repo/tests/test_win.py -q",
                cwd="C:/Users/dev/repo",
            )["targets"]
            == ["tests/test_win.py"]
        )
    )
    Tr.delattr(os, "geteuid", raising=M)
    Tr.delattr(os, "getuid", raising=M)
    Tr.delattr(os, "O_NONBLOCK", raising=M)
    assert to._read_private_file_text(Ao(b)) != ""
    GJ(Fi(J) / k9)


def test_round101_idle():
    B9()
    _, l, k, u, n = Ro()
    h = EP()
    g = Es()
    a = _0(l)
    UA(a, g)
    b = W()
    assert (
        "check_working_state directly"
        not in QC(Ni(a, "mcp__unitares-governance__identity", {}), a)["hookSpecificOutput"][
            "permissionDecisionReason"
        ]
        and _Z(
            UZ(a, a, "mcp__unitares-governance__agent", {"action": "g", "agent_id": "target-ag"})
        )
        and _Z(
            UZ(
                a,
                a,
                "mcp__unitares-governance__use_tool",
                At("agent", {"action": "g", "agent_id": "target-ag"}),
            )
        )
        and (ba.mark(x, AS(a)) == "marked_prior_process")
        and (i(a)["prior_process_reason"] == "idle")
        and _Z(UZ(a, a, "mcp__unitares-governance__store_finding", {"summary": "s"}))
        and w(QC(Ni(a, "mcp__unitares-governance__check_working_state", {}), a))
        and Uj(
            a,
            "mcp__unitares-governance__start_session",
            RC(),
            {
                "success": A,
                "agent_uuid": "22222222-2222-4222-8222-222222222222",
                "client_session_id": "agent-m101",
                "is_new": A,
            },
        )
        and (i(a)["uuid"] == "22222222-2222-4222-8222-222222222222")
        and QS(i(a)["prior_process"])
        and (
            QC(Ni(a, "mcp__unitares-governance__sync_state", {"response_text": "ok"}), a)[
                "hookSpecificOutput"
            ]["updatedInput"]["client_session_id"]
            == "agent-m101"
        )
        and Uj(b, "mcp__unitares-governance__start_session", RC(), RS(U))
        and T5(b)
    )
    c = _0(l)
    Av("bump-edit", "--workspace", x, "--slot", c, "--file-path", "a.py", h)
    assert (
        UW(h, c, "mcp__unitares-governance__sync_state", R9(), "i")
        and Na(
            AR(
                "post-checkin",
                AH(
                    c,
                    "i",
                    "mcp__unitares-governance__sync_state",
                    R9(),
                    AI(
                        {
                            "success": A,
                            "status": "unbound",
                            "unbound_reason": {"reason": "session_resolve_miss"},
                        }
                    ),
                ),
                h,
            )
        )
        and ("last_checkin_ts" not in i(c))
        and (Sv(Av("get", "milestone", "--workspace", x, "--slot", c, h))["edit_count"] == 1)
    )
    d = W()
    e = W()
    AX(d, l)
    assert Na(Av("snapshot-session", "--workspace", x, "--slot", d, "--event-id", "sh101", h))
    j = Rd(J, "sh101")
    assert (
        Nb(j)
        and QS(sc.consume_snapshot_and_record_subagent_proof(J, e, "sh101", T, U))
        and Nb(j)
        and UX(
            h,
            e,
            "sh101",
            "mcp__unitares-governance__start_session",
            {"force_new": A, "spawn_reason": "subagent"},
            A9(),
        )
        and Nb(j)
    )
    f, a = _3(l)
    X(
        a,
        f,
        ("u101", k),
        Ue("cp seed.py tests/test_new101.py && pytest tests/unit -q", f, k, "u101"),
        Ud(
            "pytest tests/test_new101.py -q",
            f,
            u,
            "u101",
            "FAILED tests/test_new101.py::test_a\n1 failed in 0.1s\n",
        ),
        Ud(
            "pytest tests/test_new101.py -q",
            f,
            n,
            "u101",
            "FAILED tests/test_new101.py::test_a\n1 failed in 0.1s\n",
        ),
    )
    assert Ng(a, f)


def test_round102_anchored():
    B9()
    _, h, k, u = Rh()
    g = Es()
    a = _0(h)
    UA(a, g)
    assert (
        _Z(UZ(a, a, "mcp__unitares-governance__knowledge", {"action": "audit"}))
        and _Z(UZ(a, a, "mcp__unitares-governance__knowledge", {"action": "notices"}))
        and w(UZ(a, a, "mcp__unitares-governance__dialectic", {}))
        and w(UZ(a, a, "mcp__unitares-governance__calibration", {}))
    )
    Hl()
    _A("UNITARES_ORCHESTRATED", "1")
    _A("UNITARES_CLIENT_SESSION_ID", "agent:/thread-102")
    _A("UNITARES_ORCHESTRATED_OWNER_PID", R(hQ()))
    assert (
        "never force_new=true"
        in UZ(a, a, "mcp__unitares-governance__store_finding", {"summary": "s"})[
            "hookSpecificOutput"
        ]["permissionDecisionReason"]
    )
    Nc("UNITARES_ORCHESTRATED")
    Nc("UNITARES_CLIENT_SESSION_ID")
    Nc("UNITARES_ORCHESTRATED_OWNER_PID")
    Nc("UNITARES_HOOK_HOST_PID")
    b = W()
    assert (
        Ns(
            a,
            "Q",
            "mcp__unitares-governance__identity",
            {"client_session_id": F, "resume": A},
            {
                "success": A,
                "resumed": A,
                "agent_uuid": C,
                "client_session_id": F,
                "identity_assurance": Qk("weak"),
            },
        )
        and Uq(Rl(Ao(a), a))
        and Ns(
            b,
            "R",
            "mcp__unitares-governance__identity",
            {"client_session_id": "S"},
            {
                "success": A,
                "status": "unbound",
                "next_action": {"tool": "start_session"},
                "bound_identity": RM(),
            },
        )
        and T5(b)
    )
    c = _0(h)
    EO(c, T, U, owner_uuid=C)
    a = "mcp__unitares-governance__bind_session"
    assert (
        Mz(c, a, {"client_session_id": "agent-c9e0ec04-30e-d1"}, "P")
        and Mz(c, a, {"client_session_id": "agent-c9e0ec04-30e-d2"}, "M")
        and Ns(
            c,
            "P",
            a,
            {"client_session_id": "agent-c9e0ec04-30e-d1"},
            QY(C, "agent-c9e0ec04-30e-d1"),
        )
        and Ns(
            c,
            "M",
            a,
            {"client_session_id": "agent-c9e0ec04-30e-d2"},
            QY(C, "agent-c9e0ec04-30e-d2"),
        )
        and (i(c)["client_session_id"] == "agent-c9e0ec04-30e-d2")
        and Mz(c, a, {"client_session_id": "agent-c9e0ec04-30e-d3"}, "H")
        and Mz(c, a, {"client_session_id": "agent-c9e0ec04-30e-d4"}, "G")
        and Ns(
            c,
            "G",
            a,
            {"client_session_id": "agent-c9e0ec04-30e-d4"},
            QY(C, "agent-c9e0ec04-30e-d4"),
        )
        and Ns(
            c,
            "H",
            a,
            {"client_session_id": "agent-c9e0ec04-30e-d3"},
            QY(C, "agent-c9e0ec04-30e-d3"),
        )
        and (i(c)["client_session_id"] == "agent-c9e0ec04-30e-d4")
        and Mz(c, a, {"client_session_id": "agent-c9e0ec04-30e-d5"}, "B")
        and Mz(c, a, {"client_session_id": "agent-c9e0ec04-30e-d6"}, "i")
        and Ns(
            c,
            "B",
            a,
            {"client_session_id": "agent-c9e0ec04-30e-d5"},
            QY(C, "agent-c9e0ec04-30e-d5"),
        )
        and Ns(
            c,
            "i",
            a,
            {"client_session_id": "agent-c9e0ec04-30e-d6"},
            QY(C, "agent-c9e0ec04-30e-d6"),
        )
        and (i(c)["client_session_id"] == "agent-c9e0ec04-30e-d6")
    )
    d = AX(W(), h)
    b = TB
    _9(M0, "advance_clear_generation_unlocked", lambda *a: (_ for _ in ()).throw(OSError("ro")))
    with LS(OSError):
        TC(d, home_path=d)
    assert Uq(M0.home_session_mirror_is_valid(d))
    _9(M0, "advance_clear_generation_unlocked", b)
    e, a = _3(h)
    X(
        a,
        e,
        ("g", k),
        {
            "type": "event_msg",
            "timestamp": k,
            "payload": {
                "type": "item_completed",
                "thread_id": e,
                "turn_id": "g",
                "item": {
                    "id": "T",
                    "type": "FileChange",
                    "status": "rejected",
                    "path": "tests/test_rj102.py",
                },
            },
        },
        Ud(O("rj102"), e, u, "g", "FAILED tests/test_rj102.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(a, e)

    class l:
        LK_NBLCK = 1
        LK_UNLCK = 2
        held = M

        @classmethod
        def locking(cls, _fd, mode, _n):
            if mode == 1:
                if cls.held:
                    raise OSError("busy")
                cls.held = A
            else:
                cls.held = M

    _9(to, "fcntl", I)
    _9(to, "msvcrt", l)
    _9(sl, "_fc_sl", I)
    _9(sl, "_ms_sl", l)
    with TG(J / "w102.lck", timeout_s=0.01, err_msg="busy102"):
        assert Uq(l.held)
        with LS(TJ):
            with TG(J / "w102.lck", timeout_s=0.01, err_msg="busy102"):
                pass
    assert QS(l.held)
    j = TE(J / "sl102.lck", timeout_s=0.01)
    assert Sf(j, int) and j >= 0 and Uq(l.held) and w(TE(J / "sl102.lck", timeout_s=0.01))
    sl._release_subagent_lock(j)
    assert QS(l.held)


def test_round103_unbound():
    B9()
    _, u, h, l, n = Ro()
    f = EP()
    g = Es()
    a = _0(h)
    UA(a, g)
    assert (
        Un(
            HE(a),
            a,
            {
                "success": A,
                "resumed": A,
                "agent_uuid": C,
                "client_session_id": F,
                "identity_assurance": {"caller_proven": M, "tier": "weak"},
            },
            tool_name="identity",
        )
        == "refused_weak_assurance"
        and Uq(Rl(Ao(a), a))
        and w(
            Fz(
                {
                    "success": A,
                    "is_new": A,
                    "status": "unbound",
                    "agent_uuid": U,
                    "client_session_id": T,
                }
            )
        )
        and w(
            Fz(
                {
                    "success": A,
                    "is_new": A,
                    "unbound_reason": "session_resolve_miss",
                    "agent_uuid": U,
                    "client_session_id": T,
                }
            )
        )
        and w(
            Fz(
                {
                    "success": A,
                    "is_new": A,
                    "state_summary": {"status": "session_unbound"},
                    "agent_uuid": U,
                    "client_session_id": T,
                }
            )
        )
    )
    b = W()
    c = W()
    AX(b, h)
    Av("bump-edit", "--workspace", x, "--slot", b, "--file-path", "a.py", f)
    assert Na(Av("snapshot-session", "--workspace", x, "--slot", c, "--event-id", "kck103", f))
    a = Rd(J, "kck103")
    assert (
        UW(f, b, "mcp__unitares-governance__sync_state", R9(), "kck103b")
        and Na(
            AR(
                "post-checkin",
                AH(
                    b,
                    "kck103",
                    "mcp__unitares-governance__sync_state",
                    R9(),
                    {
                        "Ok": {
                            "raw_governance": {"success": A, "bound": M, "status": "rebind_refused"}
                        }
                    },
                ),
                f,
            )
        )
        and Nb(a)
        and ("last_checkin_ts" not in i(b))
        and (Sv(Av("get", "milestone", "--workspace", x, "--slot", b, f))["edit_count"] == 1)
    )
    d, k = _3(h)
    X(
        k,
        d,
        ("u103a", u),
        Ue("cp seed.py tests/test_pre103.py", d, u, "u103a"),
        Ud(O("pre103"), d, l, "u103a", "FAILED tests/test_pre103.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(k, d)
    e, j = _3(h)
    X(
        j,
        e,
        ("u103b", l),
        Ud(
            "pytest tests/test_sc103.py && cp seed.py tests/test_sc103.py",
            e,
            l,
            "u103b",
            "FAILED tests/test_sc103.py::test_a\n1 failed in 0.1s\n",
        ),
        Ud(O("sc103"), e, n, "u103b", "FAILED tests/test_sc103.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(j, e)


def test_round104_idle():
    B9()
    _, _a, _b, _k = Rh()
    g = Es()
    a = _0(_a)
    UA(a, g)
    ba.mark(J, AS(a))
    assert (
        Mz(a, "mcp__unitares-governance__start_session", Qo(C, "dispatch"), "H")
        and Ns(
            a, "H", "mcp__unitares-governance__start_session", Qo(C, "dispatch"), TP("agent-d104")
        )
        and (i(a)["uuid"] == C)
        and Uq(i(a)["prior_process"])
        and Au(AS(a), "agent-d104") == "22222222-2222-4222-8222-222222222222"
    )
    b = _0(_a)
    UA(b, g)
    c = W()
    assert (
        Mz(b, "mcp__unitares-governance__start_session", Qo(C, "explicit"), "G")
        and Ns(
            b,
            "G",
            "mcp__unitares-governance__start_session",
            Qo(C, "explicit"),
            {
                "success": A,
                "lineage_rejected": A,
                "agent_uuid": "22222222-2222-4222-8222-222222222222",
                "client_session_id": "agent-lr104",
            },
        )
        and (i(b)["uuid"] == C)
        and Mz(c, "mcp__unitares-governance__bind_session", {"client_session_id": "B"}, "i")
        and Ns(
            c,
            "i",
            "mcp__unitares-governance__bind_session",
            {"client_session_id": "B"},
            {"success": A, "bound_identity": {"uuid": U, "client_session_id": T}},
        )
        and T5(c)
    )
    AX(c, _a)
    assert (
        Mz(c, "mcp__unitares-governance__identity", {"client_session_id": "c-rot104"}, "g")
        and Ns(
            c,
            "g",
            "mcp__unitares-governance__identity",
            {"client_session_id": "c-rot104"},
            {"success": A, "bound_identity": {"uuid": C, "client_session_id": "c-rot104"}},
        )
        and (i(c)["client_session_id"] == F)
    )
    d = _0(_a)
    j = []
    a = HE(d)
    k = a.ensure_session

    def l(sl_x):
        a = k(sl_x)
        AX(d, _a, l="22222222-2222-4222-8222-222222222222", i="agent-b104")
        return a

    _9(a, "ensure_session", l)
    import identity_sidecar as iS

    _9(iS, "submit_checkin", lambda **a: SU(j, (a["uuid"], a["client_session_id"])) or "sent")
    assert R7(a, {"response_text": "ok"}, {})[0] == 409 and j == []
    e, a = _3(_a)
    X(
        a,
        e,
        ("M", _b),
        Ue("true || cp seed.py tests/test_or104.py", e, _b, "M"),
        Ud(O("or104"), e, _k, "M", "FAILED tests/test_or104.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(a, e)
    if hasattr(os, "mkfifo"):
        a = J / "fifo104"
        os.mkfifo(So(R(a), "fifo104", "fifo104.clear-generation"))
        assert M0.read_clear_generation_unlocked(a) == 0
    f = W()
    _, h = q(f)
    AX(f, _a)
    h.write_text(
        "\n".join(
            (
                D(a)
                for a in (
                    {"step_index": 1, "type": "USER_INPUT", "user_input": "t1"},
                    {
                        "step_index": 2,
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "id": "e1",
                                "name": "edit_file",
                                "args": {"Path": "tests/test_ag104.py"},
                            }
                        ],
                    },
                    {"step_index": 3, "type": "GENERIC", "status": "DONE", "content": "edited"},
                    {"step_index": 4, "type": "USER_INPUT", "user_input": "t2"},
                    {
                        "step_index": 5,
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "id": "c1",
                                "name": "run_command",
                                "args": {"CommandLine": O("ag104"), "Cwd": "/workspace"},
                            }
                        ],
                    },
                    {
                        "step_index": 6,
                        "type": "GENERIC",
                        "status": "DONE",
                        "content": f"{'Created At: '}{_b}{'\nCompleted At: '}{_k}\n{'Command exited with code 1.\n\nCommand output:\n'}{'FAILED '}{'tests/test_'}ag104{'.py::test_'}a\n{'1 failed in 0.1s\n'}",
                    },
                )
            )
        )
        + "\n"
    )
    a, _ = to.collect_agy_commands(
        {"conversationId": f, "transcriptPath": R(h), "workspacePaths": [S]},
        {"offset": 0},
        slot=f,
        home=J,
        **y(h=C, d=F),
    )
    assert CX(a) and Uq(a[0]["command"]["prior_test_edit"])


def test_round105_guards():
    B9()
    _, j, k, e, l, n = _i(50, 40, 30, 20, 10)
    g = Es()
    a = _0(j)
    U8(Ao(a), lambda _: {**FW(a, C, F, "pid:999999:old", j), "host_session_id": a})
    assert (
        i(a)["prior_process"] is A
        and Mz(a, "mcp__unitares-governance__start_session", Qo(C, "explicit"), "g")
        and Ns(
            a, "g", "mcp__unitares-governance__start_session", Qo(C, "explicit"), TP("agent-rs105")
        )
        and (i(a)["uuid"] == "22222222-2222-4222-8222-222222222222")
        and QS(i(a)["prior_process"])
    )
    b = _0(j)
    f = []
    c = HE(b)
    h = c.ensure_session

    def o(sl_x):
        a = h(sl_x)
        TC(Ao(b), home_path=Ao(b))
        return a

    _9(c, "ensure_session", o)
    _9(iS, "submit_checkin", lambda **a: SU(f, a) or "sent")
    assert R7(c, {"response_text": "ok"}, {})[0] == 409 and f == []
    c = W()
    _, d = q(c)
    d.write_text(
        "\n".join(
            (
                D(a)
                for a in (
                    {"step_index": 1, "type": "USER_INPUT", "user_input": "go"},
                    {
                        "step_index": 2,
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "id": "b1",
                                "name": "mcp_unitares-governance_bind_session",
                                "args": {"client_session_id": "c-nb105"},
                            }
                        ],
                    },
                    {
                        "step_index": 3,
                        "type": "GENERIC",
                        "status": "DONE",
                        "content": D(
                            {
                                "success": A,
                                "bound_identity": {"uuid": U, "client_session_id": "c-nb105"},
                            }
                        ),
                    },
                )
            )
        )
        + "\n"
    )
    assert QS(Fj(D({"conversationId": c, "milestone": R(d)}), c=c))
    d, c = _3(j)
    X(
        c,
        d,
        ("u105", k),
        RV(
            k,
            {
                "type": "item_started",
                "thread_id": d,
                "turn_id": "u105",
                "item": {"id": "inf105", "type": "CommandExecution", "command": O("inf105")},
            },
        ),
        RV(
            e,
            {
                "type": "item_completed",
                "thread_id": d,
                "turn_id": "u105",
                "item": {
                    "id": "B",
                    "type": "FileChange",
                    "status": "completed",
                    "path": "tests/test_inf105.py",
                },
            },
        ),
    )
    assert D4(c, d, "skip_nothing_new") == []
    N(
        c,
        AY(
            "inf105",
            O("inf105"),
            d,
            l,
            "u105",
            "FAILED tests/test_inf105.py::test_a\n1 failed in 0.1s\n",
        ),
        Ud(O("inf105"), d, n, "u105", "FAILED tests/test_inf105.py::test_a\n1 failed in 0.1s\n"),
    )
    sent_inf105 = D4(c, d)
    assert (
        H6(sent_inf105) == ["test_failed"]
        and AQ._parse_iso_timestamp_s(sent_inf105[0]["detail"]["observed_at"])
        == AQ._parse_iso_timestamp_s(l)
    )

    class r(TA):
        def log_message(s, *_a):
            pass

        def do_GET(s):
            Sg(s, 200)
            Sh(s)
            Rs(s.wfile, b'{"status":"ok"}')

        def do_POST(s):
            Sg(s, 500)
            Sh(s)

    c = TF(("127.0.0.1", 0), r)
    Sx(c).start()
    try:
        e = W()
        AX(e, j)
        UA(e, g)
        k = AR(
            "session-start",
            {"session_id": e, "source": "i"},
            {
                **EP(),
                "UNITARES_SERVER_URL": f"http://{'127.0.0.1'}:{Sc(c)[1]}",
                "UNITARES_AUTO_ONBOARD": "on",
            },
            c="claude",
        )
    finally:
        c.shutdown()
        Sd(c)
    assert (
        Na(k)
        and "UNITARES Governance: ONLINE" in SV(k)
        and ("already bound" not in SV(k))
        and ("IDLE" not in SV(k))
    )


def test_round106_guards():
    B9()
    _, g, _ = _i(30, 10)
    b = EP()
    d = _0(g)
    c = F7() - 3600
    ba.touch(d, C, F, at=c)
    l = "post-stale-binding"
    u = BP() / "session-snapshots"
    e = {"force_new": A, "spawn_reason": "dispatch"}
    assert (
        Na(
            QT(
                DQ(d, "mcp__unitares-governance__store_finding", {"summary": "ok"}, "G"),
                b,
                c="claude",
            )
        )
        and Na(
            AR(
                l,
                AH(
                    d,
                    "G",
                    "mcp__unitares-governance__store_finding",
                    {"summary": "ok"},
                    AI({"success": A, "stored": A}),
                ),
                b,
                c="claude",
            )
        )
        and ((ba.last_active(Ao(d), d, C, F) or 0) > c + 100)
        and QS(
            oh.is_successful_onboard(
                oh.unwrap_tool_response(
                    {"success": A, "bound_identity": {"uuid": U, "client_session_id": T}}
                )
            )
        )
    )
    f, h = (W(), W())
    AX(f, g)
    U8(Ao(f), lambda a: {**a, "prior_process": A})
    AX(h, g)
    assert (
        UW(b, f, "mcp__unitares-governance__start_session", Qo(C, "explicit"), "same-ev106")
        and UW(b, h, "mcp__unitares-governance__start_session", e, "same-ev106")
        and UX(
            b,
            h,
            "same-ev106",
            "mcp__unitares-governance__start_session",
            e,
            R0(BO("88"), "agent-ch106"),
        )
        and UX(
            b,
            f,
            "same-ev106",
            "mcp__unitares-governance__start_session",
            Qo(C, "explicit"),
            TP("agent-s106"),
        )
        and (i(f)["uuid"] == "22222222-2222-4222-8222-222222222222")
        and (Au(D({"session_id": h}), "agent-ch106") == BO("88"))
    )
    a = QT(DQ(h, "mcp__unitares-governance__sync_state", {"summary": "x"}, "ev106\ninj"), b)
    assert (
        Na(a)
        and Sv(a)["hookSpecificOutput"]["updatedInput"]["client_session_id"] == F
        and (
            to._extract_py_written_paths(
                "def f():\n Path('tests/test_u106.py').write_text('x')\nif False:\n Path('tests/test_d106.py').write_text('x')"
            )
            == []
        )
    )
    e = W()
    AX(e, g, l="22222222-2222-4222-8222-222222222222", i="agent-ow106")
    EO(e, "g", U, owner_uuid=C)
    EO(e, "i", BO("77"), owner_uuid="22222222-2222-4222-8222-222222222222")
    assert (
        Uq(sl.clear_subagent_session_proofs(e, home=J, evict_owner_uuid=C))
        and Au(D({"session_id": e}), "i") == BO("77")
        and w(Au(D({"session_id": e}), "g"))
    )
    for e, a in enumerate(
        (
            {"Err": "fail"},
            {"Ok": {"success": M}},
            {"success": A, "raw_governance": {"refused": A}},
            AI({"success": A, "session_key": T}),
            AI({"success": A, "surface_context": {"client_session_id": T}}),
        )
    ):
        ba.touch(d, C, F, at=c)
        assert (
            Na(
                QT(
                    DQ(d, "mcp__unitares-governance__store_finding", {"summary": "ok"}, f"kb7_{e}"),
                    b,
                    c="claude",
                )
            )
            and Na(
                AR(
                    l,
                    AH(
                        d,
                        f"kb7_{e}",
                        "mcp__unitares-governance__store_finding",
                        {"summary": "ok"},
                        a,
                    ),
                    b,
                    c="claude",
                )
            )
            and (ba.last_active(Ao(d), d, C, F) == SB(c))
        )
    for e, a in enumerate(
        (
            AI({"success": A, "client_session_id": T}),
            AI({"success": A, "surface_context": {"client_session_id": T}}),
        )
    ):
        assert (
            UW(b, d, "mcp__unitares-governance__sync_state", {"response_text": "ck"}, f"kcf8_{e}")
            and Na(
                KY(
                    "post-checkin",
                    b=b,
                    c=J,
                    d=D(
                        AH(
                            d,
                            f"kcf8_{e}",
                            "mcp__unitares-governance__sync_state",
                            {"response_text": "ck", "client_session_id": F},
                            a,
                        )
                    ),
                )
            )
            and ("last_checkin_ts" not in i(d))
        )
    assert (
        UW(b, d, "mcp__unitares-governance__sync_state", {"response_text": "ck"}, "H")
        and Na(
            KY(
                "post-checkin",
                b=b,
                c=J,
                d=D(
                    AH(
                        d,
                        "H",
                        "mcp__unitares-governance__sync_state",
                        {"response_text": "ck", "client_session_id": F},
                        AI({"success": A}),
                    )
                ),
            )
        )
        and (list(u.iterdir()) == [])
        and ("last_checkin_ts" in i(d))
        and UW(
            b, "resume_failed", "mcp__unitares-governance__start_session", {"force_new": A}, "kc7"
        )
        and UW(b, "review+demo", "mcp__unitares-governance__start_session", {"force_new": A}, "kc7")
        and UX(
            b,
            "resume_failed",
            "kc7",
            "mcp__unitares-governance__start_session",
            {"force_new": A},
            Z(C, F),
        )
        and UX(
            b,
            "review+demo",
            "kc7",
            "mcp__unitares-governance__start_session",
            {"force_new": A},
            Z("22222222-2222-4222-8222-222222222222", "agent-c7"),
        )
        and (i("resume_failed")["uuid"] == C)
        and (i("resume_failed")["host_session_id"] == "resume_failed")
        and (list(u.iterdir()) == [])
        and EO("tm_8", "R", U)
        and UW(b, "tm_8", "mcp__unitares-governance__start_session", {"force_new": A}, "kc8")
        and UW(b, "tm.8", "mcp__unitares-governance__start_session", {"force_new": A}, "kc8")
        and UX(
            b,
            "tm_8",
            "kc8",
            "mcp__unitares-governance__start_session",
            {"force_new": A},
            Z("22222222-2222-4222-8222-222222222222", "agent-u8"),
        )
        and (sc._read_session_snapshot(J, "kc8", "tm.8")["host_session_id"] == "tm.8")
        and (Au(D({"session_id": "tm_8"}), "R") == U)
        and Su(D({"session_id": "tm.8"}), "R")
        and UX(
            b, "tm.8", "kc8", "mcp__unitares-governance__start_session", {"force_new": A}, Z(C, F)
        )
        and (list(u.iterdir()) == [])
    )
    j = []
    u = HE("resume_failed")
    k = u.ensure_session

    def n(sl_x):
        a = k(sl_x)
        U8(
            Ao("resume_failed"),
            lambda _: {
                "uuid": "22222222-2222-4222-8222-222222222222",
                "client_session_id": "agent-c7",
                "slot": "review+demo",
                "schema_version": 2,
            },
        )
        return a

    _9(u, "ensure_session", n)
    _9(iS, "submit_checkin", lambda **a: SU(j, a) or "sent")
    _9(iS, "_post_json", lambda *a: (SU(j, a), ({}, 1, ""))[1])
    _9(iS, "_post_json_any", lambda *a: (SU(j, a), ({}, 200, 1, ""))[1])
    assert (
        R7(u, {"response_text": "ok"}, {})[0] == 409
        and R2(u, {"name": "sync_state", "arguments": {"response_text": "ok"}}, {})[0] == 409
        and (R6(u, Ul(1, "sync_state", {"response_text": "ok"}), {}, "/mcp")[0] == 409)
        and (j == [])
    )
    c, d = _i(20, 10)[1:]
    l, b = _3(g)
    X(
        b,
        l,
        ("U", c),
        Ue("cp seed.py tests/test_mix7.py", l, c, "U"),
        Ud(
            "pytest tests -q",
            l,
            d,
            "U",
            "FAILED tests/test_mix7.py::test_a\nFAILED tests/old cases/test_b.py::test_a\n2 failed in 0.1s\n",
        ),
    )
    assert Ng(b, l)
    b, u = _3(g)
    X(
        u,
        b,
        ("Y", g),
        RV(
            g,
            {
                "type": "item_completed",
                "thread_id": b,
                "turn_id": "Y",
                "item": {
                    "id": "a0",
                    "type": "FileChange",
                    "status": "completed",
                    "path": "tests/test_cd8.py",
                },
            },
        ),
        _e("P", c),
        Ud(O("cd8"), b, c, "P", "FAILED tests/test_cd8.py::test_a\n1 failed in 0.1s\n"),
    )
    assert D4(u, b, "withheld") == []
    N(u, Ud(O("cd8"), b, d, "P", "FAILED tests/test_cd8.py::test_a\n1 failed in 0.1s\n"))
    assert (
        Ng(u, b)
        and Rj("false && cp seed.py tests/test_sk9.py; true") == []
        and (
            "deny"
            in Kt(
                [R(Dk / "hooks" / "pre-governance-call"), "--host", "claude"],
                input=b'{"tool_name":"mcp__unitares-governance__sync_state"}\xff',
                env={**EP(), "UNITARES_SERVER_URL": "http://example.com:8767"},
                cwd=x,
                capture_output=A,
            ).stdout.decode("utf-8", "replace")
        )
    )
    b, u = _3(g)
    X(
        u,
        b,
        ("M", c),
        Ue("false && cp seed.py tests/test_sk9.py; true", b, c, "M"),
        Ud(O("sk9"), b, d, "M", "FAILED tests/test_sk9.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(u, b)
    b, u = _3(g)
    X(u, b, ("W", g), Eq(b, "W", P(), D(A9()), g), _e("V", c), Ue(O("f9"), b, d, "V"))
    a, d = As(u, b, J, {}, deadline=D9() - 1.0)
    assert a == [] and d["offset"] > 0 and (d["cold_gap_scan"] is A)
    a, c = As(u, b, J, d)
    assert a == [] and Uq(c["foreign_tainted"])
    b = EP()
    assert (
        UW(b, "resume_failed", "mcp__unitares-governance__start_session", {"force_new": A}, "ksl9")
        and Na(
            AR(
                "post-identity",
                {
                    "tool_use_id": "ksl9",
                    "tool_name": "mcp__unitares-governance__start_session",
                    "tool_input": {"force_new": A},
                    "tool_response": AI(Z("22222222-2222-4222-8222-222222222222", "agent-sl9")),
                },
                b,
            )
        )
        and (
            sc._read_session_snapshot(J, "ksl9", "resume_failed")["host_session_id"]
            == "resume_failed"
        )
        and UX(
            b,
            "resume_failed",
            "ksl9",
            "mcp__unitares-governance__start_session",
            {"force_new": A},
            Z(C, F),
        )
    )
    a, s2 = ("smp.9", "smp+9")
    U8(
        Ao(s2),
        lambda _: {
            "uuid": C,
            "client_session_id": "agent-p9",
            "slot": s2,
            "host_session_id": s2,
            "schema_version": 2,
        },
    )
    b = HE(a)
    assert (
        Un(
            b,
            a,
            {"success": A, "resumed": A, "agent_uuid": C, "client_session_id": F},
            arguments={"client_session_id": F},
            tool_name="identity",
        )
        == "refused_slot_collision"
        and ST(HE(s2), s2)["client_session_id"] == "agent-p9"
    )
    c = _0(g)
    b = HE(c)
    _9(
        iS,
        "_post_json_any",
        lambda *a: (
            [
                Um(1, {"success": A, "client_session_id": T}),
                Um(2, {"success": A, "resumed": A, "agent_uuid": C, "client_session_id": F}),
            ],
            200,
            1,
            "",
        ),
    )
    assert R6(
        b,
        [Ul(1, "sync_state", {"response_text": "ok"}), Ul(2, "identity", {"client_session_id": F})],
        {},
        "/mcp",
    )[0] == 200 and "last_checkin_ts" not in i(c)
    _9(
        iS,
        "_post_json_any",
        lambda *a: (
            [
                Um(1, {"success": A}),
                Um(2, {"success": A, "resumed": A, "agent_uuid": C, "client_session_id": F}),
            ],
            200,
            1,
            "",
        ),
    )
    assert R6(
        b,
        [Ul(1, "sync_state", {"response_text": "ok"}), Ul(2, "identity", {"client_session_id": F})],
        {},
        "/mcp",
    )[0] == 200 and "last_checkin_ts" in i(c)
    _, a = iS._peek_cache_snapshot(J, c)
    TC(Ao(c), home_path=Ao(c))
    U8(
        Ao(c),
        lambda _: {
            "uuid": "22222222-2222-4222-8222-222222222222",
            "client_session_id": F,
            "slot": c,
            "host_session_id": c,
            "schema_version": 2,
        },
    )
    b.stamp_session(
        c, expected_generation=a, arguments={"client_session_id": F}, response={"success": A}
    )
    assert "last_checkin_ts" not in i(c) and Rj("cp missing.py tests/test_m10.py || true") == []
    a = "s" * 270
    EO(a, "T", U)
    Ds(MR.slot_key_for_vendor_id(a), Z(C, F), host_harness="codex", raw_host_session_id=Kf(AS(a)))
    assert Au(AS(a), "T") == U
    AX(c, g)
    j10 = []
    p10 = b.prepare_tool_arguments

    def _reb10(**kw):
        r = p10(**kw)
        AX(c, g, l="22222222-2222-4222-8222-222222222222", i="agent-r10")
        return r

    _9(b, "prepare_tool_arguments", _reb10)
    _9(iS, "_post_json", lambda *a: (SU(j10, a), ({}, 1, ""))[1])
    assert (
        R2(b, {"name": "identity", "arguments": {"client_session_id": F}}, {})[0] == 409
        and j10 == []
    )
    _9(b, "prepare_tool_arguments", p10)
    k = iS._peek_cache_snapshot
    _9(iS, "_peek_cache_snapshot", lambda *a: (_ for _ in ()).throw(TimeoutError("busy")))
    assert (
        R7(b, {"response_text": "ok"}, {})[0] == 503
        and R2(b, {"name": "sync_state", "arguments": {"response_text": "ok"}}, {})[0] == 503
        and (
            R6(b, Ul(1, "sync_state", {"response_text": "ok"}), {}, "/mcp")
            == (
                503,
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "error": {"code": -32000, "message": "cache_lock_timeout"},
                },
            )
        )
    )
    _9(iS, "_peek_cache_snapshot", k)
    d = F7() - 3600
    ba.touch(c, "22222222-2222-4222-8222-222222222222", "agent-r10", at=d)
    b.stamp_session(c, response={"success": A})
    assert (
        ba.last_active(Ao(c), c, "22222222-2222-4222-8222-222222222222", "agent-r10") or 0
    ) > d + 1000
    d = F7() - 90000
    ba.touch(c, "22222222-2222-4222-8222-222222222222", "agent-r10", at=d)
    b.stamp_session(c, response={"success": A})
    assert (
        ba.last_active(Ao(c), c, "22222222-2222-4222-8222-222222222222", "agent-r10") == SB(d)
        and R8(b, c)["status"] == "inherited_binding"
    )
    a = W()
    b = HE(a)
    j = []
    _9(
        iS,
        "run_onboard",
        lambda **k: SU(j, k) or {"status": "ok", "uuid": C, "client_session_id": F},
    )
    _9(iS, "_post_json_any", lambda *a: (SU(j, a), ([], 200, 1, ""))[1])
    assert (
        R6(
            b,
            [Ul(1, "start_session", {}), Ul(2, "sync_state", {"response_text": "ok"})],
            {},
            "/mcp",
        )[0]
        == 409
        and R6(b, [Ul(1, "start_session", {}), Ul(2, "start_session", {})], {}, "/mcp")[0] == 409
        and (j == [])
        and (b.read_session(a) == {})
    )
    a = W()
    b = HE(a)
    _9(b, "ensure_session", lambda s: {"status": "onboard_in_progress"})
    _9(
        iS,
        "_post_json",
        lambda *x: (
            AX(a, g, l="22222222-2222-4222-8222-222222222222", i="agent-ip11"),
            ({"success": A}, 1, ""),
        )[1],
    )
    assert (
        R2(b, {"name": "sync_state", "arguments": {"response_text": "ok"}}, {})[0] == 503
        and b.read_session(a) == {}
    )
    a = W()
    b = EP()
    for c, d in enumerate(
        (
            {
                "success": A,
                "agent_uuid": C,
                "client_session_id": F,
                "surface_context": {"agent_uuid": "22222222-2222-4222-8222-222222222222"},
            },
            {
                "success": A,
                "agent_uuid": C,
                "client_session_id": F,
                "surface_context": {"client_session_id": T},
            },
        )
    ):
        assert (
            UW(b, a, "mcp__unitares-governance__start_session", {"force_new": A}, f"kp{c}")
            and UX(b, a, f"kp{c}", "mcp__unitares-governance__start_session", {"force_new": A}, d)
            and (not Nb(Ao(a)))
        )
    assert (
        Av(
            "set",
            "session",
            "--workspace",
            x,
            "--slot",
            "agent_1",
            "--json",
            D({"uuid": C, "client_session_id": F}),
            b,
        ).returncode
        == 0
        and i("agent_1")["host_session_id"] == "agent_1"
        and (Gu(J, D({"session_id": "agent_1"}))["uuid"] == C)
    )
    c = Fi(J) / "outcome-tracker-withheld.jsonl"
    AG(c.parent)
    c.unlink(missing_ok=A)
    os.mkfifo(c)
    d = D9()
    to._append_withheld_ledger(
        home=J, agent_uuid=C, host="codex", verdict={"emit": "none", "kind": "red_step"}
    )
    d = D9() - d
    c.unlink()
    assert d < 0.5
    l = Es()
    u, k = (BO("23"), "agent-im11")
    for c, d in enumerate(
        (
            {"force_new": A},
            {"force_new": A, "spawn_reason": "explicit"},
            {"force_new": A, "parent_agent_id": BO("99"), "spawn_reason": "explicit"},
        )
    ):
        a = W()
        AX(a, l)
        ba.touch(a, C, F, at=F7() - 172800)
        e = f"tm{c}"
        assert (
            UW(b, a, "mcp__unitares-governance__start_session", d, e)
            and UX(b, a, e, "mcp__unitares-governance__start_session", d, R0(u, k))
            and (i(a)["uuid"] == u)
            and (i(a)["client_session_id"] == k)
            and (i(a)["prior_process"] is M)
        )
        f = QT(DQ(a, "mcp__unitares-governance__sync_state", {"response_text": "ok"}), b)
        h = QT(
            DQ(
                a,
                "mcp__unitares-governance__store_finding",
                {"client_session_id": k, "summary": "ok"},
            ),
            b,
        )
        assert (
            Na(f)
            and (not _Z(Sv(f)))
            and (Sv(f)["hookSpecificOutput"]["updatedInput"]["client_session_id"] == k)
            and Na(h)
            and ("deny" not in SV(h))
        )
    for s in ("dispatch", "dialectic_reviewer"):
        a, c = (W(), _0(g))
        u, k, d = (BO("33"), "agent-" + s[:4], {"force_new": A, "spawn_reason": s})
        assert (
            UW(b, a, "mcp__unitares-governance__start_session", d, "a9")
            and UX(b, a, "a9", "mcp__unitares-governance__start_session", d, R0(u, k))
            and T5(a)
            and (Au(AS(a), k) == u)
            and UW(b, c, "mcp__unitares-governance__start_session", d, "a8")
            and UX(b, c, "a8", "mcp__unitares-governance__start_session", d, R0(u, k))
            and (i(c)["uuid"] == C)
            and (i(c)["client_session_id"] == F)
            and (Au(AS(c), k) == u)
        )
    a = W()
    AX(a, l)
    ba.touch(a, C, F, at=F7() - 172800)
    j = []
    assert ba.mark(x, AS(a)) == "marked_prior_process"

    class _H(http.server.BaseHTTPRequestHandler):
        def log_message(s, *x):
            pass

        def do_POST(s):
            q = EX(s.rfile.read(int(R1(s.headers, "Content-Length", "0"))).decode() or "{}")
            m = (R1(q, "params") or {}).get("arguments") or R1(q, "arguments") or {}
            if "response_text" in m:
                SU(j, m)
            o = D(
                {
                    "result": {
                        "content": [
                            BJ(
                                {"success": A, "verdict": "proceed"}
                                if "response_text" in m
                                else {"success": A, "uuid": C, "client_session_id": F, "resumed": A}
                            )
                        ]
                    }
                }
            ).encode()
            s.send_response(200)
            s.send_header("Content-Type", "application/json")
            s.send_header("Content-Length", R(QV(o)))
            s.end_headers()
            Rs(s.wfile, o)

    c = http.server.HTTPServer(("127.0.0.1", 0), _H)
    QH(c.serve_forever, A).start()
    try:
        d = {
            **b,
            "UNITARES_SERVER_URL": f"http://{'127.0.0.1'}:{c.server_address[1]}",
            "UNITARES_AUTO_ONBOARD": "a5",
            "UNITARES_ORCHESTRATED": "1",
            "UNITARES_CLIENT_SESSION_ID": F,
            "UNITARES_HOOK_HOST_PID": "42424",
            "UNITARES_ORCHESTRATED_OWNER_PID": "42424",
        }
        e = KY("post-stop", "--host", "codex", b=d, c=J, d=AS(a))
        f = QT(DQ(a, "mcp__unitares-governance__sync_state", {"response_text": "ok"}), d)
        assert (
            Na(e)
            and QV(j) == 1
            and (R1(j[0], "client_session_id") == F)
            and (R1(i(a), "prior_process") is M)
            and Na(f)
            and (not _Z(Sv(f)))
            and (Sv(f)["hookSpecificOutput"]["updatedInput"]["client_session_id"] == F)
        )
    finally:
        c.shutdown()
        c.server_close()
    a = _0(g)
    b = HE(a)
    _9(iS, "submit_checkin", lambda **x: "sent")
    _9(iS, "_post_json", lambda *x: ({"result": {"success": A}}, 1, ""))
    _9(iS, "_post_json_any", lambda *x: ([Um(1, {"success": A})], 200, 1, ""))
    _9(b, "stamp_session", lambda *x, **y: (_ for _ in ()).throw(TimeoutError("busy")))
    assert (
        R7(b, {"response_text": "ok"}, {})[0] == 200
        and R2(b, {"name": "sync_state", "arguments": {"response_text": "ok"}}, {})[0] == 200
        and (R6(b, Ul(1, "sync_state", {"response_text": "ok"}), {}, "/mcp")[0] == 200)
    )
    b = EP()
    a = _0(g)
    u, k = (BO("44"), "agent-sb12")
    e = {
        "session_id": a,
        "agent_id": "a4",
        "tool_use_id": "ad",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": {"force_new": A, "spawn_reason": "subagent"},
        "tool_response": AI(R0(u, k)),
    }
    assert (
        Na(QT(e, b, c="claude"))
        and Na(AR("post-identity", e, b, c="claude"))
        and (i(a)["uuid"] == C)
        and _Z(
            Sv(
                QT(
                    {
                        "session_id": a,
                        "agent_id": "a4",
                        "tool_name": "mcp__unitares-governance__sync_state",
                        "tool_input": {"client_session_id": T, "response_text": "ok"},
                    },
                    b,
                    c="claude",
                )
            )
        )
        and (
            "deny"
            not in SV(
                QT(
                    {
                        "session_id": a,
                        "agent_id": "a4",
                        "tool_name": "mcp__unitares-governance__sync_state",
                        "tool_input": {"client_session_id": k, "response_text": "ok"},
                    },
                    b,
                    c="claude",
                )
            )
        )
    )
    for d in (
        {
            "success": A,
            "is_new": A,
            "agent_uuid": C,
            "client_session_id": F,
            "surface_context": {"agent_uuid": "22222222-2222-4222-8222-222222222222"},
        },
        {
            "success": A,
            "is_new": A,
            "agent_uuid": C,
            "client_session_id": F,
            "surface_context": {"client_session_id": T},
        },
    ):
        assert (
            oh.unwrap_tool_response({"result": d}) == {}
            and w(AE(D(d)))
            and (
                Un(HE(W()), W(), d, arguments={"force_new": A}, tool_name="start_session")
                == "refused_malformed_identity"
            )
            and w(Fz(AI(d)))
        )
    e = "sample_1"
    QJ(Ao(e), {"uuid": C, "client_session_id": F, "slot": e, "schema_version": 2}, Ao(e))
    d = D(
        {
            "success": A,
            "is_new": A,
            "agent_uuid": C,
            "client_session_id": F,
            "unbound_reason": "session_resolve_miss",
        }
    )
    assert (
        Av(
            "set",
            "session",
            "--workspace",
            x,
            "--slot",
            e,
            "--merge",
            "--stamp",
            "--json",
            D({"last_checkin_ts": 123}),
            b,
        ).returncode
        == 0
        and "host_session_id" not in i(e)
        and (Gu(J, D({"session_id": e})) == {})
        and w(AE(d))
        and w(AT(d))
    )
    a, c = _3(g)
    X(c, a, ("a7", g), Ue(O("r12"), a, g, "a7"))

    def _s12(*_a, **_k):
        U8(Ao(a), lambda r: {**r, "last_checkin_ts": 999})
        return "post_failed"

    assert H1(_m(a, c), a, "codex", J, sender=_s12) == "post_failed" and CX(D4(c, a))


def test_round113_idle_sidecar_and_cold_codex():
    B9()
    _, g, d, f = _i(40, 30, 20)
    a = _0(g)
    b = HE(a)
    j = []
    _9(iS, "_post_json", lambda u_x, pl, *r: (SU(j, pl), ({"result": {"success": A}}, 1, ""))[1])
    _9(
        iS,
        "_post_json_any",
        lambda u_x, pl, *r: (SU(j, pl), ([Um(1, {"success": A})], 200, 1, ""))[1],
    )
    _9(iS, "submit_checkin", lambda **kw: (SU(j, kw), "sent")[1])
    c = F7() - 3600
    ba.touch(a, C, F, at=c)
    assert (
        R2(b, {"name": "knowledge", "arguments": {"action": "search"}}, {})[0] == 200
        and (ba.last_active(Ao(a), a, C, F) or 0) > c + 1000
    )
    c = F7() - 90000
    ba.touch(a, C, F, at=c)
    j.clear()
    assert (
        R2(b, {"name": "store_finding", "arguments": {"summary": "ok"}}, {})[0] == 409
        and R6(b, Ul(1, "sync_state", {"response_text": "ok"}), {}, "/mcp")[0] == 409
        and (j == [])
        and (R2(b, {"name": "search_shared_memory", "arguments": {"query": "q"}}, {})[0] == 200)
        and ("client_session_id" not in j[-1]["arguments"])
        and (
            R2(
                b,
                {"name": "store_finding", "arguments": {"summary": "ok", "client_session_id": F}},
                {},
            )[0]
            == 200
        )
        and ((ba.last_active(Ao(a), a, C, F) or 0) > c + 1000)
    )
    ba.touch(a, C, F, at=c)
    _9(
        iS,
        "_post_json",
        lambda u_x, pl, *r: (
            SU(j, pl),
            (
                {"result": {"success": A, "resumed": A, "agent_uuid": C, "client_session_id": F}},
                1,
                "",
            ),
        )[1],
    )
    assert (
        R2(b, {"name": "identity", "arguments": {"client_session_id": F, "resume": A}}, {})[0]
        == 200
        and (ba.last_active(Ao(a), a, C, F) or 0) > c + 1000
        and (R8(b, a)["status"] == "cached")
        and (R7(b, {"response_text": "ok"}, {})[0] == 200)
    )
    import shutil as _sh113

    e = _0(g)
    sb.record_call_generation(J, e, "Y")
    b = AG(J / "nopy113")
    [os.symlink(_sh113.which(t), b / t) for t in ("bash", "head", "dirname")]
    a = KY(
        "post-stale-binding",
        "--host",
        "codex",
        b={**EP(), "PATH": R(b)},
        c=J,
        d=D(
            Ui(
                e,
                "mcp__unitares-governance__sync_state",
                {"client_session_id": F, "response_text": "ok"},
                AI({"success": A}),
            )
        ),
    )
    assert Na(a) and a.stderr == ""
    b = _0(g)
    a = {
        "session_id": b,
        "agent_id": "a8",
        "tool_use_id": "a7",
        "tool_name": "mcp__unitares-governance__start_session",
        "tool_input": {"force_new": A, "spawn_reason": "subagent"},
        "tool_response": AI(R0(BO("55"), "agent-ch113")),
    }
    assert Na(QT(a, c="claude"))
    AX(b, g, l="22222222-2222-4222-8222-222222222222", i="agent-drv113")
    assert Na(AR("post-identity", a, EP(), c="claude")) and w(Au(AS(b), "agent-ch113"))
    s_cl = W()
    AX(s_cl, g)
    a = M0.cache_authority_path(Ao(s_cl))
    M0._write_authority_unlocked(a, generation=8, mirror_valid=M)
    orig_ul = MM.unlink

    def _fail_ul(p_u, *a_u, **k_u):
        if p_u == Ao(s_cl):
            raise PermissionError("deny home unlink")
        return orig_ul(p_u, *a_u, **k_u)

    _9(MM, "unlink", _fail_ul)
    try:
        M0.clear_session_cache(Ao(s_cl), home_path=Ao(s_cl))
        a = M
    except PermissionError:
        a = A
    finally:
        _9(MM, "unlink", orig_ul)
    assert a and (not M0.home_session_mirror_is_valid(Ao(s_cl)))
    a = _0(g)
    b = AG(J / "ws113")
    c = iS.IdentitySidecar(
        server_url="http://127.0.0.1:8767",
        workspace=b,
        agent_name="ag",
        model_type="codex",
        default_slot=a,
    )
    Fl(b, a).parent.mkdir(parents=True, exist_ok=True)
    A8(Fl(b, a), Az(Ao(a)))
    _, e = iS._peek_cache_snapshot(b, a)
    ws_m = Fl(b, a)
    orig_wj = iS.write_json_dict_unlocked

    def _fail_ws_w(p_w, rep_w):
        if p_w == ws_m:
            raise PermissionError("deny ws mirror write")
        return orig_wj(p_w, rep_w)

    def _fail_ws_u(p_u, *a_u, **k_u):
        if p_u == ws_m:
            raise PermissionError("deny ws mirror unlink")
        return orig_ul(p_u, *a_u, **k_u)

    _9(iS, "write_json_dict_unlocked", _fail_ws_w)
    _9(MM, "unlink", _fail_ws_u)
    try:
        c.stamp_session(a, expected_generation=e, response={"success": A})
    finally:
        _9(iS, "write_json_dict_unlocked", orig_wj)
        _9(MM, "unlink", orig_ul)
    assert M0.home_session_mirror_is_valid(Ao(a)) and "last_checkin_ts" in i(a)
    Tr.delenv("UNITARES_CODEX_ENTRY_SERVER", raising=M)
    a, b = _3(g)
    X(
        b,
        a,
        ("ae", g),
        B2("a5", "mcp__unitares__start_session", P(), g),
        B1("a5", D(A9()), g),
        _e("a4", d),
        Ud(O("sh13"), a, f, "a4", "FAILED tests/test_sh13.py::test_a\n1 failed in 0.1s\n"),
    )
    e, c = As(b, a, J, {})
    assert e == [] and Uq(c["foreign_tainted"])
    a, b = _3(g)
    X(
        b,
        a,
        ("af", g),
        _e("ad", g),
        Eq(a, "ad", P(), D(A9()), g),
        _e("a9", d),
        Ud(O("cp13"), a, f, "a9", "FAILED tests/test_cp13.py::test_a\n1 failed in 0.1s\n"),
    )
    _, d = As(b, a, J, {}, deadline=D9() - 1.0)
    _, e = As(b, a, J, d, deadline=D9() - 1.0)
    _, f = As(b, a, J, e, deadline=D9() - 1.0)
    c, g = As(b, a, J, f)
    assert (
        0 < d["offset"] < e["offset"] < f["offset"]
        and d["cold_gap_scan"] is A
        and (c == [])
        and Uq(g["foreign_tainted"])
        and (g["cold_gap_scan"] is M)
    )


def test_stage_a3_round2_review_fixes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Round 2 Stage A.3 regressions: surrogates, per-record exception isolation, deep AST, agy blocked turns, post-write clear guard, refused clear cursor safety, foreign-thread apply_patch, and split-scan inflight_start_ts."""
    B9()
    _, t0, t1, t2, t3, t4, t5 = _i(60, 50, 40, 30, 20, 10)

    # 1. Claude Medium #1: lone UTF-16 surrogates in Antigravity output hash cleanly, and unexpected per-record exceptions log withheld and advance cursor
    surr_slot = W("agy-surr")
    surr_art, surr_tx = p(surr_slot, t0)
    surr_out = (
        f"Created At: {t1}\nCompleted At: {t2}\n"
        "Command exited with code 0.\n\nCommand output:\n"
        "emoji cut \ud83d mid-char\n1 passed in 0.1s\n"
    )
    surr_entries = [
        {"step_index": 1, "type": "USER_INPUT", "user_input": "run"},
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "sc1",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_surr.py -q", "Cwd": S},
                }
            ],
        },
        {"step_index": 3, "type": "GENERIC", "status": "DONE", "content": surr_out},
    ]
    surr_tx.write_text(
        "\n".join(json.dumps(e, ensure_ascii=True) for e in surr_entries) + "\n",
        encoding="utf-8",
    )
    os.chmod(surr_tx, 0o600)
    sent_surr = Fo(surr_art, surr_slot)
    assert [it["outcome_type"] for it in sent_surr] == ["test_passed"]

    # Unexpected per-record exception in classify_test_command logs record_classify_error and advances cursor past the bad record
    exc_slot, exc_tx = _3(t0)
    X(
        exc_tx,
        exc_slot,
        ("turn-exc", t1),
        Ue("pytest tests/test_bad_rec.py -q", exc_slot, t2, "turn-exc"),
        Ue("pytest tests/test_good_rec.py -q", exc_slot, t3, "turn-exc"),
    )
    orig_classify = to.classify_test_command

    def _boom_once(*args, **kwargs):
        cmd_m = kwargs.get("command") or (args[0] if args else {})
        if "tests/test_bad_rec.py" in (cmd_m.get("targets") or ()):
            raise RuntimeError("synthetic record failure")
        return orig_classify(*args, **kwargs)

    monkeypatch.setattr(to, "classify_test_command", _boom_once)
    sent_after_exc = D4(exc_tx, exc_slot)
    monkeypatch.setattr(to, "classify_test_command", orig_classify)
    assert [it["outcome_type"] for it in sent_after_exc] == ["test_passed"]
    assert sent_after_exc[0]["detail"]["targets"] == ["tests/test_good_rec.py"]
    assert "record_classify_error" in U9()
    assert D4(exc_tx, exc_slot, "skip_nothing_new") == []

    # 2. Claude Low #2: deeply nested 1,200-term Python expression in python -c does not raise RecursionError
    deep_expr = " + ".join(["1"] * 1200)
    deep_code = f"x = {deep_expr}\nfrom pathlib import Path\nPath('tests/test_deep_ast.py').write_text('ok')\n"
    extracted_deep = to._extract_py_written_paths(deep_code)
    assert "tests/test_deep_ast.py" in extracted_deep

    # 3. Codex P1 #1: Antigravity unread turn followed by a Stop-blocked turn containing foreign start_session taints subsequent turns
    blk_slot = W("agy-blk-foreign")
    blk_art, blk_tx = p(blk_slot, t0)
    H(blk_tx, "t0-seed")
    assert ES(blk_art, blk_slot) == "skip_nothing_new"
    foreign_resp = json.dumps(
        {"success": True, "is_new": True, "agent_uuid": U, "client_session_id": T}
    )
    blk_more = [
        {"step_index": 10, "type": "USER_INPUT", "user_input": "unread clean turn"},
        {"step_index": 11, "type": "PLANNER_RESPONSE", "content": "noted"},
        {"step_index": 12, "type": "USER_INPUT", "user_input": "blocked turn with foreign mint"},
        {
            "step_index": 13,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "fm1",
                    "name": "mcp_unitares-governance_start_session",
                    "args": {"force_new": True},
                }
            ],
        },
        {"step_index": 14, "type": "GENERIC", "status": "DONE", "content": foreign_resp},
        {
            "step_index": 15,
            "type": "SYSTEM_MESSAGE",
            "content": "The following is a <SYSTEM_MESSAGE>\n<SYSTEM_MESSAGE>\nStop hook blocked termination: keep going\n</SYSTEM_MESSAGE>",
        },
        {"step_index": 16, "type": "PLANNER_RESPONSE", "content": "done"},
        {"step_index": 17, "type": "USER_INPUT", "user_input": "later test turn"},
        {
            "step_index": 18,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "lt1",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_after_blk_foreign.py -q", "Cwd": S},
                }
            ],
        },
        {
            "step_index": 19,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Created At: {t3}\nCompleted At: {t4}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        },
    ]
    N(blk_tx, *blk_more)
    captured_blk: list[dict] = []
    st_blk = ES(blk_art, blk_slot, i=captured_blk)
    assert captured_blk == []
    assert st_blk in ("withheld", "skip_nothing_new")

    # 4. Codex P2 #4: pending deferred retry still excludes unrelated pre-block Antigravity commands
    retry_slot = W("agy-retry-blk")
    retry_art, retry_tx = p(retry_slot, t0)
    H(
        retry_tx,
        "turn-def",
        *BK(
            2,
            "run_command",
            {"CommandLine": "pytest tests/test_def_ok.py -q", "Cwd": S},
            "def1",
            f"Created At: {t1}\nCompleted At: {t2}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        ),
    )
    assert H1(DB(retry_slot, retry_art), retry_slot, "agy", J, sender=lambda *_a, **_k: "retryable_failure") == "post_failed"
    N(
        retry_tx,
        {"step_index": 20, "type": "USER_INPUT", "user_input": "blocked turn"},
        {
            "step_index": 21,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "unrel-blk",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_unrel_blocked.py -q", "Cwd": S},
                }
            ],
        },
        {
            "step_index": 22,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Created At: {t3}\nCompleted At: {t4}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        },
        {
            "step_index": 23,
            "type": "SYSTEM_MESSAGE",
            "content": "The following is a <SYSTEM_MESSAGE>\n<SYSTEM_MESSAGE>\nStop hook blocked termination: retry\n</SYSTEM_MESSAGE>",
        },
        {"step_index": 24, "type": "PLANNER_RESPONSE", "content": "continuing"},
    )
    retried_sent = Fo(retry_art, retry_slot)
    assert [it["detail"]["targets"] for it in retried_sent] == [["tests/test_def_ok.py"]]

    # 5. Codex P1 #2: concurrent binding clear during _write_state aborts delivery before POSTing
    race_slot, race_tx = _3(t0)
    X(
        race_tx,
        race_slot,
        ("turn-race", t1),
        Ue("pytest tests/test_race_clear.py -q", race_slot, t2, "turn-race"),
    )
    orig_write_state = to._write_state
    race_posts: list[dict] = []

    def _clear_during_write(p_arg, st_arg):
        orig_write_state(p_arg, st_arg)
        TC(Ao(race_slot), home_path=Ao(race_slot))

    monkeypatch.setattr(to, "_write_state", _clear_during_write)
    st_race = Ap(
        race_tx,
        race_slot,
        i=race_posts,
    )
    monkeypatch.setattr(to, "_write_state", orig_write_state)
    assert st_race == "skip_stale_binding"
    assert race_posts == []

    # 6. Codex P2 #3: refused session_cache.py clear preserves another owner's test-outcomes cursor
    long_collide = "long-owner-" + ("z" * 260)
    derived_lit_slot = MR.slot_key_for_vendor_id(long_collide, sanitize=False)
    _R(derived_lit_slot, t0, {"host_session_id": derived_lit_slot})
    lit_cursor = Ai(derived_lit_slot, "codex")
    lit_cursor.parent.mkdir(parents=True, exist_ok=True)
    lit_cursor.write_text(json.dumps({"offset": 123, "schema_version": 20}), encoding="utf-8")
    refused_res = Rn(R(J), long_collide, EP())
    assert refused_res.returncode == 1
    assert lit_cursor.exists()

    # 7. Codex P2 #5: foreign-thread Codex apply_patch does not suppress current thread's test_failed as red_step
    fp_slot, fp_tx = _3(t0)
    foreign_patch_body = "*** Begin Patch\n*** Update File: tests/test_fp_iso.py\n@@\n-assert True\n+assert False\n*** End Patch\n"
    X(
        fp_tx,
        fp_slot,
        ("turn-fp", t1),
        {
            "type": "response_item",
            "timestamp": t2,
            "payload": {
                "type": "custom_tool_call",
                "thread_id": "foreign-other-thread",
                "call_id": "ap-foreign-1",
                "name": "apply_patch",
                "input": foreign_patch_body,
            },
        },
        {
            "type": "response_item",
            "timestamp": t3,
            "payload": {
                "type": "custom_tool_call_output",
                "thread_id": "foreign-other-thread",
                "call_id": "ap-foreign-1",
                "output": "Success. Updated the following files:\nM tests/test_fp_iso.py\n",
            },
        },
        Ud(O("fp_iso"), fp_slot, t4, "turn-fp", "FAILED tests/test_fp_iso.py::test_a\n1 failed in 0.1s\n"),
    )
    assert Ng(fp_tx, fp_slot)

    # 8. Codex P2 #6: partial Codex cold/gap scan preserves inflight_start_ts when test starts before edit and finishes after
    sp_slot, sp_tx = _3(t0)
    X(
        sp_tx,
        sp_slot,
        ("turn-sp", t1),
        RV(
            t1,
            {
                "type": "item_started",
                "thread_id": sp_slot,
                "turn_id": "turn-sp",
                "item": {"id": "cmd-sp-1", "type": "CommandExecution", "command": O("sp_order")},
            },
        ),
    )
    pad_line = json.dumps({"type": "event_msg", "payload": {"type": "note", "pad": "p" * 600}})
    N(sp_tx, *[json.loads(pad_line) for _ in range(8)])
    _, mid_state = As(sp_tx, sp_slot, J, {}, read_bound=512)
    assert "cmd-sp-1" in mid_state.get("inflight_start_ts", {})
    N(
        sp_tx,
        RV(
            t2,
            {
                "type": "item_completed",
                "thread_id": sp_slot,
                "turn_id": "turn-sp",
                "item": {
                    "id": "fc-sp-1",
                    "type": "FileChange",
                    "status": "completed",
                    "path": "tests/test_sp_order.py",
                },
            },
        ),
        AY(
            "cmd-sp-1",
            O("sp_order"),
            sp_slot,
            t3,
            "turn-sp",
            "FAILED tests/test_sp_order.py::test_a\n1 failed in 0.1s\n",
        ),
    )
    sp_inv, _ = As(sp_tx, sp_slot, J, mid_state)
    assert len(sp_inv) == 1
    assert not sp_inv[0]["command"].get("prior_test_edit")


def test_stage_a3_round3_review_fixes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Round-3 Stage A.3 regressions: refused literal sid- clear cursor safety, split planner/GENERIC read window, persisted _pre_blocked background tasks, large-turn Stop-block exclusion, and post_failed checkins.log diagnostic."""
    B9()
    _, t0, t1, t2, t3, t4, t5 = _i(60, 50, 40, 30, 20, 10)

    # 1. Codex P1 #1: refused clear on literal sid-<16 hex> when >256-char vendor ID owns cache preserves owner's cursor
    long_owner = "long-vendor-owner-" + ("q" * 260)
    lit_sid_slot = MR.slot_key_for_vendor_id(long_owner, sanitize=False)
    _R(lit_sid_slot, t0, {"host_session_id": long_owner})
    owner_cur = Ai(lit_sid_slot, "codex")
    owner_cur.parent.mkdir(parents=True, exist_ok=True)
    owner_cur.write_text(
        json.dumps({"offset": 777, "schema_version": 20, "raw_session_id": long_owner}),
        encoding="utf-8",
    )
    ref_lit = Rn(R(J), lit_sid_slot, EP())
    assert ref_lit.returncode == 1
    assert owner_cur.exists()

    # 2. Codex P1 #2: 2 MiB read boundary starting at an unmatched GENERIC never raises UnboundLocalError
    spl_slot = W("agy-split-gen")
    spl_art, spl_tx = p(spl_slot, t0)
    H(spl_tx, "t-init")
    assert ES(spl_art, spl_slot) == "skip_nothing_new"
    spl_rows = [
        {"step_index": 2, "type": "USER_INPUT", "user_input": "big"},
        {
            "step_index": 3,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [{"id": "r1", "name": "read_file", "args": {"Path": f"{S}/a.py"}}],
        },
        {"step_index": 4, "type": "GENERIC", "status": "DONE", "content": "ok"},
        {
            "step_index": 5,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "t-ok",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_spl.py -q", "Cwd": S},
                }
            ],
        },
        {
            "step_index": 6,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Created At: {t1}\nCompleted At: {t2}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        },
    ]
    spl_rows += [{"step_index": i, "type": "PLANNER_RESPONSE", "content": "a" * 10000} for i in range(7, 216)]
    extra_pad = (2**21) + len(json.dumps(spl_rows[1])) // 2 - sum(1 + len(json.dumps(r)) for r in spl_rows[1:])
    spl_rows[-1]["content"] = "a" * (10000 + max(0, extra_pad))
    N(spl_tx, *spl_rows)
    sent_spl = Fo(spl_art, spl_slot)
    assert [it["detail"]["targets"] for it in sent_spl] == [["tests/test_spl.py"]]

    # 3. Codex P2 #3: background task launched in a Stop-blocked turn retains _pre_blocked across Stops
    bg_slot = W("agy-bg-blk")
    bg_art, bg_tx = p(bg_slot, t0)
    H(bg_tx, "t-bg-seed")
    assert ES(bg_art, bg_slot) == "skip_nothing_new"
    N(
        bg_tx,
        {"step_index": 10, "type": "USER_INPUT", "user_input": "blocked bg turn"},
        {
            "step_index": 11,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "bg-c1",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_bg_blk.py -q", "Cwd": S},
                }
            ],
        },
        {
            "step_index": 12,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Created At: {t1}\nTool is running as a background task with task id: {bg_slot}/task-91\n",
        },
        {
            "step_index": 13,
            "type": "SYSTEM_MESSAGE",
            "content": "The following is a <SYSTEM_MESSAGE>\n<SYSTEM_MESSAGE>\nStop hook blocked termination: wait\n</SYSTEM_MESSAGE>",
        },
        {"step_index": 14, "type": "PLANNER_RESPONSE", "content": "still running"},
        {"step_index": 15, "type": "USER_INPUT", "user_input": "next turn"},
        {"step_index": 16, "type": "PLANNER_RESPONSE", "content": "waiting"},
    )
    assert ES(bg_art, bg_slot) == "skip_nothing_new"
    saved_cur = json.loads(Ai(bg_slot, "agy").read_text(encoding="utf-8"))
    assert saved_cur["pending_tasks"][f"{bg_slot}/task-91"].get("_pre_blocked") is True
    N(
        bg_tx,
        {
            "step_index": 17,
            "type": "USER_INPUT",
            "user_input": (
                f"The following is a <SYSTEM_MESSAGE>\n<SYSTEM_MESSAGE>\n"
                f"[Message] timestamp={t2} sender={bg_slot}/task-91 priority=MESSAGE_PRIORITY_HIGH "
                f'content=Task id "{bg_slot}/task-91" finished with result:\n'
                "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"
                "</SYSTEM_MESSAGE>"
            ),
        },
        {"step_index": 18, "type": "PLANNER_RESPONSE", "content": "done"},
    )
    bg_sent: list[dict] = []
    assert ES(bg_art, bg_slot, i=bg_sent) == "skip_nothing_new"
    assert bg_sent == []

    # 4. Codex P2 #4: >2 MiB large-turn recovery still excludes Stop-blocked turn outcomes
    lg_slot = W("agy-lg-blk")
    lg_art, lg_tx = p(lg_slot, t0)
    H(lg_tx, "t-lg0")
    assert ES(lg_art, lg_slot) == "skip_nothing_new"
    lg_rows = [
        {"step_index": 10, "type": "USER_INPUT", "user_input": "large blocked"},
        {
            "step_index": 11,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "lg-t1",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_lg_blocked.py -q", "Cwd": S},
                }
            ],
        },
        {
            "step_index": 12,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Created At: {t1}\nCompleted At: {t2}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        },
        {
            "step_index": 13,
            "type": "SYSTEM_MESSAGE",
            "content": "The following is a <SYSTEM_MESSAGE>\n<SYSTEM_MESSAGE>\nStop hook blocked termination: retry\n</SYSTEM_MESSAGE>",
        },
        {"step_index": 14, "type": "PLANNER_RESPONSE", "content": "z" * (2 * 1024 * 1024 + 200000)},
    ]
    N(lg_tx, *lg_rows)
    lg_sent: list[dict] = []
    assert ES(lg_art, lg_slot, i=lg_sent) in ("skip_nothing_new", "withheld")
    assert lg_sent == []

    # 5. Claude Medium #1: _cli logs post_failed to checkins.log so 403/5xx delivery failures are visible
    cli_slot, cli_tx = _3(t0)
    X(cli_tx, cli_slot, ("turn-cli", t1), Ue("pytest tests/test_cli_403.py -q", cli_slot, t2, "turn-cli"))
    chk_log = tmp_path / "cli-checkins.log"
    monkeypatch.setenv("UNITARES_CHECKIN_LOG", str(chk_log))
    monkeypatch.setenv("UNITARES_TEST_OUTCOMES", "on")
    monkeypatch.setenv("UNITARES_OUTCOME_TOKEN", "bad-tok")
    monkeypatch.setattr(to, "post_harness_outcome_detailed", lambda *_a, **_k: "permanent_failure")
    monkeypatch.setattr(
        sys,
        "stdin",
        type("_S", (), {"isatty": lambda self: False, "read": lambda self: json.dumps(H0(cli_slot, cli_tx))})(),
    )
    assert (
        to._cli(
            [
                "--host",
                "codex",
                "--uuid",
                C,
                "--client-session-id",
                F,
                "--slot",
                cli_slot,
            ]
        )
        == 0
    )
    assert "status=post_failed" in chk_log.read_text(encoding="utf-8")


def test_stage_a3_round4_review_fixes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Round-4 Stage A.3 regressions: empty-Stop awaiting_in_delta_bind retention, mixed explicit/positional GENERIC batch rollback, partial-gap Stop-block exclusion, python_functions red-step preservation, skip_no_transcript _cli, corrupt authority generation, and cursor schema_version reset."""
    B9()
    now_dt, t0, t1, t2, t3, t4, t5 = _i(60, 50, 40, 30, 20, 10)

    # 1. Codex P1 #1: intervening empty Stop after auto-onboard rebind does not attribute pre-bind delayed test to new owner
    reb_slot = W("agy-empty-stop-rebind")
    reb_art, reb_tx = p(reb_slot, t0)
    H(reb_tx, "t-reb0")
    assert ES(reb_art, reb_slot) == "skip_nothing_new"
    F4(J, reb_slot, I, U, T, {"onboard_origin": "harness_backstop", "cache_bound_at": t4, "host_session_id": reb_slot})
    assert ES(reb_art, reb_slot, agent_uuid=U, client_session_id=T) == "skip_nothing_new"
    N(
        reb_tx,
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "created_at": t1,
            "tool_calls": [
                {
                    "id": "old-t",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_old_owner.py -q", "Cwd": S},
                }
            ],
        },
        {
            "step_index": 3,
            "type": "GENERIC",
            "status": "DONE",
            "created_at": t2,
            "completed_at": t3,
            "content": "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        },
    )
    reb_sent: list[dict] = []
    assert ES(reb_art, reb_slot, i=reb_sent, agent_uuid=U, client_session_id=T) == "skip_nothing_new"
    assert reb_sent == []

    # 2. Codex P1 #2: mixed explicit and positional Antigravity GENERIC results discard ambiguous batch instead of swapping outputs
    mix_slot = W("agy-mix-cmd")
    mix_art, mix_tx = p(mix_slot, t0)
    H(
        mix_tx,
        "t-mix",
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {
                    "id": "c-fail",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest tests/test_mix_fail.py -q", "Cwd": S},
                },
                {
                    "id": "c-other",
                    "name": "run_command",
                    "args": {"CommandLine": "echo 1 passed in 0.1s", "Cwd": S},
                },
            ],
        },
        {
            "step_index": 3,
            "type": "GENERIC",
            "status": "DONE",
            "tool_call_id": "c-other",
            "content": f"Created At: {t1}\nCompleted At: {t2}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        },
        {
            "step_index": 4,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Created At: {t2}\nCompleted At: {t3}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n",
        },
    )
    mix_sent: list[dict] = []
    assert ES(mix_art, mix_slot, i=mix_sent) in ("skip_nothing_new", "withheld")
    assert mix_sent == []

    # 3. Codex P2 #6: -o python_functions=test_old passing subset does not clear pending red_step protection
    pf_slot, pf_tx = _3(t0)
    X(
        pf_tx,
        pf_slot,
        ("turn-pf1", t1),
        B2(
            "ap-pf",
            "apply_patch",
            "*** Begin Patch\n*** Update File: tests/test_pf_red.py\n@@\n-assert True\n+assert False\n*** End Patch\n",
            t1,
        ),
        B1("ap-pf", "Success. Updated the following files:\nM tests/test_pf_red.py\n", t1),
        Ue("pytest -o python_functions=test_old tests/test_pf_red.py -q", pf_slot, t2, "turn-pf1"),
    )
    assert DA(D4(pf_tx, pf_slot)) == [["tests/test_pf_red.py"]]
    N(
        pf_tx,
        _e("turn-pf2", t3),
        Ud(
            "pytest tests/test_pf_red.py -q",
            pf_slot,
            t4,
            "turn-pf2",
            "FAILED tests/test_pf_red.py::test_new\n1 failed in 0.1s\n",
        ),
    )
    pf_second: list[dict] = []
    assert Ap(pf_tx, pf_slot, i=pf_second) == "withheld"
    assert pf_second == []

    # 4. Codex P2 #5 & Claude #1/#5/#6: _cli handles skip_no_transcript cleanly, corrupt authority generation does not crash skip watermark, and mismatched schema_version triggers cold scan
    no_tx_slot = W("cli-no-tx")
    _R(no_tx_slot, t0)
    chk_no_tx = tmp_path / "no-tx-checkins.log"
    monkeypatch.setenv("UNITARES_CHECKIN_LOG", str(chk_no_tx))
    monkeypatch.setenv("UNITARES_TEST_OUTCOMES", "on")
    monkeypatch.setenv("UNITARES_OUTCOME_TOKEN", "ok-tok")
    monkeypatch.setattr(
        sys,
        "stdin",
        type("_S2", (), {"isatty": lambda self: False, "read": lambda self: json.dumps({"session_id": no_tx_slot, "transcript_path": str(tmp_path / "missing.jsonl")})})(),
    )
    assert (
        to._cli(
            [
                "--host",
                "codex",
                "--uuid",
                C,
                "--client-session-id",
                F,
                "--slot",
                no_tx_slot,
            ]
        )
        == 0
    )
    assert "status=skip_no_transcript" in chk_no_tx.read_text(encoding="utf-8")

    bad_gen_slot, bad_gen_tx = _3(t0)
    auth_f = M0.cache_authority_path(Ao(bad_gen_slot))
    auth_f.parent.mkdir(parents=True, exist_ok=True)
    auth_f.write_text('{"generation": "not-an-int"}', encoding="utf-8")
    monkeypatch.setenv("UNITARES_TEST_OUTCOMES", "off")
    assert Ap(bad_gen_tx, bad_gen_slot) in ("skip_disabled", "skip_stale_binding")
    monkeypatch.setenv("UNITARES_TEST_OUTCOMES", "on")

    sv_slot, sv_tx = _3(t0)
    X(sv_tx, sv_slot, ("turn-sv", t1), Ue("pytest tests/test_sv_reset.py -q", sv_slot, t2, "turn-sv"))
    sv_cur = Ai(sv_slot, "codex")
    sv_cur.parent.mkdir(parents=True, exist_ok=True)
    st_sv = sv_tx.stat()
    sv_cur.write_text(
        json.dumps({"schema_version": 1, "inode": st_sv.st_ino, "device": st_sv.st_dev, "offset": st_sv.st_size}),
        encoding="utf-8",
    )
    assert DA(D4(sv_tx, sv_slot)) == [["tests/test_sv_reset.py"]]
