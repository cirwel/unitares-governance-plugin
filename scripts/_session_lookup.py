"""Slot-aware session-cache lookup for governance plugin hooks.

The plugin writes the session cache to a slotted file so concurrent
Claude Code sessions don't collide on one ``.unitares/session.json``.
Hooks fired from Claude Code receive the slot identifier on stdin
(the ``session_id`` field of the hook payload); this helper mirrors
the slot-hashing logic from ``onboard_helper.py`` so every hook
reads the same file the onboard helper wrote.

Public API:
    resolve_session_file(workspace, slot) -> Path | None
    load_session_for_hook(workspace, stdin_payload) -> dict
    resolve_proof_session_file(slot) -> Path | None
    load_usable_session_for_hook(workspace, stdin_payload) -> dict

``load_session_for_hook`` is the one-liner most hooks want: pass the
current working directory plus whatever came in on stdin, get back
a dict with ``uuid``, ``client_session_id``, ``continuity_token``,
``slot`` (and whatever else the cache wrote). Returns an empty dict
if nothing matches. Claude supplies ``session_id``. Codex may expose only
stable conversation/transcript fields, so those are hashed into a slot key
rather than collapsing onto the retired flat cache.

Governance proof consumers must instead use ``load_usable_session_for_hook``;
the older lookup remains available only for non-authoritative lineage hints.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
import time
from pathlib import Path
from typing import Any, Optional

from _session_cache_io import home_session_mirror_is_valid

CACHE_FILE = "session.json"


def _slot_filename(slot: Optional[str]) -> str:
    """Mirror onboard_helper._slot_filename. Must stay byte-identical.

    Without a slot, returns the legacy shared "session.json". With a slot
    (typically the Claude Code session_id from the hook input JSON), returns
    "session-<safe-slot>.json" using the same safe-char replacement that
    onboard_helper uses — NOT md5. The safe-char rule is: keep alphanumeric,
    hyphen, and underscore; replace everything else with underscore; truncate
    to 64 chars.
    """
    if not slot:
        return CACHE_FILE
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)
    safe = safe[:64]  # keep file names sane
    return f"session-{safe}.json"


def _codex_fallback_slot(data: dict[str, Any]) -> Optional[str]:
    for field in ("thread_id", "conversation_id", "transcript_path"):
        value = data.get(field)
        if isinstance(value, str) and value.strip():
            digest = hashlib.sha256(value.strip().encode("utf-8")).hexdigest()[:16]
            return f"codex-{field}-{digest}"
    return None


def resolve_session_file(workspace: str | Path, slot: Optional[str]) -> Optional[Path]:
    """Return the matching session file path.

    With a slot, the slot-scoped cache is the only eligible target. The
    workspace `.unitares/` directory is checked first; if missing, fall back
    to ``$HOME/.unitares/session-<slot>.json`` (PWD-mismatch fallback, see
    below). Without a slot, returns None — workspace-flat legacy files are
    lineage candidates for ``session_cache.py list``, not hook read targets
    (S20 §3d).
    Returns None if no matching file exists.

    Identity-honesty note (2026-04-18): the prior unslotted
    ``$HOME/.unitares/session.json`` last-resort fallback was removed because
    it was an axiom-violating *shared* cache — any same-UID Claude Code /
    Codex / CLI session whose own slotted or workspace-unslotted cache was
    empty would silently adopt whatever identity the most recent writer left
    there, siphoning one UUID across parallel agents (invariant #3:
    per-instance isolation).

    PWD-mismatch fallback (2026-05-10): a *slotted* HOME read is structurally
    distinct from the deleted unslotted fallback. The slot key is the Claude
    Code ``session_id`` — globally unique per Claude session. Parallel agents
    have different session_ids, so they read different filenames at HOME and
    cannot collapse onto each other's cache. This fallback addresses the
    specific failure mode where ``post-identity`` runs with PWD=X (writing
    ``X/.unitares/session-<slot>.json``) and later ``post-edit`` runs with
    PWD=Y (looking in ``Y/.unitares/...``, miss) — empirically the dominant
    cause of dark sessions per ~/.unitares/hook-skips.log evidence. The HOME
    file becomes findable regardless of PWD because the slot anchors it.

    Callers that previously depended on the *unslotted* HOME fallback still
    must pass ``workspace=Path.home()`` explicitly; silent collapse onto the
    shared ``session.json`` is still impossible.
    """
    if not slot:
        return None
    unitares_dir = Path(workspace) / ".unitares"
    slotted = unitares_dir / _slot_filename(slot)
    home_slotted = Path.home() / ".unitares" / _slot_filename(slot)
    if slotted.exists():
        normalized_slotted = slotted.parent.resolve() / slotted.name
        normalized_home = home_slotted.parent.resolve() / home_slotted.name
        if normalized_slotted == normalized_home and not home_session_mirror_is_valid(
            home_slotted
        ):
            return None
        return slotted
    # Slotted HOME fallback. Only fires when a slot key is present — the
    # slot is per-Claude-session unique, so cross-agent siphoning is
    # structurally precluded (cf. unslotted-HOME removal above).
    if home_slotted.exists() and home_session_mirror_is_valid(home_slotted):
        return home_slotted
    return None


def resolve_proof_session_file(slot: Optional[str]) -> Optional[Path]:
    """Return a protected HOME binding suitable for governance proof use.

    Workspace caches remain useful lineage hints, but they are not an
    authority boundary: another workspace writer may replace them.  Proof
    consumers therefore accept only the slotted HOME primary written by the
    transactional cache helper, with a regular-file/owner/mode check and a
    valid cache-authority record.
    """
    if not slot:
        return None
    path = Path.home() / ".unitares" / _slot_filename(slot)
    if path.is_symlink() or not home_session_mirror_is_valid(path):
        return None
    try:
        # os.lstat is available on the older system Python used by macOS hook
        # subprocesses; pathlib's follow_symlinks parameter is newer.
        info = os.lstat(path)
    except OSError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077:
        return None
    getuid = getattr(os, "getuid", None)
    if callable(getuid) and info.st_uid != getuid():
        return None
    return path


def _extract_slot(stdin_payload: str) -> Optional[str]:
    """Extract the slot identifier from hook stdin JSON.

    Prefer raw ``session_id`` to preserve the existing Claude convention, then
    Antigravity's ``conversationId`` sanitized to a safe slot key. If absent,
    use stable Codex fields hashed into safe slot names.
    """
    if not stdin_payload:
        return None
    try:
        data = json.loads(stdin_payload)
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    sid = data.get("session_id")
    if isinstance(sid, str) and sid.strip():
        return sid
    cid = data.get("conversationId")
    if isinstance(cid, str) and cid.strip():
        safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in cid.strip())
        return safe[:64] or None
    return _codex_fallback_slot(data)


def _raw_vendor_session_id(stdin_payload:str)->str:
    if not stdin_payload:
        return ''
    try:
        data=json.loads(stdin_payload)
    except Exception:
        return ''
    if not isinstance(data,dict):
        return ''
    raw_sid=data.get('session_id')
    raw_cid=data.get('conversationId')
    sid=raw_sid.strip() if isinstance(raw_sid,str) and raw_sid.strip() else ''
    cid=raw_cid.strip() if isinstance(raw_cid,str) and raw_cid.strip() else ''
    if sid and cid and(sid!=cid):
        return ''
    return sid or cid

def _has_conflicting_vendor_session_ids(stdin_payload:str)->bool:
    if not stdin_payload:
        return False
    try:
        data=json.loads(stdin_payload)
    except Exception:
        return False
    if not isinstance(data,dict):
        return False
    raw_sid=data.get("session_id")
    raw_cid=data.get("conversationId")
    sid=raw_sid.strip()if isinstance(raw_sid,str)and raw_sid.strip()else ""
    cid=raw_cid.strip()if isinstance(raw_cid,str)and raw_cid.strip()else ""
    return bool(sid and cid and sid!=cid)

def _has_host_session_id_mismatch(data:dict[str,Any],stdin_payload:str)->bool:
    if _has_conflicting_vendor_session_ids(stdin_payload):
        return True
    cached_hsid=str(data.get("host_session_id")or "").strip()
    if not cached_hsid:
        return False
    raw_in_sid=_raw_vendor_session_id(stdin_payload)
    return bool(raw_in_sid and cached_hsid!=raw_in_sid)

def _has_matching_agy_pending_notice(raw_cid:str,data_slot:str,uuid_str:str)->bool:
    if not raw_cid or not data_slot or(not uuid_str):
        return False
    safe_prefix=''.join((ch if 'a'<=ch<='z' or 'A'<=ch<='Z' or '0'<=ch<='9' or(ch in('-','_')) else '_' for ch in raw_cid))[:48]
    slot_safe_prefix=''.join((ch if 'a'<=ch<='z' or 'A'<=ch<='Z' or '0'<=ch<='9' or(ch in('-','_')) else '_' for ch in data_slot))[:48]
    digest=hashlib.sha256(raw_cid.encode('utf-8')).hexdigest()[:12]
    unitares_dir=Path.home()/'.unitares'
    notice_path=unitares_dir/f'.agy-pending-notice-{safe_prefix}-{digest}.json'
    uid=os.getuid()
    try:
        st=os.lstat(notice_path)
        if not stat.S_ISREG(st.st_mode) or st.st_mode&63 or st.st_uid!=uid:
            return False
        if st.st_size<=0 or st.st_size>16384:
            return False
        rec=json.loads(notice_path.read_text(encoding='utf-8'))
    except Exception:
        return False
    if not isinstance(rec,dict):
        return False
    if not(str(rec.get('conversation_id') or '').strip()==raw_cid and str(rec.get('slot') or '').strip()==data_slot and(str(rec.get('uuid') or '').strip().lower()==uuid_str.strip().lower())):
        return False
    target_slot_file=_slot_filename(data_slot)
    sibling_prefix=f'.agy-pending-notice-{slot_safe_prefix}-'
    raw_dentries=0
    notice_candidates=0
    try:
        with os.scandir(str(unitares_dir)) as it:
            for dent in it:
                raw_dentries+=1
                if raw_dentries>65536:
                    return False
                name=dent.name
                if name==notice_path.name or not name.startswith('.agy-pending-notice-') or(not name.endswith('.json')):
                    continue
                notice_candidates+=1
                if notice_candidates>1024:
                    return False
                same_slot_prefix=name.startswith(sibling_prefix)
                try:
                    ost=os.lstat(dent.path)
                    if not stat.S_ISREG(ost.st_mode) or ost.st_mode&63 or ost.st_uid!=uid or(ost.st_size<=0) or(ost.st_size>16384):
                        if same_slot_prefix:
                            return False
                        continue
                    other=json.loads(Path(dent.path).read_text(encoding='utf-8'))
                except Exception:
                    if same_slot_prefix:
                        return False
                    continue
                if not isinstance(other,dict):
                    if same_slot_prefix:
                        return False
                    continue
                other_slot=str(other.get('slot') or '').strip()
                other_cid=str(other.get('conversation_id') or '').strip()
                if other_slot and(other_slot==data_slot or _slot_filename(other_slot)==target_slot_file) and(other_cid!=raw_cid):
                    return False
    except OSError:
        return False
    return True


_CODEX_HASHED_FALLBACK_SLOT_RE = re.compile(
    r"^codex-(?:thread_id|conversation_id|transcript_path)-[0-9a-f]{16}$"
)


def _legacy_owner_ambiguous(data:dict[str,Any],stdin_payload:str)->bool:
    cached_hsid=str(data.get('host_session_id') or '').strip()
    if cached_hsid:
        return False
    raw_in_sid=_raw_vendor_session_id(stdin_payload)
    data_slot=str(data.get('slot') or '').strip()
    if not raw_in_sid or not data_slot:
        return False
    if raw_in_sid==data_slot and(('_' not in data_slot and len(data_slot)<64) or bool(_CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(data_slot))):
        return False
    uses_agy_cid=False
    try:
        parsed=json.loads(stdin_payload) if stdin_payload else None
        if isinstance(parsed,dict):
            has_cid=isinstance(parsed.get('conversationId'),str) and bool(parsed['conversationId'].strip())
            uses_agy_cid=has_cid
    except Exception:
        uses_agy_cid=False
    if uses_agy_cid:
        uuid_str=str(data.get('uuid') or '').strip()
        if _has_matching_agy_pending_notice(raw_in_sid,data_slot,uuid_str):
            return False
    return True


def colliding_slot_owner_for_hook(stdin_payload:str)->str:
    """Return active colliding ``host_session_id`` owning this sanitized slot, else ``""``."""
    slot=_extract_slot(stdin_payload)
    path=resolve_proof_session_file(slot)
    if path is None or slot is None:
        return ''
    try:
        with path.open('r',encoding='utf-8') as f:
            data=json.load(f)
    except Exception:
        return ''
    data_slot=str(data.get('slot') or '').strip() if isinstance(data,dict) else ''
    if not isinstance(data,dict) or not data_slot or _slot_filename(data_slot)!=_slot_filename(slot) or(data.get('schema_version')!=2) or(data.get('prior_process') is True):
        return ''
    cached_hsid=str(data.get('host_session_id') or '').strip()
    has_mismatch=_has_host_session_id_mismatch(data,stdin_payload) or _legacy_owner_ambiguous(data,stdin_payload)
    if not has_mismatch:
        return ''
    uuid=str(data.get('uuid') or '').strip()
    csid=str(data.get('client_session_id') or '').strip()
    if not uuid or not csid:
        return ''
    try:
        from binding_activity import is_idle
        if is_idle(path,data_slot,uuid,csid):
            return ''
    except Exception:
        pass
    return cached_hsid or data_slot

def load_session_for_hook(workspace: str | Path, stdin_payload: str) -> dict[str, Any]:
    """Read the slot-scoped session file matching this hook invocation.
    Returns {} if no cache file is found or the file isn't JSON."""
    slot = _extract_slot(stdin_payload)
    path = resolve_session_file(workspace, slot)
    if path is None:
        return {}
    try:
        with path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, dict):
            if _has_host_session_id_mismatch(data, stdin_payload) or _legacy_owner_ambiguous(data, stdin_payload):
                return {}
            cached_hsid_w = str(data.get('host_session_id') or '').strip()
            raw_in_w = _raw_vendor_session_id(stdin_payload)
            data_slot_w = str(data.get('slot') or '').strip()
            slot_matches_w = not data_slot_w or data_slot_w == slot or (bool(slot) and _slot_filename(data_slot_w) == _slot_filename(slot) and bool(cached_hsid_w) and (cached_hsid_w == raw_in_w))
            if not slot_matches_w:
                return {}
            return data
        return {}
    except Exception:
        return {}


def load_authoritative_session_for_hook(
    workspace: str | Path,
    stdin_payload: str,
) -> dict[str, Any]:
    """Return the protected binding for this exact slot, including lineage state.

    ``workspace`` is retained in the signature so callers can switch from
    ``load_session_for_hook`` without changing their invocation shape.  It is
    deliberately not used to select proof: only the protected HOME primary is
    authoritative.  Records whose embedded slot does not exactly match the
    hook slot fail closed.
    """
    del workspace
    slot = _extract_slot(stdin_payload)
    path = resolve_proof_session_file(slot)
    if path is None or slot is None:
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}
    if not isinstance(data, dict):
        return {}
    data_slot=str(data.get("slot") or "").strip()
    raw_in_sid=_raw_vendor_session_id(stdin_payload)
    cached_hsid=str(data.get("host_session_id") or "").strip()
    slot_matches = data_slot == slot or (
        bool(data_slot)
        and _slot_filename(data_slot) == _slot_filename(slot)
        and bool(cached_hsid)
        and cached_hsid == raw_in_sid
    )
    if not slot_matches or data.get("schema_version")!=2:
        return {}
    if _has_host_session_id_mismatch(data, stdin_payload) or _legacy_owner_ambiguous(
        data,stdin_payload
    ):
        return {}
    return data


def load_usable_session_for_hook(
    workspace: str | Path,
    stdin_payload: str,
) -> dict[str, Any]:
    """Return a current-process binding safe to attach to governance writes."""
    data = load_authoritative_session_for_hook(workspace, stdin_payload)
    if data.get("prior_process") is True:
        return {}
    uuid = data.get("uuid")
    client_session_id = data.get("client_session_id")
    if not isinstance(uuid, str) or not uuid.strip():
        return {}
    if not isinstance(client_session_id, str) or not client_session_id.strip():
        return {}
    return data


_SUBAGENT_PROOF_TTL_S=86400.0
_SUBAGENT_PROOF_CAP=64

def _subagent_proof_ledger_path(raw_slot:str,*,home:Optional[Path]=None)->Optional[Path]:
    clean=(raw_slot or '').strip()
    if not clean:
        return None
    safe=''.join((c if c.isalnum() or c in('-','_') else '_' for c in clean))[:64]
    digest=hashlib.sha256(clean.encode('utf-8')).hexdigest()[:16]
    return(home or Path.home())/'.unitares'/'subagent-proofs'/f'sub-{safe}-{digest}.json'

def _raw_nonconflicting_hook_slot(stdin_payload:str)->str:
    try:
        parsed=json.loads(stdin_payload or '{}')
    except Exception:
        return ''
    if not isinstance(parsed,dict):
        return ''
    sid=parsed.get('session_id')
    cid=parsed.get('conversationId')
    sid_s=sid.strip() if isinstance(sid,str) else ''
    cid_s=cid.strip() if isinstance(cid,str) else ''
    if sid_s and cid_s and(sid_s!=cid_s):
        return ''
    if sid_s or cid_s:
        return sid_s or cid_s
    return str(_extract_slot(stdin_payload) or '').strip()

def _envelope_dict_failed(d:dict[str,Any])->bool:
    surf=d.get('surface_context') if isinstance(d.get('surface_context'),dict) else {}
    if d.get('isError') is True or d.get('is_error') is True or d.get('success') is False or(d.get('refused') is True) or(d.get('resume_failed') is True) or('Err' in d) or d.get('credentials_withheld') or d.get('archived') or(d.get('bound') is False) or(d.get('rebound') is False) or d.get('rebind_refused') or isinstance(d.get('unbound_reason'),dict) or bool(str(surf.get('resume_rejected_reason') or '').strip()):
        return True
    if str(d.get('identity_status') or '').strip().lower() in('unbound','archived'):
        return True
    if str(d.get('status') or '').strip().lower() in('rebind_refused','duplicate_mint_refused','refused','error'):
        return True
    return bool(str(d.get('error') or d.get('error_code') or d.get('lineage_error') or '').strip())

def extract_subagent_mint_proof(tool_response:Any)->Optional[tuple[str,str]]:
    """Return ``(client_session_id, uuid)`` from a positive subagent mint response."""
    resp=tool_response
    env_uuids:set[str]=set()
    env_csids:set[str]=set()
    def _collect_env_ids(d_env:dict[str,Any])->bool:
        c_env=d_env.get('raw_governance') if isinstance(d_env.get('raw_governance'),dict) else {}
        if _envelope_dict_failed(d_env) or _envelope_dict_failed(c_env):
            return False
        for b_src in(d_env,c_env):
            if 'bound_identity' in b_src and b_src['bound_identity'] is not None and(not isinstance(b_src['bound_identity'],dict)):
                return False
        bi_e=d_env.get('bound_identity') if isinstance(d_env.get('bound_identity'),dict) else {}
        cbi_e=c_env.get('bound_identity') if isinstance(c_env.get('bound_identity'),dict) else {}
        for s_e,k_e in((d_env,'agent_uuid'),(d_env,'uuid'),(c_env,'agent_uuid'),(c_env,'uuid'),(bi_e,'agent_uuid'),(bi_e,'uuid'),(cbi_e,'agent_uuid'),(cbi_e,'uuid'),(d_env,'client_session_id'),(c_env,'client_session_id'),(bi_e,'client_session_id'),(cbi_e,'client_session_id')):
            if k_e in s_e and s_e[k_e] is not None and(not isinstance(s_e[k_e],str)):
                return False
        st_eo=str(d_env.get('identity_status') or '').strip().lower()
        st_ec=str(c_env.get('identity_status') or '').strip().lower()
        if st_eo and st_ec and(st_eo!=st_ec):
            return False
        if d_env.get('is_new') is False or c_env.get('is_new') is False or(d_env.get('resumed') is True) or(c_env.get('resumed') is True) or((st_eo or st_ec)=='resumed'):
            return False
        for u_e in(d_env.get('agent_uuid'),d_env.get('uuid'),c_env.get('agent_uuid'),c_env.get('uuid'),bi_e.get('agent_uuid'),bi_e.get('uuid'),cbi_e.get('agent_uuid'),cbi_e.get('uuid')):
            if isinstance(u_e,str) and u_e.strip():
                env_uuids.add(u_e.strip())
        for cs_e in(d_env.get('client_session_id'),c_env.get('client_session_id'),bi_e.get('client_session_id'),cbi_e.get('client_session_id')):
            if isinstance(cs_e,str) and cs_e.strip():
                env_csids.add(cs_e.strip())
        return True
    for _ in range(3):
        if not isinstance(resp,dict):
            break
        if not _collect_env_ids(resp):
            return None
        if 'result' in resp and 'success' not in resp and isinstance(resp.get('result'),(dict,list)):
            resp=resp['result']
            continue
        if 'Ok' in resp and 'success' not in resp and isinstance(resp.get('Ok'),(dict,list)):
            resp=resp['Ok']
            continue
        break
    if isinstance(resp,dict) and not _collect_env_ids(resp):
        return None
    if isinstance(resp,dict) and 'structuredContent' in resp and resp['structuredContent'] is not None and(not isinstance(resp['structuredContent'],dict)):
        return None
    candidates:list[dict[str,Any]]=[]
    if isinstance(resp,dict) and isinstance(resp.get('structuredContent'),dict):
        candidates.append(resp['structuredContent'])
    parts=resp if isinstance(resp,list) else(resp.get('content') if isinstance(resp,dict) and isinstance(resp.get('content'),list) else None)
    if isinstance(parts,list):
        for part in parts:
            if not isinstance(part,dict):
                continue
            if part.get('isError') is True or part.get('is_error') is True:
                return None
            raw_txt=part.get('text')
            if isinstance(raw_txt,str) and raw_txt.strip():
                txt=raw_txt.strip()
                if not(txt.startswith('{') and txt.endswith('}')):
                    if '{' in txt or not candidates:
                        return None
                    continue
                try:
                    dec=json.loads(txt)
                except Exception:
                    return None
                if not isinstance(dec,dict):
                    return None
                candidates.append(dec)
    if not candidates and isinstance(resp,dict) and(not isinstance(resp.get('structuredContent'),dict)) and(not isinstance(resp.get('content'),list)):
        candidates.append(resp)
    if not candidates:
        return None
    pair:Optional[tuple[str,str]]=None
    for obj in candidates:
        canon=obj.get('raw_governance') if isinstance(obj.get('raw_governance'),dict) else {}
        if _envelope_dict_failed(obj) or _envelope_dict_failed(canon):
            return None
        for b_m in(obj,canon):
            if 'bound_identity' in b_m and b_m['bound_identity'] is not None and(not isinstance(b_m['bound_identity'],dict)):
                return None
        bi_m=obj.get('bound_identity') if isinstance(obj.get('bound_identity'),dict) else {}
        cbi_m=canon.get('bound_identity') if isinstance(canon.get('bound_identity'),dict) else {}
        for src_m,k_m in((obj,'agent_uuid'),(obj,'uuid'),(canon,'agent_uuid'),(canon,'uuid'),(bi_m,'agent_uuid'),(bi_m,'uuid'),(cbi_m,'agent_uuid'),(cbi_m,'uuid'),(obj,'client_session_id'),(canon,'client_session_id'),(bi_m,'client_session_id'),(cbi_m,'client_session_id')):
            if k_m in src_m and src_m[k_m] is not None and(not isinstance(src_m[k_m],str)):
                return None
        ok=obj.get('success')
        if ok is None:
            ok=canon.get('success',True)
        if ok is not True:
            return None
        raw_st_o=str(obj.get('identity_status') or '').strip().lower()
        raw_st_c=str(canon.get('identity_status') or '').strip().lower()
        if raw_st_o and raw_st_c and(raw_st_o!=raw_st_c):
            return None
        id_st=raw_st_o or raw_st_c
        raw_created=bool((obj.get('is_new') is True or canon.get('is_new') is True or id_st=='created') and obj.get('is_new') is not False and(canon.get('is_new') is not False) and(id_st!='resumed'))
        created=bool(raw_created and obj.get('resumed') is not True and(canon.get('resumed') is not True))
        if not created:
            return None
        u_vals={v.strip() for v in(obj.get('agent_uuid'),obj.get('uuid'),canon.get('agent_uuid'),canon.get('uuid'),bi_m.get('agent_uuid'),bi_m.get('uuid'),cbi_m.get('agent_uuid'),cbi_m.get('uuid')) if isinstance(v,str) and v.strip()}
        c_vals={v.strip() for v in(obj.get('client_session_id'),canon.get('client_session_id'),bi_m.get('client_session_id'),cbi_m.get('client_session_id')) if isinstance(v,str) and v.strip()}
        if len(u_vals)!=1 or len(c_vals)!=1:
            return None
        cur_pair=(next(iter(c_vals)),next(iter(u_vals)))
        if pair is not None and cur_pair!=pair:
            return None
        pair=cur_pair
    if pair is None or any(c!=pair[0] for c in env_csids) or any(u!=pair[1] for u in env_uuids):
        return None
    return pair

def _load_subagent_proof_entries(path:Path,now:float)->dict[str,dict[str,Any]]:
    try:
        st=os.lstat(path)
    except OSError:
        return {}
    getuid=getattr(os,'getuid',None)
    if not stat.S_ISREG(st.st_mode) or(callable(getuid) and st.st_uid!=getuid()) or(os.name!='nt' and st.st_mode&0o077!=0):
        return {}
    try:
        loaded=json.loads(path.read_text(encoding='utf-8'))
    except(OSError,ValueError):
        return {}
    raw_ent=loaded.get('entries') if isinstance(loaded,dict) else None
    if not isinstance(raw_ent,dict):
        return {}
    out:dict[str,dict[str,Any]]={}
    for k,rec in raw_ent.items():
        if not isinstance(k,str) or len(k)!=32 or(not isinstance(rec,dict)):
            continue
        ts_v,u_v=(rec.get('ts'),rec.get('uuid'))
        k_v='co_resident' if rec.get('kind')=='co_resident' else 'child'
        if isinstance(ts_v,(int,float)) and(not isinstance(ts_v,bool)) and(-5.0<=now-float(ts_v)<_SUBAGENT_PROOF_TTL_S) and isinstance(u_v,str) and u_v.strip():
            out[k]={'ts':float(ts_v),'uuid':u_v.strip(),'kind':k_v}
    return out

def _subagent_lock_path(path:Path)->Path:
    shard=hashlib.sha256(path.name.encode('utf-8')).hexdigest()[0]
    return path.parent/f'.shard-{shard}.lock'

def _acquire_subagent_lock(lock_path:Path,timeout_s:float=0.5)->Optional[int]:
    if os.name=='nt':
        return -1
    import fcntl
    flags=os.O_CREAT|os.O_RDWR|getattr(os,'O_NOFOLLOW',0)
    end_t=time.monotonic()+max(0.02,timeout_s)
    while True:
        fd=os.open(str(lock_path),flags,0o600)
        try:
            while True:
                try:
                    fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic()>=end_t:
                        os.close(fd)
                        return None
                    time.sleep(0.005)
            try:
                if os.fstat(fd).st_ino==os.lstat(str(lock_path)).st_ino:
                    return fd
            except FileNotFoundError:
                pass
            try:
                fcntl.flock(fd,fcntl.LOCK_UN)
            except OSError:
                pass
            os.close(fd)
            if time.monotonic()>=end_t:
                return None
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise

def _release_subagent_lock(lock_fd:Optional[int])->None:
    if lock_fd is None or lock_fd<0:
        return
    try:
        import fcntl
        fcntl.flock(lock_fd,fcntl.LOCK_UN)
    except Exception:
        pass
    try:
        os.close(lock_fd)
    except OSError:
        pass

def _write_subagent_proof_entries_unlocked(path:Path,entries:dict[str,dict[str,Any]])->bool:
    if len(entries)>_SUBAGENT_PROOF_CAP:
        ordered=sorted(entries.items(),key=lambda kv:float(kv[1]['ts']))
        entries=dict(ordered[-_SUBAGENT_PROOF_CAP:])
    payload_bytes=(json.dumps({'schema_version':1,'entries':entries},separators=(',',':'))+'\n').encode('utf-8')
    fd,tmp=tempfile.mkstemp(dir=str(path.parent),suffix='.tmp')
    try:
        try:
            os.write(fd,payload_bytes)
            if hasattr(os,'fchmod'):
                os.fchmod(fd,0o600)
        finally:
            os.close(fd)
        os.replace(tmp,str(path))
        return True
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        return False

def _prune_stale_subagent_proof_files(parent:Path,now:float)->None:
    if not parent.is_dir() or parent.is_symlink():
        return
    getuid=getattr(os,'getuid',None)
    uid=getuid() if callable(getuid) else None
    seen_n=0
    try:
        with os.scandir(str(parent)) as it:
            for dent in it:
                nm=dent.name
                is_js=nm.startswith('sub-') and nm.endswith('.json') and len(nm)>=26 and all(c in '0123456789abcdef' for c in nm[-21:-5])
                is_tm=nm.endswith('.tmp')
                if not(is_js or is_tm):
                    continue
                seen_n+=1
                if seen_n>256:
                    break
                try:
                    if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
                        continue
                    st=dent.stat(follow_symlinks=False)
                    if uid is not None and st.st_uid!=uid:
                        continue
                    if is_tm:
                        if now-float(st.st_mtime)>=3600.0:
                            os.unlink(dent.path)
                        continue
                    if now-float(st.st_mtime)<_SUBAGENT_PROOF_TTL_S:
                        continue
                    p_js=Path(dent.path)
                    lfd=_acquire_subagent_lock(_subagent_lock_path(p_js),timeout_s=0.02)
                    if lfd is None:
                        continue
                    try:
                        if not _load_subagent_proof_entries(p_js,now):
                            p_js.unlink(missing_ok=True)
                    finally:
                        _release_subagent_lock(lfd)
                except OSError:
                    continue
    except OSError:
        return

def record_subagent_session_proof(raw_slot:str,client_session_id:str,agent_uuid:str,*,kind:str='child')->bool:
    """Record a hashed live-slot child or co-resident mint proof for shared-``session_id`` calls."""
    csid_clean=(client_session_id or '').strip()
    uuid_clean=(agent_uuid or '').strip()
    norm_kind='co_resident' if kind=='co_resident' else 'child'
    path=_subagent_proof_ledger_path(raw_slot)
    if path is None or not csid_clean or(not uuid_clean):
        return False
    csid_sha=hashlib.sha256(csid_clean.encode('utf-8')).hexdigest()[:32]
    now=time.time()
    parent=path.parent
    try:
        parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        if parent.is_symlink():
            return False
        os.chmod(parent,0o700)
    except OSError:
        return False
    lock_fd:Optional[int]=None
    try:
        lock_fd=_acquire_subagent_lock(_subagent_lock_path(path))
        if lock_fd is None:
            return False
        entries=_load_subagent_proof_entries(path,now)
        entries[csid_sha]={'ts':now,'uuid':uuid_clean,'kind':norm_kind}
        ok=_write_subagent_proof_entries_unlocked(path,entries)
    except OSError:
        return False
    finally:
        _release_subagent_lock(lock_fd)
    if ok:
        _prune_stale_subagent_proof_files(parent,now)
    return ok

def check_subagent_session_proof_entry(stdin_payload:str,client_session_id:str='',*,agent_uuid:str='')->tuple[str,Optional[str],str]:
    """Return ``('present', uuid, kind)``, ``('absent', None, '')``, or ``('unavailable', None, '')``."""
    csid_clean=(client_session_id or '').strip()
    uuid_clean=(agent_uuid or '').strip()
    if not csid_clean and not uuid_clean:
        return('absent',None,'')
    path=_subagent_proof_ledger_path(_raw_nonconflicting_hook_slot(stdin_payload))
    if path is None:
        return('absent',None,'')
    parent=path.parent
    try:
        pst=os.lstat(parent)
    except(FileNotFoundError,NotADirectoryError):
        return('absent',None,'')
    except OSError:
        return('unavailable',None,'')
    if stat.S_ISLNK(pst.st_mode) or(not stat.S_ISDIR(pst.st_mode)):
        return('unavailable',None,'')
    digest=hashlib.sha256(csid_clean.encode('utf-8')).hexdigest()[:32] if csid_clean else ''
    lock_fd:Optional[int]=None
    try:
        lock_fd=_acquire_subagent_lock(_subagent_lock_path(path),timeout_s=0.5)
        if lock_fd is None:
            return('unavailable',None,'')
        try:
            fst=os.lstat(path)
        except FileNotFoundError:
            return('absent',None,'')
        except OSError:
            return('unavailable',None,'')
        getuid=getattr(os,'getuid',None)
        if not stat.S_ISREG(fst.st_mode) or(callable(getuid) and fst.st_uid!=getuid()) or(os.name!='nt' and fst.st_mode&0o077!=0):
            return('unavailable',None,'')
        try:
            loaded_chk=json.loads(path.read_text(encoding='utf-8'))
        except(OSError,ValueError):
            return('unavailable',None,'')
        if not isinstance(loaded_chk,dict) or(not isinstance(loaded_chk.get('entries'),dict)):
            return('unavailable',None,'')
        now=time.time()
        cur=_load_subagent_proof_entries(path,now)
        matched_key=digest if(digest and digest in cur) else ''
        if not matched_key and uuid_clean:
            for k_u,rec_u in cur.items():
                if str(rec_u.get('uuid') or '').strip()==uuid_clean:
                    matched_key=k_u
                    break
        rec=cur.get(matched_key) if matched_key else None
        if not rec:
            return('absent',None,'')
        found_uuid=str(rec.get('uuid') or '').strip()
        if not found_uuid:
            return('absent',None,'')
        found_kind='co_resident' if rec.get('kind')=='co_resident' else 'child'
        cur[matched_key]={'ts':now,'uuid':found_uuid,'kind':found_kind}
        _write_subagent_proof_entries_unlocked(path,cur)
        return('present',found_uuid,found_kind)
    except OSError:
        return('unavailable',None,'')
    finally:
        _release_subagent_lock(lock_fd)

def check_subagent_session_proof_status(stdin_payload:str,client_session_id:str='',*,agent_uuid:str='')->tuple[str,Optional[str]]:
    """Return ``('present', uuid)``, ``('absent', None)``, or ``('unavailable', None)``."""
    st_p,u_p,_k_p=check_subagent_session_proof_entry(stdin_payload,client_session_id,agent_uuid=agent_uuid)
    return(st_p,u_p)

def lookup_subagent_session_proof(stdin_payload:str,client_session_id:str)->Optional[str]:
    """Return recorded ``uuid`` if ``client_session_id`` holds an active proof on this exact slot."""
    st_p,found_u=check_subagent_session_proof_status(stdin_payload,client_session_id)
    return found_u if st_p=='present' else None

def load_subagent_proof_csid_map(raw_slot:str,*,home:Optional[Path]=None)->dict[str,str]:
    """Return active ``{csid_sha32: recorded_uuid}`` child proofs minted on ``raw_slot``."""
    path=_subagent_proof_ledger_path(raw_slot,home=home)
    if path is None:
        return {}
    return {k:str(v['uuid']) for(k,v) in _load_subagent_proof_entries(path,time.time()).items() if v.get('kind','child')=='child'}

def load_subagent_proof_csid_shas(raw_slot:str,*,home:Optional[Path]=None)->set[str]:
    """Return active 32-hex ``client_session_id`` digests minted as subagents on ``raw_slot``."""
    return set(load_subagent_proof_csid_map(raw_slot,home=home).keys())

def clear_subagent_session_proofs(raw_slot:str,*,home:Optional[Path]=None)->bool:
    """Remove ``raw_slot`` subagent proofs while holding the persistent ``.lock`` sidecar."""
    path=_subagent_proof_ledger_path(raw_slot,home=home)
    if path is None:
        return True
    parent=path.parent
    try:
        pst=os.lstat(parent)
    except(FileNotFoundError,NotADirectoryError):
        return True
    except OSError:
        return False
    if stat.S_ISLNK(pst.st_mode) or(not stat.S_ISDIR(pst.st_mode)):
        return False
    lock_fd:Optional[int]=None
    try:
        lock_fd=_acquire_subagent_lock(_subagent_lock_path(path),timeout_s=2.0)
        if lock_fd is None:
            return False
        path.unlink(missing_ok=True)
        if os.path.lexists(path):
            return False
    except OSError:
        return False
    finally:
        _release_subagent_lock(lock_fd)
    _prune_stale_subagent_proof_files(parent,time.time())
    return True


def _cli() -> int:
    """Emit resolved session fields as shell-sourceable vars on stdout.

    Usage: `eval "$(python3 _session_lookup.py --workspace "$PWD" <<<"$stdin")"`

    Prints lines like:
        UUID="86ae619f-87e0-4040-8f29-eacece0c7904"
        CSID="agent-test1234"
        TOK="v1.faketoken"
        SLOT="test-slot"
    """
    import argparse
    import sys as _sys

    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    args = ap.parse_args()

    payload = _sys.stdin.read()
    data = load_usable_session_for_hook(args.workspace, payload)

    def _esc(value: str) -> str:
        # Escape for double-quoted bash string: backslash, double-quote, dollar, backtick
        return (
            str(value)
            .replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("$", "\\$")
            .replace("`", "\\`")
        )

    print(f'UUID="{_esc(data.get("uuid", ""))}"')
    print(f'CSID="{_esc(data.get("client_session_id", ""))}"')
    print(f'TOK="{_esc(data.get("continuity_token", ""))}"')
    # Empty fallback (S20.1a): the previous `"default"` literal collapsed
    # every slotless cache onto a shared `session-default.json` target when
    # the SLOT was used as a `--slot` arg downstream. Callers that need a
    # non-empty SLOT (e.g. for diagnostic logging in checkin.py) handle the
    # empty case explicitly; callers using SLOT to scope cache writes must
    # skip the write when SLOT is empty — see hooks/post-edit S20.1a notes.
    print(f'SLOT="{_esc(data.get("slot") or "")}"')
    # RAW_SLOT is the raw Claude session_id from the hook stdin — present even
    # when no onboard cache exists. The substrate FLOOR (post-stop, un-onboarded
    # case) keys on this so a session that never onboarded is still measurable.
    print(f'RAW_SLOT="{_esc(_extract_slot(payload) or "")}"')
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
