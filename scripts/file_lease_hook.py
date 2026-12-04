#!/usr/bin/env python3
"""Host-neutral edit-hook helper for BEAM file leases.

This script is intentionally stdlib-only so the installed plugin can run in
any workspace without importing the UNITARES server repo. It talks to the
lease-plane HTTP API, acquires `file://` leases before a host edit, releases
the edited files after PostToolUse, and keeps session-end release as a
best-effort cleanup path.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import http.client
import json
import os
import socket
import stat
import struct
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

try:
    from .edit_hook_event import (
        EditHookEvent,
        EditHookPayloadError,
        SUPPORTED_HOSTS,
        _unwrap_agy_scalar,
        normalize_edit_hook,
        valid_agy_workspace_dirs,
    )
except ImportError:  # Executed directly from an installed plugin.
    from edit_hook_event import (
        EditHookEvent,
        EditHookPayloadError,
        SUPPORTED_HOSTS,
        _unwrap_agy_scalar,
        normalize_edit_hook,
        valid_agy_workspace_dirs,
    )

try:
    from ._http_auth import (
        ResponseTooLargeError,
        authorization_safe_urlopen,
        read_limited_response,
    )
except ImportError:  # Executed directly from an installed plugin.
    from _http_auth import (
        ResponseTooLargeError,
        authorization_safe_urlopen,
        read_limited_response,
    )

try:
    from ._session_cache_io import session_cache_lock
except ImportError:  # Executed directly from an installed plugin.
    from _session_cache_io import session_cache_lock

DEFAULT_BASE_URL = "http://127.0.0.1:8788"
# The bearer the UNITARES Docker Compose stack gives its lease plane when .env
# sets none (docker-compose `LEASE_PLANE_BEARER_TOKEN` default). It is a
# published constant, not a secret: the Compose lease plane publishes on
# loopback only. It is tried only for a loopback lease plane when no bearer is
# configured, so a default Compose install gets file leases with no setup; a
# lease plane with its own bearer rejects it and the hook fails open. Configured
# explicitly, it is sent to a loopback lease plane the same way. Required mode
# (UNITARES_FILE_LEASES_REQUIRED) never uses it without the transport opt-in.
COMPOSE_DEFAULT_BEARER = "unitares-local-lease-plane"
_LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
# Leases are released in PostToolUse right after each edit, so this TTL is now
# only a backstop for the crash-mid-edit window (acquire fired, the session
# died before release-edit ran). A short TTL means even that orphan self-heals
# fast via the reaper. Overridable via UNITARES_FILE_LEASE_TTL_S.
DEFAULT_TTL_S = 30
STATE_VERSION = 2
DEFAULT_BATCH_TIMEOUT_S = 3.5


class UnsupportedLeaseStateError(RuntimeError):
    """Existing local lease state cannot be mutated by this plugin version."""


class UnixSocketValidationError(OSError):
    """Configured lease-plane Unix domain socket failed fail-closed validation."""

    def __init__(self, reason: str, message: str) -> None:
        super().__init__(message)
        self.reason = reason


def _safe_slot(slot: str) -> str:
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)
    return safe[:64]


def _slot_key(slot: str) -> str:
    """Readable, collision-resistant filename component for a raw host slot."""
    prefix = _safe_slot(slot)[:40] or "session"
    digest = hashlib.sha256(slot.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}-{digest}"


def _session_id(stdin_text: str) -> str:
    try:
        payload = json.loads(stdin_text) if stdin_text.strip() else {}
    except json.JSONDecodeError:
        return ""
    if not isinstance(payload, dict):
        return ""
    return str(
        payload.get("session_id")
        or payload.get("conversationId")
        or payload.get("conversation_id")
        or ""
    ).strip()


def _resolve_workspace(default_workspace: str, host: str, stdin_text: str) -> Path:
    if host == "agy" and stdin_text.strip():
        try:
            payload = json.loads(stdin_text)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict):
            valid_dirs = valid_agy_workspace_dirs(payload.get("workspacePaths"))
            if valid_dirs:
                tool_call = payload.get("toolCall")
                raw_args = tool_call.get("args") if isinstance(tool_call, dict) else None
                raw_target = (
                    _unwrap_agy_scalar(raw_args.get("Path"))
                    or _unwrap_agy_scalar(raw_args.get("TargetFile"))
                    if isinstance(raw_args, dict)
                    else ""
                )
                if raw_target:
                    expanded_target = os.path.expanduser(raw_target)
                    if os.path.isabs(expanded_target):
                        lexical_target = Path(os.path.abspath(expanded_target))
                        matches = []
                        for ws_dir in valid_dirs:
                            lexical_ws = Path(os.path.abspath(ws_dir))
                            if lexical_target.is_relative_to(lexical_ws):
                                matches.append(lexical_ws)
                        if matches:
                            best = max(matches, key=lambda p: len(p.parts))
                            return best.resolve()
                return Path(valid_dirs[0]).resolve()
    return Path(default_workspace).resolve()


def _edit_key(tool_use_id: str) -> str:
    if not tool_use_id:
        return ""
    return hashlib.sha256(tool_use_id.encode("utf-8")).hexdigest()[:16]


def _legacy_state_path(workspace: Path, slot: str, tool_use_id: str = "") -> Path:
    edit_suffix = f"-edit-{_edit_key(tool_use_id)}" if tool_use_id else ""
    return workspace / ".unitares" / f"file-leases-{_safe_slot(slot)}{edit_suffix}.json"


def _state_path(
    workspace: Path,
    slot: str,
    tool_use_id: str = "",
    *,
    host: str = "",
) -> Path:
    """Return the owner-private authority path; workspace JSON is never proof."""
    workspace_key = hashlib.sha256(
        str(workspace.resolve()).encode("utf-8")
    ).hexdigest()[:20]
    host_prefix = "agy-" if host == "agy" else ""
    edit_suffix = f"-edit-{_edit_key(tool_use_id)}" if tool_use_id else ""
    return (
        Path.home().resolve()
        / ".unitares"
        / "file-lease-state"
        / workspace_key
        / f"file-leases-{host_prefix}{_slot_key(slot)}{edit_suffix}.json"
    )


_MAX_DIAGNOSTIC_STATE_BYTES = 262_144


def _read_bounded_regular_json(
    path: Path, *, max_bytes: int, require_private_owner: bool = False
) -> dict[str, Any]:
    """Open ``path`` once with O_NOFOLLOW, verify fstat/size, and parse JSON."""
    flags = (
        os.O_RDONLY
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    try:
        fd = os.open(str(path), flags)
    except OSError:
        return {}
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > max_bytes:
            return {}
        if require_private_owner and os.name != "nt":
            getuid = getattr(os, "getuid", None)
            if info.st_mode & 0o077 or (callable(getuid) and info.st_uid != getuid()):
                return {}
        raw = os.read(fd, max_bytes + 1)
        if len(raw) > max_bytes:
            return {}
        data = json.loads(raw.decode("utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


def _state_paths(
    workspace: Path,
    slot: str,
    *,
    deadline: float | None = None,
    max_bytes: int | None = None,
    host: str = "",
) -> list[Path]:
    directory = _state_path(workspace, slot, host=host).parent
    if not directory.is_dir():
        return []
    paths: list[Path] = []
    seen: set[Path] = set()

    def add_if_owned(path: Path) -> bool:
        if deadline is not None and time.monotonic() >= deadline:
            return False
        if path in paths:
            return True
        if max_bytes is not None:
            parsed = _read_bounded_regular_json(path, max_bytes=max_bytes)
        else:
            if not path.is_file():
                return True
            parsed = _read_json(path)
        # Legacy sanitized names can collide. Trust only the exact raw slot
        # persisted inside the state, never the filename prefix alone.
        if parsed.get("slot") == slot:
            paths.append(path)
            seen.add(path)
        return True

    for path in (_state_path(workspace, slot, host=host),):
        if not add_if_owned(path):
            _debug("state discovery deadline reached; TTL cleanup remains")
            return paths

    host_prefix = "agy-" if host == "agy" else ""
    edit_prefixes = (
        f"file-leases-{host_prefix}{_slot_key(slot)}-edit-",
    )
    try:
        entries = os.scandir(directory)
    except OSError:
        return paths
    with entries:
        for entry in entries:
            if deadline is not None and time.monotonic() >= deadline:
                _debug("state discovery deadline reached; TTL cleanup remains")
                break
            name = entry.name
            if not name.endswith(".json") or not name.startswith(edit_prefixes):
                continue
            path = Path(entry.path)
            if path in seen or not add_if_owned(path):
                continue
    return paths


def _session_cache_path(workspace: Path, slot: str) -> Path:
    return workspace / ".unitares" / f"session-{_safe_slot(slot)}.json"


def _read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _read_protected_state(path: Path) -> dict[str, Any]:
    """Read authority-bearing state only from an owner-private regular file."""
    try:
        info = os.lstat(path)
    except OSError:
        return {}
    getuid = getattr(os, "getuid", None)
    if not stat.S_ISREG(info.st_mode):
        return {}
    if os.name != "nt" and (
        info.st_mode & 0o077 or (callable(getuid) and info.st_uid != getuid())
    ):
        return {}
    return _read_json(path)


def _state_mac(state: dict[str, Any], token: str) -> str:
    authenticated = {key: value for key, value in state.items() if key != "integrity"}
    canonical = json.dumps(
        authenticated,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    key = hashlib.sha256(
        b"unitares:file-lease-state:v2\0" + token.encode("utf-8")
    ).digest()
    return hmac.new(key, canonical, hashlib.sha256).hexdigest()


def _state_has_valid_mac(state: dict[str, Any], token: str) -> bool:
    supplied = state.get("integrity")
    return (
        isinstance(supplied, str)
        and len(supplied) == 64
        and supplied.isascii()
        and bool(token)
        and hmac.compare_digest(supplied, _state_mac(state, token))
    )


def _expected_holder_uuid(host: str, session_id: str, tool_use_id: str) -> str:
    return str(
        uuid.uuid5(
            uuid.NAMESPACE_URL,
            f"unitares:file-lease:{host}:{session_id}:{tool_use_id}",
        )
    )


def _state_is_bound(
    state: dict[str, Any],
    *,
    workspace: Path,
    slot: str,
    tool_use_id: str | None = None,
    host: str | None = None,
) -> bool:
    """Validate the release authority's complete holder/event binding."""
    if (
        state.get("version") != STATE_VERSION
        or state.get("slot") != slot
        or state.get("workspace") != str(workspace.resolve())
    ):
        return False
    state_tool_use_id = state.get("tool_use_id")
    if not isinstance(state_tool_use_id, str):
        return False
    if tool_use_id is not None and state_tool_use_id != tool_use_id:
        return False
    holder_uuid = state.get("holder_uuid")
    if not isinstance(holder_uuid, str) or not holder_uuid.strip():
        return False
    if host is not None:
        state_host = state.get("host")
        if isinstance(state_host, str) and state_host.strip() and state_host != host:
            return False
        if state_tool_use_id:
            for other_host in SUPPORTED_HOSTS:
                if other_host != host and holder_uuid == _expected_holder_uuid(
                    other_host, slot, state_tool_use_id
                ):
                    return False
    leases = state.get("leases")
    if not isinstance(leases, dict):
        return False
    for surface, row in leases.items():
        if (
            not isinstance(surface, str)
            or not surface.startswith("file://")
            or not isinstance(row, dict)
            or row.get("surface_id") != surface
            or row.get("holder_uuid") != holder_uuid
            or row.get("tool_use_id") != state_tool_use_id
            or (
                host is not None
                and isinstance(row.get("host"), str)
                and bool(row["host"].strip())
                and row["host"] != host
            )
            or not isinstance(row.get("path"), str)
            or not row.get("path")
            or not isinstance(row.get("lease_id"), str)
            or not row.get("lease_id")
        ):
            return False
    pending = state.get("pending_acquires", {})
    if not isinstance(pending, dict):
        return False
    for surface, row in pending.items():
        # A pending acquire has no lease_id by definition; everything else must
        # bind it to this exact holder and edit event, like a held lease.
        if (
            not isinstance(surface, str)
            or not surface.startswith("file://")
            or not isinstance(row, dict)
            or row.get("surface_id") != surface
            or row.get("holder_uuid") != holder_uuid
            or row.get("tool_use_id") != state_tool_use_id
            or (
                host is not None
                and isinstance(row.get("host"), str)
                and bool(row["host"].strip())
                and row["host"] != host
            )
            or not isinstance(row.get("path"), str)
            or not row.get("path")
        ):
            return False
    return True


def _has_tracked_rows(state: dict[str, Any]) -> bool:
    """Whether the state still owns a held lease or an unresolved acquire."""
    leases = state.get("leases")
    pending = state.get("pending_acquires")
    return bool(isinstance(leases, dict) and leases) or bool(
        isinstance(pending, dict) and pending
    )


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.parent.chmod(0o700)
    except OSError:
        pass
    data = json.dumps(payload, sort_keys=True).encode("utf-8")
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        try:
            os.write(fd, data)
            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _debug(message: str) -> None:
    if os.environ.get("UNITARES_HOOK_DEBUG") != "1":
        return
    log_path = os.path.expanduser(os.environ.get("UNITARES_HOOK_DEBUG_LOG", "~/.unitares/hook-skips.log"))
    try:
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} | hook=file-lease | {message}\n")
    except OSError:
        pass


def _secrets_env_path() -> Path:
    """The secrets file the server's tooling also reads, in the same order:
    UNITARES_SECRETS_ENV, then ~/.config/unitares/secrets.env, then the older
    ~/.config/cirwel/secrets.env when only that one exists."""
    override = os.environ.get("UNITARES_SECRETS_ENV")
    if override:
        return Path(os.path.expanduser(override))
    neutral = Path(os.path.expanduser("~/.config/unitares/secrets.env"))
    legacy = Path(os.path.expanduser("~/.config/cirwel/secrets.env"))
    if not neutral.exists() and legacy.exists():
        return legacy
    return neutral


def _load_env_file() -> None:
    """Load a simple KEY=VALUE env file without overriding existing env.

    Lines may carry a shell `export ` prefix: the same file is sourced by
    shells, and a hook started without that shell's environment has only this
    loader to find the bearer with."""
    path = _secrets_env_path()
    if not path.exists():
        return
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        if key[:6] == "export" and key[6:7].isspace():
            key = key[6:].strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _required() -> bool:
    return os.environ.get("UNITARES_FILE_LEASES_REQUIRED", "0").strip().lower() in {
        "1",
        "true",
        "on",
        "yes",
    }


def _enabled() -> bool:
    # Required mode is a fail-closed policy, so it must win over an inherited
    # or stale opt-out. This also keeps acquire and cleanup commands aligned.
    return _required() or os.environ.get(
        "UNITARES_FILE_LEASES_ENABLED", "1"
    ).strip().lower() not in {
        "0",
        "false",
        "off",
    }


_BEARER_ENV_NAMES = (
    "LEASE_PLANE_BEARER_TOKEN",
    "UNITARES_LEASE_PLANE_BEARER_TOKEN",
    "GOVERNANCE_TOKEN",
)


def _bearer_from_env() -> str:
    for name in _BEARER_ENV_NAMES:
        value = (os.environ.get(name) or "").strip()
        if value:
            return value
    return ""


def _configured_bearer_token() -> str:
    # Any bearer the process environment already names wins, under whichever
    # alias; the secrets file only fills in when the environment has none, so
    # its primary key cannot shadow an alias the operator set explicitly.
    token = _bearer_from_env()
    if token:
        return token
    _load_env_file()
    return _bearer_from_env()


def _unix_socket_config() -> tuple[bool, str | None, str | None]:
    """Return ``(is_unix, socket_path, error_reason)`` for UDS lease transport.

    ``UNITARES_LEASE_PLANE_UNIX_SOCKET`` takes precedence over HTTP base URLs.
    Alternatively, ``LEASE_PLANE_BASE_URL`` or ``UNITARES_LEASE_PLANE_URL`` may
    specify a ``unix:///absolute/path`` URL. Relative socket paths are refused
    fail-closed so hook CWD changes cannot redirect transport.
    """
    raw_socket = (os.environ.get("UNITARES_LEASE_PLANE_UNIX_SOCKET") or "").strip()
    if raw_socket:
        try:
            expanded = os.path.expanduser(raw_socket)
        except Exception:
            return True, None, "invalid_unix_socket"
        if (
            not expanded
            or "\x00" in expanded
            or not os.path.isabs(expanded)
            or ".." in Path(expanded).parts
        ):
            return True, None, "invalid_unix_socket"
        return True, expanded, None

    raw_url = (
        os.environ.get("LEASE_PLANE_BASE_URL")
        or os.environ.get("UNITARES_LEASE_PLANE_URL")
        or ""
    ).strip()
    if raw_url.lower().startswith("unix:"):
        try:
            parsed = urllib.parse.urlsplit(raw_url)
        except ValueError:
            return True, None, "invalid_unix_socket"
        if (
            parsed.scheme.lower() != "unix"
            or parsed.netloc
            or parsed.query
            or parsed.fragment
            or not parsed.path.startswith("/")
            or len(parsed.path) <= 1
            or "\x00" in parsed.path
            or ".." in Path(parsed.path).parts
        ):
            return True, None, "invalid_unix_socket"
        return True, parsed.path, None

    return False, None, None


def _current_effective_uid() -> int | None:
    geteuid = getattr(os, "geteuid", getattr(os, "getuid", None))
    return geteuid() if callable(geteuid) else None


def _verify_unix_peer_uid(sock: socket.socket) -> None:
    """Verify the connected AF_UNIX peer's effective UID before sending secrets."""
    expected_uid = _current_effective_uid()
    if expected_uid is None:
        raise UnixSocketValidationError(
            "unix_socket_unsupported",
            "cannot determine current UID for Unix socket peer verification",
        )
    if sys.platform == "darwin":
        sol_local = getattr(socket, "SOL_LOCAL", 0)
        local_peercred = getattr(socket, "LOCAL_PEERCRED", 0x001)
        try:
            raw = sock.getsockopt(sol_local, local_peercred, struct.calcsize("=IIh2x16I"))
        except OSError as exc:
            raise UnixSocketValidationError(
                "insecure_unix_socket",
                f"could not read Unix socket peer credentials: {exc}",
            ) from exc
        cr_version, peer_uid = struct.unpack_from("=II", raw, 0)
        if cr_version != 0 or peer_uid != expected_uid:
            raise UnixSocketValidationError(
                "insecure_unix_socket",
                "Unix socket peer UID does not match the current user",
            )
        return
    so_peercred = getattr(
        socket, "SO_PEERCRED", 17 if sys.platform.startswith("linux") else None
    )
    if so_peercred is not None:
        try:
            raw = sock.getsockopt(socket.SOL_SOCKET, so_peercred, struct.calcsize("=iII"))
        except OSError as exc:
            raise UnixSocketValidationError(
                "insecure_unix_socket",
                f"could not read Unix socket peer credentials: {exc}",
            ) from exc
        _pid, peer_uid, _gid = struct.unpack("=iII", raw)
        if peer_uid != expected_uid:
            raise UnixSocketValidationError(
                "insecure_unix_socket",
                "Unix socket peer UID does not match the current user",
            )
        return
    raise UnixSocketValidationError(
        "unix_socket_unsupported",
        "Unix socket peer credential verification is unavailable on this platform",
    )


def _validate_unix_socket(socket_path: str) -> str:
    """Validate a lease-plane Unix domain socket fail-closed before connecting.

    Requires an absolute, existing, non-symlink AF_UNIX socket owned by the
    current effective UID with no group or world permission bits
    (``st_mode & 0o077 == 0``), inside a non-symlink parent directory that is
    not group- or world-writable without the sticky bit.
    """
    if not hasattr(socket, "AF_UNIX"):
        raise UnixSocketValidationError(
            "unix_socket_unsupported",
            "Unix domain sockets are not supported on this platform",
        )
    if (
        not socket_path
        or "\x00" in socket_path
        or not os.path.isabs(socket_path)
        or ".." in Path(socket_path).parts
    ):
        raise UnixSocketValidationError(
            "invalid_unix_socket",
            "Unix socket path must be an absolute path without '..' segments",
        )
    parent = os.path.dirname(socket_path)
    try:
        parent_info = os.lstat(parent)
    except FileNotFoundError as exc:
        raise UnixSocketValidationError(
            "unreachable",
            f"Unix socket parent directory not found: {parent}",
        ) from exc
    except OSError as exc:
        raise UnixSocketValidationError(
            "invalid_unix_socket",
            f"cannot stat Unix socket parent directory {parent}: {exc}",
        ) from exc
    if stat.S_ISLNK(parent_info.st_mode) or not stat.S_ISDIR(parent_info.st_mode):
        raise UnixSocketValidationError(
            "insecure_unix_socket",
            f"Unix socket parent must be a real directory: {parent}",
        )
    if (parent_info.st_mode & 0o022) and not (parent_info.st_mode & stat.S_ISVTX):
        raise UnixSocketValidationError(
            "insecure_unix_socket",
            f"Unix socket parent directory is group- or world-writable without sticky bit: {parent}",
        )
    try:
        info = os.lstat(socket_path)
    except FileNotFoundError as exc:
        raise UnixSocketValidationError(
            "unreachable",
            f"Unix socket not found: {socket_path}",
        ) from exc
    except OSError as exc:
        raise UnixSocketValidationError(
            "invalid_unix_socket",
            f"cannot stat Unix socket {socket_path}: {exc}",
        ) from exc
    if stat.S_ISLNK(info.st_mode):
        raise UnixSocketValidationError(
            "insecure_unix_socket",
            f"Unix socket path must not be a symlink: {socket_path}",
        )
    if not stat.S_ISSOCK(info.st_mode):
        raise UnixSocketValidationError(
            "insecure_unix_socket",
            f"Unix socket path is not a socket: {socket_path}",
        )
    expected_uid = _current_effective_uid()
    if expected_uid is None or info.st_uid != expected_uid:
        raise UnixSocketValidationError(
            "insecure_unix_socket",
            f"Unix socket is not owned by the current user: {socket_path}",
        )
    if info.st_mode & 0o077:
        raise UnixSocketValidationError(
            "insecure_unix_socket",
            f"Unix socket must not have group or world permissions: {socket_path}",
        )
    return socket_path


class _UnixHTTPConnection(http.client.HTTPConnection):
    """Stdlib HTTPConnection over a validated AF_UNIX stream socket."""

    def __init__(self, socket_path: str, *, timeout: float | None = None) -> None:
        super().__init__("localhost", timeout=timeout)
        self._socket_path = socket_path

    def connect(self) -> None:
        validated = _validate_unix_socket(self._socket_path)
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            if self.timeout is not None:
                sock.settimeout(self.timeout)
            sock.connect(validated)
            _verify_unix_peer_uid(sock)
        except BaseException:
            sock.close()
            raise
        self.sock = sock


def _unix_http_request(
    socket_path: str,
    method: str,
    path: str,
    *,
    headers: dict[str, str],
    body: bytes | None = None,
    timeout_s: float,
) -> tuple[int, bytes]:
    conn = _UnixHTTPConnection(socket_path, timeout=max(0.05, timeout_s))
    try:
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        status = int(response.status)
        raw = read_limited_response(response)
        return status, raw
    finally:
        conn.close()


def _is_loopback_url(url: str) -> bool:
    try:
        host = urllib.parse.urlsplit(url).hostname or ""
    except ValueError:
        return False
    return host.lower() in _LOOPBACK_HOSTS


def _bearer_token_with_source() -> tuple[str, str]:
    """The bearer to present, and where it came from: "configured",
    "compose_default" (loopback lease plane, nothing configured) or "none"."""
    token = _configured_bearer_token()
    is_unix, sock_path, unix_error = _unix_socket_config()
    if token:
        if is_unix:
            if unix_error or not sock_path:
                return "", "insecure_transport"
            try:
                _validate_unix_socket(sock_path)
            except UnixSocketValidationError:
                return "", "insecure_transport"
            return token, "configured"
        url = _base_url()
        try:
            scheme = urllib.parse.urlsplit(url).scheme.lower()
        except ValueError:
            scheme = ""
        insecure_loopback_opt_in = os.environ.get(
            "UNITARES_ALLOW_INSECURE_LOOPBACK_LEASE_HTTP",
            "0",
        ).strip().lower() in {"1", "true", "on", "yes"}
        if scheme == "https" or (
            scheme == "http"
            and _is_loopback_url(url)
            and insecure_loopback_opt_in
        ):
            return token, "configured"
        # The published Compose bearer is no secret, so writing it down
        # explicitly must not change what the unset fallback below already
        # sends over loopback HTTP. Refusing it here turned leases off for an
        # operator who copied the Compose default into their environment
        # (#453). Required mode keeps refusing it without the opt-in.
        if (
            token == COMPOSE_DEFAULT_BEARER
            and scheme == "http"
            and _is_loopback_url(url)
            and not _required()
        ):
            return token, "compose_default"
        return "", "insecure_transport"
    # Required mode is an explicit fail-closed policy; it names its bearer
    # rather than inheriting a development default.
    if not is_unix and _is_loopback_url(_base_url()) and not _required():
        return COMPOSE_DEFAULT_BEARER, "compose_default"
    return "", "none"


def _bearer_token() -> str:
    return _bearer_token_with_source()[0]


def _base_url() -> str:
    is_unix, sock_path, _unix_error = _unix_socket_config()
    if is_unix:
        if sock_path:
            return f"unix://{sock_path}"
        raw_socket = (os.environ.get("UNITARES_LEASE_PLANE_UNIX_SOCKET") or "").strip()
        if raw_socket:
            return f"unix://{raw_socket}"
        return (
            os.environ.get("LEASE_PLANE_BASE_URL")
            or os.environ.get("UNITARES_LEASE_PLANE_URL")
            or ""
        ).strip()
    return (
        os.environ.get("LEASE_PLANE_BASE_URL")
        or os.environ.get("UNITARES_LEASE_PLANE_URL")
        or DEFAULT_BASE_URL
    ).rstrip("/")


def _timeout_s() -> float:
    raw = os.environ.get("UNITARES_FILE_LEASE_TIMEOUT_S", "1.0")
    try:
        return max(0.05, float(raw))
    except ValueError:
        return 1.0


def _batch_timeout_s() -> float:
    raw = os.environ.get("UNITARES_FILE_LEASE_BATCH_TIMEOUT_S", str(DEFAULT_BATCH_TIMEOUT_S))
    try:
        return min(4.0, max(0.1, float(raw)))
    except ValueError:
        return DEFAULT_BATCH_TIMEOUT_S


def _ttl_s() -> int:
    raw = os.environ.get("UNITARES_FILE_LEASE_TTL_S", str(DEFAULT_TTL_S))
    try:
        return min(3600, max(1, int(raw)))
    except ValueError:
        return DEFAULT_TTL_S


# Failures that happen before the request reaches the plane, so nothing it asked
# for can have happened. Anything else may have been applied before the reply
# was lost.
_PRE_SEND_FAILURES: tuple[type[BaseException], ...] = (
    urllib.error.URLError,
    UnixSocketValidationError,
    FileNotFoundError,
    ConnectionRefusedError,
    socket.gaierror,
)


def _failed_before_send(exc: BaseException) -> bool:
    # A ValueError here is local validation (a malformed URL or port, or an
    # InsecureBearerTransportError), except an oversized reply, which arrived.
    if isinstance(exc, ValueError):
        return not isinstance(exc, ResponseTooLargeError)
    return isinstance(exc, _PRE_SEND_FAILURES)


def _http_json(
    method: str,
    path: str,
    *,
    token: str,
    body: dict[str, Any] | None = None,
    timeout_s: float | None = None,
) -> dict[str, Any]:
    """Never raises: every transport or decoding failure is a result dict."""
    try:
        data = None if body is None else json.dumps(body, separators=(",", ":")).encode("utf-8")
        headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        effective_timeout = _timeout_s() if timeout_s is None else max(0.05, timeout_s)
        is_unix, sock_path, unix_error = _unix_socket_config()
        if is_unix:
            if unix_error or not sock_path:
                return {
                    "ok": False,
                    "error": "service_unavailable",
                    "reason": "UnixSocketValidationError",
                }
            headers["Connection"] = "close"
            _status, raw = _unix_http_request(
                sock_path,
                method,
                path,
                headers=headers,
                body=data,
                timeout_s=effective_timeout,
            )
        else:
            request = urllib.request.Request(
                _base_url() + path,
                data=data,
                headers=headers,
                method=method,
            )
            try:
                with authorization_safe_urlopen(
                    request,
                    timeout=effective_timeout,
                ) as response:
                    raw = read_limited_response(response)
            except urllib.error.HTTPError as exc:
                raw = read_limited_response(exc)
    except Exception as exc:
        return {
            "ok": False,
            "error": "service_unavailable",
            "reason": type(exc).__name__,
            # urllib wraps a failure to connect or send in URLError; a timeout
            # waiting for the reply surfaces bare, after the plane has the
            # request. Only the latter may have taken effect server-side.
            "delivery_uncertain": not _failed_before_send(exc),
        }

    # A reply that cannot be decoded (for example one cut off mid-body) still
    # means the plane had the request, so what it asked for may have happened.
    try:
        payload = json.loads(raw.decode("utf-8")) if raw else {}
    except Exception:
        return {
            "ok": False,
            "error": "schema_invalid",
            "detail": "response was not JSON",
            "delivery_uncertain": True,
        }
    if not isinstance(payload, dict):
        return {"ok": False, "error": "schema_invalid", "delivery_uncertain": True}
    return payload


def _deadline_timeout(deadline: float | None, cap: float) -> float | None:
    if deadline is None:
        return cap
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return None
    return min(cap, remaining)


class _NamespaceProbeError(RuntimeError):
    """A path's repository/worktree namespace could not be verified."""


# Returned by _worktree_roots only when the path is verifiably outside every
# git repository. ``None`` still means the probe failed or was cut short.
_NOT_A_REPO = object()


def _has_dotgit_ancestor(probe: Path) -> bool:
    for directory in (probe, *probe.parents):
        try:
            os.lstat(directory / ".git")
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            return True  # cannot tell; treat as a possible repository
        return True
    return False


# Variables that select a repository or work tree instead of discovering one
# from the path (git's own ``rev-parse --local-env-vars`` set, less its config
# variables), plus the two that bound discovery itself. A lease namespace must
# depend on the target path alone, so the probe never inherits them: otherwise
# two sessions could map one file to different surfaces, or one could fail to
# find the repository at all. Config variables (GIT_CONFIG_COUNT/KEY_n/VALUE_n,
# GIT_CONFIG_PARAMETERS, global/system config) stay: they cannot move
# discovery, and operators use them to grant safe.directory.
_GIT_REPOSITORY_ENV = frozenset(
    {
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_CEILING_DIRECTORIES",
        "GIT_COMMON_DIR",
        "GIT_DISCOVERY_ACROSS_FILESYSTEM",
        "GIT_DIR",
        "GIT_GRAFT_FILE",
        "GIT_IMPLICIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_NO_REPLACE_OBJECTS",
        "GIT_OBJECT_DIRECTORY",
        "GIT_PREFIX",
        "GIT_REPLACE_REF_BASE",
        "GIT_SHALLOW_FILE",
        "GIT_WORK_TREE",
    }
)


def _git_probe_env() -> dict[str, str]:
    env = {
        name: value
        for name, value in os.environ.items()
        if name not in _GIT_REPOSITORY_ENV
    }
    env["LC_ALL"] = "C"
    return env


def _relative_to_root(path: Path, root: Path) -> Path:
    """``path.relative_to(root)``, also accepting a case alias of ``root``.

    Git reports the worktree root with its stored casing. On a case-insensitive
    volume a caller may spell those directories differently; the spellings are
    accepted only when they name the same directory on disk.
    """
    try:
        return path.relative_to(root)
    except ValueError:
        pass
    count = len(root.parts)
    prefix = path.parts[:count]
    if len(prefix) < count or any(
        mine.casefold() != stored.casefold() for mine, stored in zip(prefix, root.parts)
    ):
        raise ValueError(f"{path} is not under {root}")
    try:
        same = os.path.samefile(Path(*prefix), root)
    except OSError:
        same = False
    if not same:
        raise ValueError(f"{path} is not under {root}")
    return Path(*path.parts[count:])


def _nested_checkout_between(worktree_root: Path, relative: Path, is_dir: bool) -> bool:
    """Whether a ``.git`` entry sits between ``worktree_root`` and the path.

    Such an entry marks a nested checkout (submodule, linked worktree or
    independent repository) whose namespace is not the outer root's, so a
    cached outer root must not be reused for the path.
    """
    directory = worktree_root
    for part in relative.parts if is_dir else relative.parts[:-1]:
        directory = directory / part
        try:
            os.lstat(directory / ".git")
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            return True  # cannot tell; probe the path itself
        return True
    return False


def _verified_not_a_repo(probe: Path, stderr: str) -> bool:
    lowered = stderr.lower()
    if "not a git repository" not in lowered or "dubious ownership" in lowered:
        return False
    return not _has_dotgit_ancestor(probe)


def _worktree_roots(
    start: Path,
    *,
    timeout_s: float = 0.75,
) -> tuple[Path, Path] | object | None:
    """Return (worktree root, repository-unique file namespace root).

    Returns ``_NOT_A_REPO`` when the path is verifiably outside any git
    repository and ``None`` when the probe failed, timed out, or git refused.
    """
    import subprocess

    if timeout_s <= 0:
        return None
    probe = start if start.is_dir() else start.parent
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    try:
        out = subprocess.run(
            ["git", "-C", str(probe), "rev-parse", "--show-toplevel", "--git-common-dir"],
            capture_output=True,
            text=True,
            timeout=min(0.75, max(0.01, timeout_s)),
            env=_git_probe_env(),
        )
        if out.returncode != 0:
            if _verified_not_a_repo(probe, out.stderr or ""):
                return _NOT_A_REPO
            return None
        lines = out.stdout.splitlines()
        if len(lines) < 2:
            return None
        worktree_root = Path(lines[0].strip()).resolve()
        common_dir = Path(lines[1].strip())
        if not common_dir.is_absolute():
            # Relative to the probe directory. Re-anchor it on git's stored
            # spelling of the worktree root so a case alias of the probe path
            # does not leak into the namespace.
            try:
                anchor = worktree_root / _relative_to_root(probe.resolve(), worktree_root)
            except ValueError:
                anchor = probe
            common_dir = anchor / common_dir
        common_dir = common_dir.resolve()

        # Ordinary and linked worktrees share <main>/.git, so the real main
        # checkout remains the clearest namespace. Separate-git-dir and
        # submodule layouts do not have that relationship; use a synthetic
        # path under their unique common dir rather than collapsing unrelated
        # repositories onto common_dir.parent.
        main_candidate = common_dir.parent
        main_dotgit = main_candidate / ".git"
        if main_dotgit.is_dir() and main_dotgit.resolve() == common_dir:
            namespace_root = main_candidate
        else:
            namespace_root = common_dir / "unitares-worktree-files"
        return worktree_root, namespace_root
    except Exception:
        return None


def _canonicalize_worktree_path(
    p: Path,
    roots: tuple[Path, Path] | None = None,
    root_cache: list[tuple[Path, Path]] | None = None,
    deadline: float | None = None,
    *,
    strict: bool = False,
) -> Path:
    """Map a path inside a git worktree to the equivalent path in the repo's
    main/shared checkout, so the SAME logical file across different worktrees
    collapses to ONE ``file://`` surface.

    Why this matters: the lease-plane ``file:`` scheme canonicalizes surfaces by
    realpath (server-side), so two worktrees of the same repo produce two
    DISTINCT surfaces for the same logical file. Concurrent agents editing that
    file from different worktrees — the dominant multi-agent pattern here — then
    acquire independent leases and never see each other's claim. (That is the
    exact dual-writer collision the file lease is meant to prevent.) Mapping
    every worktree path into one repository-unique namespace collapses them to
    one surface, so the second agent's acquire conflicts.

    Fail-open by default: any git error returns ``p`` unchanged. A coordination
    nicety must never break an edit, so we degrade to the prior per-worktree
    behavior rather than raising. With ``strict`` (required lease mode) only a
    path verifiably outside every repository keeps its raw path; a failed,
    refused or deadline-cut probe raises ``_NamespaceProbeError``.
    """
    try:
        resolved_path = p.resolve()
        candidates: list[tuple[Path, Path]] = []
        if isinstance(roots, tuple):
            candidates.append(roots)
        if root_cache is not None:
            candidates.extend(item for item in root_cache if item not in candidates)
        is_dir = resolved_path.is_dir()
        for worktree_root, namespace_root in candidates:
            try:
                relative = _relative_to_root(resolved_path, worktree_root)
            except ValueError:
                continue
            if _nested_checkout_between(worktree_root, relative, is_dir):
                continue
            return namespace_root / relative

        timeout_s = _deadline_timeout(deadline, 0.75)
        if timeout_s is None:
            raise _NamespaceProbeError("deadline reached before the namespace probe")
        resolved_roots = _worktree_roots(resolved_path, timeout_s=timeout_s)
        if resolved_roots is _NOT_A_REPO:
            return p
        if not isinstance(resolved_roots, tuple):
            raise _NamespaceProbeError("namespace probe failed")
        if root_cache is not None and resolved_roots not in root_cache:
            root_cache.append(resolved_roots)
        worktree_root, namespace_root = resolved_roots
        return namespace_root / _relative_to_root(resolved_path, worktree_root)
    except Exception as exc:
        if strict:
            if isinstance(exc, _NamespaceProbeError):
                raise
            raise _NamespaceProbeError(type(exc).__name__) from exc
        _debug(f"worktree namespace fallback to raw path for {p}: {exc}")
        return p


def _surface_id(
    path: str,
    workspace: Path,
    roots: tuple[Path, Path] | None = None,
    root_cache: list[tuple[Path, Path]] | None = None,
    deadline: float | None = None,
    *,
    strict: bool = False,
) -> str:
    try:
        p = Path(path).expanduser()
    except Exception as exc:  # e.g. ``~unknown-user/...``
        if strict:
            raise _NamespaceProbeError(f"cannot expand {path!r}") from exc
        p = Path(path)
    if not p.is_absolute():
        p = workspace / p
    # Collapse worktrees of the same repo to a single surface so concurrent
    # agents in different worktrees see each other's lease (see
    # _canonicalize_worktree_path). Fail-open to the raw absolute path unless
    # ``strict``.
    p = _canonicalize_worktree_path(
        p, roots, root_cache, deadline, strict=strict
    ).resolve()
    return f"file://{p}"


def _load_state(
    workspace: Path,
    slot: str,
    tool_use_id: str = "",
    *,
    token: str,
    host: str | None = None,
) -> dict[str, Any]:
    path = _state_path(workspace, slot, tool_use_id, host=host or "")
    if path.is_file():
        data = _read_protected_state(path)
        if not _state_has_valid_mac(data, token) or not _state_is_bound(
            data,
            workspace=workspace,
            slot=slot,
            tool_use_id=tool_use_id,
            host=host,
        ):
            raise UnsupportedLeaseStateError(
                f"untrusted or ownership-mismatched lease state at {path}"
            )
        return data
    new_state: dict[str, Any] = {
        "version": STATE_VERSION,
        "slot": slot,
        "workspace": str(workspace.resolve()),
        "tool_use_id": tool_use_id,
        "holder_uuid": "",
        "leases": {},
    }
    if host:
        new_state["host"] = host
    return new_state


def _holder_uuid(workspace: Path, event: EditHookEvent, state: dict[str, Any]) -> str:
    if event.tool_use_id:
        return _expected_holder_uuid(event.host, event.session_id, event.tool_use_id)
    existing = str(state.get("holder_uuid") or "").strip()
    if existing:
        return existing
    cache = _read_json(_session_cache_path(workspace, event.session_id))
    cached = str(cache.get("uuid") or cache.get("agent_uuid") or "").strip()
    if cached:
        return cached
    return str(
        uuid.uuid5(uuid.NAMESPACE_URL, f"unitares:file-lease:{workspace}:{event.session_id}")
    )


def _save_state(
    workspace: Path,
    slot: str,
    state: dict[str, Any],
    tool_use_id: str = "",
    *,
    token: str,
    host: str | None = None,
) -> None:
    resolved_host = host if host is not None else str(state.get("host") or "")
    path = _state_path(workspace, slot, tool_use_id, host=resolved_host)
    if not _state_is_bound(
        state,
        workspace=workspace,
        slot=slot,
        tool_use_id=tool_use_id,
    ):
        raise UnsupportedLeaseStateError(
            "refusing to persist lease state without exact holder/event/surface binding"
        )
    state["integrity"] = _state_mac(state, token)
    _write_json(path, state)


def _block(message: str) -> int:
    print(message, file=sys.stderr)
    return 2


def _fail_open_or_block(message: str) -> int:
    _debug(message)
    if _required():
        return _block(f"BLOCKED: file lease required but unavailable: {message}")
    return 0


def _heartbeat(
    token: str,
    lease_id: str,
    *,
    timeout_s: float | None = None,
) -> dict[str, Any]:
    return _http_json(
        "POST",
        "/v1/lease/heartbeat",
        token=token,
        body={"lease_id": lease_id},
        timeout_s=timeout_s,
    )


def _release(
    token: str,
    lease_id: str,
    *,
    timeout_s: float | None = None,
) -> dict[str, Any]:
    return _http_json(
        "POST",
        "/v1/lease/release",
        token=token,
        body={"lease_id": lease_id, "release_reason": "normal"},
        timeout_s=timeout_s,
    )


# An acquire whose reply times out may still have been granted: the plane has the
# request and creates the lease, but the hook fails open without knowing it holds
# one, and the orphan blocks this session's next edit of the same file until the
# TTL reaps it (governance-plugin#500). Such acquires are recorded as pending and
# resolved only once the tool call is over (post-edit, batch release, session
# end). Pre-edit never resolves them: a release it sent could time out, commit
# later, and take the lease from a retry of the same call that had reacquired it.
#
# A lookup that finds nothing may have run before a late grant committed, so the
# row is kept for this long after the request, except on the session's final pass.
_PENDING_LATE_GRANT_GRACE_S = 10.0


def _resolve_pending_acquire(
    token: str,
    surface_id: str,
    row: dict[str, Any],
    *,
    deadline: float,
    final: bool,
) -> bool:
    """Release the lease a timed-out acquire may hold. True when resolved.

    Looks up the surface's current lease and releases it only when its holder is
    this edit's own per-call holder uuid, so a lease held by any other edit or
    agent is never touched. A lookup or release that cannot complete leaves the
    row for a later release path; the TTL stays the final backstop.
    """
    timeout_s = _remaining_timeout(deadline)
    if timeout_s is None:
        return False
    status = _http_json(
        "GET",
        "/v1/lease/status?surface_id=" + urllib.parse.quote(surface_id, safe=""),
        token=token,
        timeout_s=timeout_s,
    )
    if status.get("ok") is not True:
        _debug(f"pending acquire lookup failed for {surface_id}: {status.get('error')}")
        return False
    # Another request of this edit (a retry) may still be queued and grant later,
    # so even after a release the row is kept within the grace window.
    requested_at = row.get("requested_at")
    settled = (
        final
        or not isinstance(requested_at, (int, float))
        or time.time() - requested_at > _PENDING_LATE_GRANT_GRACE_S
    )
    lease = status.get("lease")
    holder = row.get("holder_uuid")
    if not isinstance(lease, dict) or not holder or lease.get("holder_agent_uuid") != holder:
        return settled  # nothing of ours is held now
    lease_id = str(lease.get("lease_id") or "")
    timeout_s = _remaining_timeout(deadline)
    if not lease_id or timeout_s is None:
        return False
    result = _release(token, lease_id, timeout_s=timeout_s)
    if result.get("ok") is True or result.get("error") in {"not_found", "expired"}:
        _debug(f"released orphaned lease {lease_id} from a timed-out acquire")
        return settled
    _debug(f"pending acquire release failed for {surface_id}: {result.get('error')}")
    return False


def _resolve_pending_acquires(
    token: str,
    state: dict[str, Any],
    *,
    deadline: float,
    final: bool = False,
) -> bool:
    """Resolve every pending acquire in ``state``. True if the deadline ran out."""
    pending = state.get("pending_acquires")
    if not isinstance(pending, dict):
        return False
    for surface_id, row in list(pending.items()):
        if _remaining_timeout(deadline) is None:
            _debug("pending acquire deadline reached; TTL cleanup remains")
            return True
        if isinstance(row, dict) and _resolve_pending_acquire(
            token, surface_id, row, deadline=deadline, final=final
        ):
            pending.pop(surface_id, None)
    if not pending:
        state.pop("pending_acquires", None)
    return False


def _self_heal_eta(expires_at: Any) -> str:
    """Human phrase for when a `file://` lease auto-clears.

    File leases take the `remote_heartbeat` path: a pure TTL row with no
    auto-renewing holder, swept by the reaper at `expires_at`. So a lease held
    by a *dead* session is not permanent — it clears on its own. This phrase
    tells the operator that, so they don't reflexively force-release a lease
    that would have cleared by itself.
    """
    if not isinstance(expires_at, str) or not expires_at:
        return ""
    try:
        from datetime import datetime, timezone

        exp = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
        remaining = (exp - datetime.now(timezone.utc)).total_seconds()
    except Exception:
        return ""
    if remaining <= 30:
        return " (expiring now — should clear within a reaper cycle)"
    minutes = int(remaining // 60) or 1
    return f" (auto-clears in ~{minutes} min if the holder is gone — no action needed)"


def _remaining_timeout(deadline: float) -> float | None:
    return _deadline_timeout(deadline, _timeout_s())


def _lease_row_surface_matches(key: str, row: dict[str, Any], surface_id: str) -> bool:
    return key == surface_id or row.get("requested_surface_id") == surface_id


def _lease_owned_by_event(
    row: Any,
    *,
    holder_uuid: str,
    tool_use_id: str,
) -> bool:
    if not isinstance(row, dict) or row.get("holder_uuid") != holder_uuid:
        return False
    return not tool_use_id or row.get("tool_use_id") == tool_use_id


def _persist_or_remove_state(
    workspace: Path,
    slot: str,
    state: dict[str, Any],
    tool_use_id: str = "",
    *,
    token: str,
    keep_lock_sidecar: bool = False,
) -> None:
    resolved_host = str(state.get("host") or "")
    if _has_tracked_rows(state):
        _save_state(workspace, slot, state, tool_use_id, token=token, host=resolved_host)
    else:
        path = _state_path(workspace, slot, tool_use_id, host=resolved_host)
        path.unlink(missing_ok=True)
        # A caller that keeps working under the lock after this must keep the
        # sidecar: unlinking it would let another process lock a new inode.
        if tool_use_id and not keep_lock_sidecar:
            _remove_edit_lock_sidecar(path)


def _remove_edit_lock_sidecar(state_path: Path) -> None:
    """Drop the flock sidecar of a per-edit state file once that file is gone.

    ``session_cache_lock`` serializes writers through ``<state>.lock`` and
    deliberately leaves that sidecar in place, because a session-wide slot path
    is reused by every later writer. A per-edit path is different: it is keyed
    by a ``tool_use_id`` the host never reuses, so after its state JSON is
    unlinked nothing will ever lock that path again and the sidecar is pure
    litter. Left in place, every edit leaked one zero-byte ``.lock`` into
    ``.unitares`` forever (3,833 of them in one home directory by 2026-09-10).

    Only per-edit names are touched; the session-wide sidecar is never removed.
    Callers hold the sidecar's lock when they call this. A waiter that then
    acquires the unlinked inode re-reads the state file and treats a missing
    file as nothing to release, so removing the sidecar under the lock is safe.
    """
    if "-edit-" not in state_path.name:
        return
    state_path.with_suffix(".lock").unlink(missing_ok=True)


def _rollback_batch_leases(
    *,
    token: str,
    workspace: Path,
    slot: str,
    state: dict[str, Any],
    rollback_keys: list[str],
    deadline: float,
    tool_use_id: str = "",
    keep_lock_sidecar: bool = False,
) -> None:
    """Release every target lease owned by a batch that will not run."""
    leases = state.get("leases")
    if not isinstance(leases, dict):
        return
    for key in reversed(rollback_keys):
        row = leases.get(key)
        if not isinstance(row, dict) or not row.get("lease_id"):
            continue
        timeout_s = _remaining_timeout(deadline)
        if timeout_s is None:
            _debug(f"rollback deadline reached for {key}; TTL/session cleanup remains")
            break
        result = _release(token, str(row["lease_id"]), timeout_s=timeout_s)
        if result.get("ok") is True or result.get("error") in {"not_found", "expired"}:
            leases.pop(key, None)
        else:
            _debug(f"rollback release failed for {key}: {result.get('error')}")
    # Pending acquires are kept for the post-call release paths; see
    # _PENDING_LATE_GRANT_GRACE_S for why rollback never resolves them.
    _persist_or_remove_state(
        workspace,
        slot,
        state,
        tool_use_id,
        token=token,
        keep_lock_sidecar=keep_lock_sidecar,
    )


def _find_own_session_blocking_lease(
    workspace: Path,
    slot: str,
    *,
    blocking_lease_id: str,
    held_by_uuid: str,
    current_tool_use_id: str,
    token: str,
    deadline: float | None = None,
    host: str = "",
) -> dict[str, Any] | None:
    """Return prior-edit lease metadata if THIS session holds the blocking lease.

    On hosts without a PostToolUseFailure hook (e.g. Codex), a failed edit
    leaves its per-call lease active until TTL expiry. Likewise, a timed-out
    acquire recorded under ``pending_acquires`` (#501) may have committed on the
    lease plane and block the next edit in the same session. Matching against
    trusted local state files for the same slot lets the block message tell the
    caller it hit its own stale edit lease rather than falsely blaming another
    agent. Bounded by ``deadline`` and defensive against corrupt state records
    so a diagnostic failure can never displace a confirmed ``held_by_other``
    block.
    """
    if not slot or (not blocking_lease_id and not held_by_uuid):
        return None
    if deadline is not None and time.monotonic() >= deadline:
        return None
    for path in _state_paths(
        workspace,
        slot,
        deadline=deadline,
        max_bytes=_MAX_DIAGNOSTIC_STATE_BYTES,
        host=host,
    ):
        if deadline is not None and time.monotonic() >= deadline:
            return None
        try:
            data = _read_bounded_regular_json(
                path,
                max_bytes=_MAX_DIAGNOSTIC_STATE_BYTES,
                require_private_owner=True,
            )
            if not data:
                continue
            prior_tool_use_id = str(data.get("tool_use_id") or "")
            if current_tool_use_id and prior_tool_use_id == current_tool_use_id:
                continue
            if not _state_has_valid_mac(data, token) or not _state_is_bound(
                data,
                workspace=workspace,
                slot=slot,
                tool_use_id=prior_tool_use_id,
                host=host or None,
            ):
                continue
        except Exception as exc:
            _debug(f"skipping unreadable lease state during contention lookup ({path}): {exc}")
            continue
        leases = data.get("leases")
        if isinstance(leases, dict):
            for entry in leases.values():
                if not isinstance(entry, dict):
                    continue
                entry_lease_id = str(entry.get("lease_id") or "")
                entry_holder = str(entry.get("holder_uuid") or data.get("holder_uuid") or "")
                if (blocking_lease_id and entry_lease_id == blocking_lease_id) or (
                    held_by_uuid and entry_holder == held_by_uuid
                ):
                    return {
                        "tool_use_id": prior_tool_use_id or str(entry.get("tool_use_id") or ""),
                        "lease_id": entry_lease_id,
                        "holder_uuid": entry_holder,
                        "host": str(entry.get("host") or data.get("host") or ""),
                    }
        pending = data.get("pending_acquires")
        if isinstance(pending, dict):
            for entry in pending.values():
                if not isinstance(entry, dict):
                    continue
                entry_holder = str(entry.get("holder_uuid") or data.get("holder_uuid") or "")
                if held_by_uuid and entry_holder == held_by_uuid:
                    return {
                        "tool_use_id": prior_tool_use_id or str(entry.get("tool_use_id") or ""),
                        "lease_id": blocking_lease_id,
                        "holder_uuid": entry_holder,
                        "host": str(entry.get("host") or data.get("host") or ""),
                    }
    return None


def _cmd_pre_edit_locked(args: argparse.Namespace, stdin_text: str) -> int:
    if not _enabled():
        return 0

    workspace = _resolve_workspace(args.workspace, args.host, stdin_text)
    try:
        payload = normalize_edit_hook(stdin_text, host=args.host)
    except EditHookPayloadError as exc:
        return _fail_open_or_block(f"invalid {args.host} edit payload: {exc}")
    if not payload.session_id:
        return _fail_open_or_block("missing session_id")
    if not payload.tool_use_id:
        return _fail_open_or_block(
            f"missing tool_use_id in {args.host} edit payload; lease ownership "
            "cannot be correlated safely"
        )

    token, source = _bearer_token_with_source()
    if not token:
        if source == "insecure_transport":
            # A configured bearer is never sent over cleartext HTTP or an
            # invalid Unix socket; "missing" sent operators looking for a token
            # they had already set (#453).
            return _fail_open_or_block(
                "LEASE_PLANE_BEARER_TOKEN is set but is not sent over this "
                "transport: use an https:// lease plane or a valid "
                "UNITARES_LEASE_PLANE_UNIX_SOCKET, or set "
                "UNITARES_ALLOW_INSECURE_LOOPBACK_LEASE_HTTP=1 for a loopback "
                "development lease plane"
            )
        return _fail_open_or_block("missing LEASE_PLANE_BEARER_TOKEN")

    try:
        state = _load_state(
            workspace,
            payload.session_id,
            payload.tool_use_id,
            token=token,
            host=payload.host,
        )
    except UnsupportedLeaseStateError as exc:
        return _fail_open_or_block(str(exc))
    holder_uuid = _holder_uuid(workspace, payload, state)
    leases = state.setdefault("leases", {})
    if not isinstance(leases, dict):
        leases = {}
        state["leases"] = leases

    batch_budget = _batch_timeout_s()
    deadline = time.monotonic() + batch_budget
    rollback_reserve = min(0.75, batch_budget / 3.0)
    operation_deadline = deadline - rollback_reserve
    # The state is bound to this event, so every lease it holds belongs to this
    # edit. If the edit is blocked, all of them go, whatever path spelling an
    # earlier attempt used and however early this attempt stops.
    rollback_keys: list[str] = [
        key
        for key, row in leases.items()
        if isinstance(row, dict)
        and row.get("lease_id")
        and _lease_owned_by_event(
            row,
            holder_uuid=holder_uuid,
            tool_use_id=payload.tool_use_id,
        )
    ]

    def rollback(*, final: bool = True) -> None:
        try:
            _rollback_batch_leases(
                token=token,
                workspace=workspace,
                slot=payload.session_id,
                state=state,
                rollback_keys=rollback_keys,
                deadline=deadline,
                tool_use_id=payload.tool_use_id,
                keep_lock_sidecar=not final,
            )
        except Exception as exc:
            # A local persistence failure must not replace the original lease
            # decision. Remote releases were attempted first; TTL remains the
            # final backstop for any row that could not be recorded locally.
            _debug(f"batch rollback persistence failed: {exc}")

    roots_timeout = _deadline_timeout(operation_deadline, 0.75)
    if roots_timeout is None:
        rollback()
        return _fail_open_or_block("batch lease deadline reached during path setup")
    roots = _worktree_roots(workspace, timeout_s=roots_timeout)
    # Required mode keeps blocking a workspace that is not a verified git
    # checkout (including one outside any repository); individual targets
    # outside every repository are still allowed below.
    if not isinstance(roots, tuple) and _required():
        rollback()
        return _fail_open_or_block(
            "required lease mode could not verify the repository/worktree namespace"
        )
    root_cache: list[tuple[Path, Path]] = []
    targets_by_surface: dict[str, str] = {}
    for file_path in payload.paths:
        if _deadline_timeout(operation_deadline, 1.0) is None:
            rollback()
            return _fail_open_or_block("batch lease deadline reached during path setup")
        try:
            surface_id = _surface_id(
                file_path,
                workspace,
                roots,
                root_cache,
                operation_deadline,
                strict=_required(),
            )
        except _NamespaceProbeError:
            rollback()
            return _fail_open_or_block(
                "required lease mode could not verify the repository/worktree "
                f"namespace for {file_path}"
            )
        except Exception as exc:
            rollback()
            return _fail_open_or_block(
                f"could not derive a lease surface for {file_path}: {type(exc).__name__}"
            )
        targets_by_surface[surface_id] = file_path
    if _deadline_timeout(operation_deadline, 1.0) is None:
        rollback()
        return _fail_open_or_block("batch lease deadline reached during path setup")
    targets = sorted(targets_by_surface.items())

    # Retry rule: leases this event already holds are reused only when each
    # sits on exactly one surface computed now and no two share a surface.
    # Otherwise an earlier attempt resolved its targets differently, so all of
    # the event's leases are released and the current set is acquired fresh;
    # if that release does not complete, the edit fails closed (or open in
    # default mode). Rows are matched by surface only, never by path spelling.
    existing_by_surface: dict[str, str] = {}
    for key in rollback_keys:
        row = leases.get(key)
        matches = [
            surface
            for surface in targets_by_surface
            if isinstance(row, dict) and _lease_row_surface_matches(key, row, surface)
        ]
        if len(matches) != 1 or matches[0] in existing_by_surface:
            existing_by_surface = {}
            rollback(final=False)  # acquisition continues under this lock
            if any(held in leases for held in rollback_keys):
                return _fail_open_or_block(
                    "an earlier attempt of this edit holds leases on other surfaces "
                    "that could not be released"
                )
            break
        existing_by_surface[matches[0]] = key

    for surface_id, file_path in targets:
        timeout_s = _remaining_timeout(operation_deadline)
        if timeout_s is None:
            rollback()
            return _fail_open_or_block("batch lease deadline reached")

        existing_key = existing_by_surface.get(surface_id)
        if existing_key is not None:
            existing = leases[existing_key]
            heartbeat = _heartbeat(token, str(existing["lease_id"]), timeout_s=timeout_s)
            if heartbeat.get("ok") is True:
                existing["last_heartbeat_at"] = time.time()
                try:
                    _save_state(
                        workspace,
                        payload.session_id,
                        state,
                        payload.tool_use_id,
                        token=token,
                    )
                except Exception as exc:
                    rollback()
                    return _fail_open_or_block(
                        f"lease state persistence failed after heartbeat: {exc}"
                    )
                continue
            if heartbeat.get("error") not in {"not_found", "expired"}:
                rollback()
                return _fail_open_or_block(
                    f"heartbeat failed for {surface_id}: {heartbeat.get('error')}"
                )
            leases.pop(existing_key, None)

        body = {
            "surface_id": surface_id,
            "holder_agent_uuid": holder_uuid,
            "holder_class": "process_instance",
            "holder_kind": "remote_heartbeat",
            "ttl_s": _ttl_s(),
            "holder_pid": str(os.getpid()),
            "intent": f"{payload.host} plugin {payload.tool_name}",
            "audit_session": payload.session_id,
        }
        timeout_s = _remaining_timeout(operation_deadline)
        if timeout_s is None:
            result: dict[str, Any] = {"ok": False, "error": "batch_timeout"}
        else:
            result = _http_json(
                "POST",
                "/v1/lease/acquire",
                token=token,
                body=body,
                timeout_s=timeout_s,
            )
        if result.get("ok") is True:
            lease = result.get("lease") if isinstance(result.get("lease"), dict) else {}
            lease_id = str(lease.get("lease_id") or "")
            if not lease_id:
                rollback()
                return _fail_open_or_block("acquire response missing lease_id")
            key = str(lease.get("surface_id") or surface_id)
            idempotent = bool(result.get("idempotent"))
            state["holder_uuid"] = holder_uuid
            state["host"] = payload.host
            leases[key] = {
                "lease_id": lease_id,
                "path": file_path,
                "surface_id": key,
                "requested_surface_id": surface_id,
                "expires_at": lease.get("expires_at"),
                "acquired_at": time.time(),
                "idempotent": idempotent,
                "holder_uuid": holder_uuid,
                "tool_use_id": payload.tool_use_id,
                "host": payload.host,
            }
            if key not in rollback_keys:
                rollback_keys.append(key)
            # A pending row for this surface is kept even when this reply is
            # idempotent: one grant does not account for every earlier request
            # of this edit, and any still queued can commit later. The
            # post-call release settles it.
            try:
                _save_state(
                    workspace,
                    payload.session_id,
                    state,
                    payload.tool_use_id,
                    token=token,
                )
            except Exception as exc:
                rollback()
                return _fail_open_or_block(
                    f"lease state persistence failed after acquire: {exc}"
                )
            continue

        if result.get("delivery_uncertain") is True:
            # The plane may have granted this lease without the reply arriving.
            # Record it so the post-edit release and session end can find and
            # release it instead of leaving it to block the next edit.
            state["holder_uuid"] = holder_uuid
            state["host"] = payload.host
            pending = state.setdefault("pending_acquires", {})
            pending[surface_id] = {
                "surface_id": surface_id,
                "path": file_path,
                "holder_uuid": holder_uuid,
                "tool_use_id": payload.tool_use_id,
                "host": payload.host,
                "requested_at": time.time(),
            }
        rollback()
        if result.get("error") == "held_by_other":
            expires_at = result.get("expires_at", "?")
            blocking_lease_id = str(result.get("blocking_lease_id") or "")
            held_by_uuid = str(result.get("held_by_uuid") or "")
            eta = _self_heal_eta(expires_at)
            diag_deadline = min(deadline, time.monotonic() + 0.25)
            try:
                own_prior = _find_own_session_blocking_lease(
                    workspace,
                    payload.session_id,
                    blocking_lease_id=blocking_lease_id,
                    held_by_uuid=held_by_uuid,
                    current_tool_use_id=payload.tool_use_id,
                    token=token,
                    deadline=diag_deadline,
                    host=payload.host,
                )
            except Exception as exc:
                _debug(f"own-session lease diagnostic failed: {exc}")
                own_prior = None
            if own_prior is not None:
                prior_tid = own_prior.get("tool_use_id") or "?"
                return _block(
                    "BLOCKED: file lease held by an earlier uncompleted or concurrent edit in this session\n"
                    f"  Path: {file_path}\n"
                    f"  Surface: {result.get('surface_id') or surface_id}\n"
                    f"  Blocking lease: {blocking_lease_id or '?'} (prior tool_use_id={prior_tid})\n"
                    f"  Expires: {expires_at}{eta}\n"
                    "An earlier or concurrent edit in this same session holds the lease "
                    "(for example, a sibling subagent edit or a failed patch on a host "
                    "without PostToolUseFailure cleanup).\n"
                    "Best action: wait for the short-lived lease above to clear or expire, "
                    "then retry this edit (or edit a different file in the meantime)."
                )
            return _block(
                "BLOCKED: file lease held by another agent\n"
                f"  Path: {file_path}\n"
                f"  Surface: {result.get('surface_id') or surface_id}\n"
                f"  Blocking lease: {blocking_lease_id or '?'}\n"
                # The holder is the other edit's per-call lease identity, not an
                # agent UUID that can be looked up in governance (#453).
                f"  Held by (another edit's lease holder): {held_by_uuid or '?'}\n"
                f"  Expires: {expires_at}{eta}\n"
                "This lease self-heals: file leases auto-expire at the time above even if the "
                "holding session died without releasing.\n"
                "Best action: wait for it to clear or edit a different file. Force-release "
                "(operator) is only for when you genuinely can't wait."
            )
        return _fail_open_or_block(
            f"acquire failed for {surface_id}: {result.get('error') or result}"
        )

    return 0


def cmd_pre_edit(args: argparse.Namespace, stdin_text: str) -> int:
    """Run one pre-edit state transaction under its stable tool lock."""
    if not _enabled():
        return 0
    workspace = _resolve_workspace(args.workspace, args.host, stdin_text)
    try:
        payload = normalize_edit_hook(stdin_text, host=args.host)
    except EditHookPayloadError:
        return _cmd_pre_edit_locked(args, stdin_text)
    if not payload.session_id or not payload.tool_use_id:
        return _cmd_pre_edit_locked(args, stdin_text)
    if not _bearer_token():
        return _cmd_pre_edit_locked(args, stdin_text)
    path = _state_path(workspace, payload.session_id, payload.tool_use_id, host=payload.host)
    try:
        with session_cache_lock(path):
            return _cmd_pre_edit_locked(args, stdin_text)
    except TimeoutError as exc:
        return _fail_open_or_block(str(exc))


def cmd_heartbeat_session(args: argparse.Namespace, stdin_text: str) -> int:
    # File leases are scoped to one edit and released by PostToolUse. Retain
    # this command as a compatibility no-op so an old external caller cannot
    # accidentally keep residual leases alive indefinitely.
    _debug("heartbeat-session is deprecated; edit leases are not renewed")
    return 0


def _release_state_file(
    state_path: Path,
    *,
    workspace: Path,
    token: str,
    deadline: float,
    expected_slot: str | None = None,
    expected_tool_use_id: str | None = None,
    expected_host: str | None = None,
    final: bool = False,
    resolve_pending: bool = True,
) -> bool:
    """Release one state file under its stable lock.

    Returns whether the aggregate deadline was reached. Unsupported or
    ownership-mismatched state is preserved for a newer client or TTL cleanup.
    ``final`` marks the session's last pass, which stops waiting for late grants.
    ``resolve_pending=False`` releases only leases with a known id.
    """
    if not state_path.is_file():
        return False
    lock_timeout = deadline - time.monotonic()
    if lock_timeout <= 0:
        _debug("release deadline reached before state lock; TTL cleanup remains")
        return True
    try:
        with session_cache_lock(state_path, timeout_s=lock_timeout):
            if not state_path.is_file():
                return False
            state = _read_protected_state(state_path)
            slot = expected_slot or str(state.get("slot") or "")
            if not _state_has_valid_mac(state, token) or not _state_is_bound(
                state,
                workspace=workspace,
                slot=slot,
                tool_use_id=expected_tool_use_id,
                host=expected_host,
            ):
                _debug(f"release preserved untrusted or mismatched state: {state_path}")
                return False
            leases = state.get("leases")
            deadline_reached = False
            if isinstance(leases, dict):
                for surface, row in list(leases.items()):
                    if not isinstance(row, dict) or not row.get("lease_id"):
                        continue
                    timeout_s = _remaining_timeout(deadline)
                    if timeout_s is None:
                        _debug("release deadline reached; TTL cleanup remains")
                        deadline_reached = True
                        break
                    result = _release(token, str(row["lease_id"]), timeout_s=timeout_s)
                    if result.get("ok") is True or result.get("error") in {
                        "not_found",
                        "expired",
                    }:
                        leases.pop(surface, None)
                    else:
                        _debug(f"release failed for {surface}: {result.get('error')}")
            if resolve_pending and not deadline_reached:
                deadline_reached = _resolve_pending_acquires(
                    token, state, deadline=deadline, final=final
                )
            if _has_tracked_rows(state):
                # Re-sign the state: it changed, and an unsigned rewrite would
                # read as untrusted to the next release and be left to the TTL.
                state["integrity"] = _state_mac(state, token)
                _write_json(state_path, state)
            else:
                state_path.unlink(missing_ok=True)
                _remove_edit_lock_sidecar(state_path)
            return deadline_reached
    except TimeoutError:
        _debug(f"release lock deadline reached; TTL cleanup remains: {state_path}")
        return True


def cmd_release_session(args: argparse.Namespace, stdin_text: str) -> int:
    if not _enabled():
        return 0
    workspace = _resolve_workspace(args.workspace, args.host, stdin_text)
    session_id = _session_id(stdin_text)
    if not session_id:
        return 0
    token = _bearer_token()
    if not token:
        _debug("release skipped: missing token")
        return 0
    if args.budget is not None:
        release_budget = min(args.budget, 60.0) if args.budget > 0 else 0.05
    else:
        release_budget = (
            min(_batch_timeout_s(), 1.5)
            if args.host == "codex"
            else _batch_timeout_s()
        )
    deadline = time.monotonic() + release_budget
    state_paths = _state_paths(workspace, session_id, deadline=deadline, host=args.host)
    # Leases with a known id go first across every file, so the budget is not
    # spent looking up pending acquires that may have nothing left to release.
    for resolve_pending in (False, True):
        for state_path in state_paths:
            if time.monotonic() >= deadline:
                _debug("release-session deadline reached; TTL cleanup remains")
                return 0
            if _release_state_file(
                state_path,
                workspace=workspace,
                token=token,
                deadline=deadline,
                expected_slot=session_id,
                expected_host="agy" if args.host == "agy" else None,
                final=True,
                resolve_pending=resolve_pending,
            ):
                return 0
    return 0


def _cmd_release_edit_locked(args: argparse.Namespace, stdin_text: str) -> int:
    """Release leases for the just-completed edit event (PostToolUse).

    A `file://` lease only needs to exist for the duration of the write that
    holds it. Releasing it right after the edit — instead of heartbeating it
    until SessionEnd — means a file is leased only while actively being
    mutated, so a session that dies cannot strand a held lease (the immortal-
    lease class). The TTL remains a backstop for the crash-mid-edit window
    (acquire fired in pre-edit, the session died before this released).

    Fire-and-forget: always returns 0; never blocks the PostToolUse chain.
    """
    if not _enabled():
        return 0
    workspace = _resolve_workspace(args.workspace, args.host, stdin_text)
    try:
        payload = normalize_edit_hook(stdin_text, host=args.host)
    except EditHookPayloadError as exc:
        _debug(f"release-edit invalid {args.host} payload: {exc}")
        return 0
    if not payload.session_id:
        return 0
    if not payload.tool_use_id:
        _debug(
            f"release-edit skipped: {args.host} payload has no tool_use_id; "
            "session/TTL cleanup remains"
        )
        return 0
    token = _bearer_token()
    if not token:
        _debug("release-edit skipped: missing token")
        return 0
    state_tool_use_id = payload.tool_use_id
    try:
        state = _load_state(
            workspace,
            payload.session_id,
            state_tool_use_id,
            token=token,
            host=payload.host,
        )
    except UnsupportedLeaseStateError as exc:
        _debug(f"release-edit preserved state: {exc}")
        return 0
    leases = state.get("leases")
    if not isinstance(leases, dict) or not _has_tracked_rows(state):
        return 0
    release_budget = min(_batch_timeout_s(), 1.5) if args.host == "codex" else _batch_timeout_s()
    deadline = time.monotonic() + release_budget
    # The state is bound to this one edit event, and the edit has completed,
    # so every lease it holds is released, whatever path spelling or surface
    # each row was recorded under. No path matching and no git probe.
    keys = [
        key for key, row in leases.items() if isinstance(row, dict) and row.get("lease_id")
    ]
    for key in keys:
        timeout_s = _remaining_timeout(deadline)
        if timeout_s is None:
            _debug("release-edit batch deadline reached; session/TTL cleanup remains")
            break
        result = _release(token, str(leases[key]["lease_id"]), timeout_s=timeout_s)
        if result.get("ok") is not True and result.get("error") not in {"not_found", "expired"}:
            # Keep failures in state so session-end can retry; TTL is the final backstop.
            _debug(f"release-edit failed for {key}: {result.get('error')}")
            continue
        leases.pop(key, None)
    _resolve_pending_acquires(token, state, deadline=deadline)
    _persist_or_remove_state(
        workspace,
        payload.session_id,
        state,
        state_tool_use_id,
        token=token,
    )
    return 0


def cmd_release_edit(args: argparse.Namespace, stdin_text: str) -> int:
    """Release one completed edit under its exact tool-state lock."""
    if not _enabled():
        return 0
    workspace = _resolve_workspace(args.workspace, args.host, stdin_text)
    try:
        payload = normalize_edit_hook(stdin_text, host=args.host)
    except EditHookPayloadError:
        return _cmd_release_edit_locked(args, stdin_text)
    if not payload.session_id or not payload.tool_use_id:
        return _cmd_release_edit_locked(args, stdin_text)
    if not _bearer_token():
        return _cmd_release_edit_locked(args, stdin_text)
    path = _state_path(workspace, payload.session_id, payload.tool_use_id, host=payload.host)
    try:
        with session_cache_lock(path):
            return _cmd_release_edit_locked(args, stdin_text)
    except TimeoutError:
        _debug(f"release-edit lock timed out; TTL cleanup remains: {path}")
        return 0


def cmd_release_batch(args: argparse.Namespace, stdin_text: str) -> int:
    """Release only edit tool IDs proven complete by Claude PostToolBatch."""
    if not _enabled() or args.host != "claude":
        return 0
    try:
        payload = json.loads(stdin_text) if stdin_text.strip() else {}
    except json.JSONDecodeError:
        return 0
    if not isinstance(payload, dict):
        return 0
    session_id = str(payload.get("session_id") or "").strip()
    tool_calls = payload.get("tool_calls")
    if not session_id or not isinstance(tool_calls, list):
        return 0
    completed_ids: list[str] = []
    for call in tool_calls:
        if not isinstance(call, dict) or call.get("tool_name") not in {
            "Edit",
            "Write",
            "MultiEdit",
        }:
            continue
        tool_use_id = str(call.get("tool_use_id") or "").strip()
        if tool_use_id and tool_use_id not in completed_ids:
            completed_ids.append(tool_use_id)
    if not completed_ids:
        return 0
    token = _bearer_token()
    if not token:
        _debug("release-batch skipped: missing token")
        return 0
    release_budget = args.budget if args.budget is not None else _batch_timeout_s()
    deadline = time.monotonic() + max(0.05, min(release_budget, 60.0))
    workspace = Path(args.workspace).resolve()
    for tool_use_id in completed_ids:
        if time.monotonic() >= deadline:
            _debug("release-batch deadline reached; SessionEnd/TTL cleanup remains")
            break
        for state_path in (_state_path(workspace, session_id, tool_use_id, host="claude"),):
            if _release_state_file(
                state_path,
                workspace=workspace,
                token=token,
                deadline=deadline,
                expected_slot=session_id,
                expected_tool_use_id=tool_use_id,
                expected_host="claude",
            ):
                return 0
    return 0


def lease_status(timeout_s: float = 0.5, deadline_s: float = 1.5) -> dict[str, Any]:
    """Whether edits in this environment are actually lease-protected.

    Reads GET /v1/health with the bearer the edit hook would use, so "on"
    means an acquire would authenticate, not merely that a port is open.
    SessionStart calls this, so the whole probe (DNS, redirects, a slowly
    streamed body) is bounded by ``deadline_s`` of wall clock, not only by the
    per-operation socket timeout.
    """
    result: dict[str, Any] = {}

    def run() -> None:
        result.update(_lease_status_unbounded(timeout_s))

    worker = threading.Thread(target=run, name="lease-status-probe", daemon=True)
    worker.start()
    worker.join(max(0.05, deadline_s))
    if worker.is_alive() or not result:
        return {
            "state": "off",
            "reason": "unreachable",
            "url": _base_url(),
            "error": "deadline_exceeded",
        }
    return result


def _lease_status_unbounded(timeout_s: float) -> dict[str, Any]:
    url = _base_url()
    if not _enabled():
        return {"state": "disabled", "url": url}
    token, source = _bearer_token_with_source()
    is_unix, sock_path, unix_error = _unix_socket_config()
    if not token:
        if is_unix and source == "insecure_transport" and not unix_error and sock_path:
            try:
                _validate_unix_socket(sock_path)
            except UnixSocketValidationError as exc:
                if exc.reason == "unreachable":
                    return {
                        "state": "off",
                        "reason": "unreachable",
                        "url": url,
                        "bearer": "configured",
                        "error": "FileNotFoundError",
                    }
        reason = "insecure_transport" if source == "insecure_transport" else "no_bearer"
        return {"state": "off", "reason": reason, "url": url, "bearer": source}
    raw = b""
    if is_unix:
        if unix_error or not sock_path:
            return {"state": "off", "reason": "insecure_transport", "url": url, "bearer": source}
        try:
            code, raw = _unix_http_request(
                sock_path,
                "GET",
                "/v1/health",
                headers={
                    "Accept": "application/json",
                    "Authorization": f"Bearer {token}",
                    "Connection": "close",
                },
                timeout_s=max(0.05, timeout_s),
            )
            raw = raw[:65536]
        except UnixSocketValidationError as exc:
            return {
                "state": "off",
                "reason": "unreachable" if exc.reason == "unreachable" else "insecure_transport",
                "url": url,
                "bearer": source,
                "error": type(exc).__name__,
            }
        except Exception as exc:
            return {
                "state": "off",
                "reason": "unreachable",
                "url": url,
                "bearer": source,
                "error": type(exc).__name__,
            }
    else:
        request = urllib.request.Request(
            url + "/v1/health",
            headers={"Accept": "application/json", "Authorization": f"Bearer {token}"},
            method="GET",
        )
        try:
            with authorization_safe_urlopen(request, timeout=max(0.05, timeout_s)) as response:
                code = response.status
                raw = response.read(65536)
        except urllib.error.HTTPError as exc:
            code = exc.code
        except Exception as exc:
            return {
                "state": "off",
                "reason": "unreachable",
                "url": url,
                "bearer": source,
                "error": type(exc).__name__,
            }
    if 200 <= code < 300:
        # A 2xx alone could come from any web server on that port; "on" needs
        # the lease plane's own health shape, the protocol the acquire speaks.
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except (UnicodeDecodeError, ValueError):
            body = {}
        protocol = body.get("protocol_version") if isinstance(body, dict) else None
        if (
            isinstance(body, dict)
            and body.get("ok") is True
            and isinstance(protocol, str)
            and protocol.startswith("v1.")
        ):
            return {"state": "on", "url": url, "bearer": source, "protocol_version": protocol}
        return {"state": "off", "reason": "not_a_lease_plane", "url": url, "bearer": source}
    if code in (401, 403):
        return {"state": "off", "reason": "bearer_rejected", "url": url, "bearer": source}
    return {"state": "off", "reason": f"http_{code}", "url": url, "bearer": source}


def _status_line(status: dict[str, Any]) -> str:
    """One line for session context when leases are enabled but not working;
    empty when they work or were switched off on purpose."""
    if status.get("state") != "off":
        return ""
    url = status.get("url", "")
    reason = status.get("reason")
    if reason == "unreachable":
        why = f"no lease plane answered at {url}"
        fix = (
            "Run the UNITARES lease plane, or set UNITARES_FILE_LEASES_ENABLED=0 "
            "if you work with one agent at a time."
        )
    elif reason == "bearer_rejected":
        why = f"the lease plane at {url} rejected the bearer"
        fix = (
            "Put the lease plane's LEASE_PLANE_BEARER_TOKEN in "
            f"{_secrets_env_path()} or the environment."
        )
    elif reason == "no_bearer":
        why = f"no bearer is configured for the lease plane at {url}"
        fix = (
            f"Set LEASE_PLANE_BEARER_TOKEN in {_secrets_env_path()} or the environment."
        )
    elif reason == "insecure_transport":
        if url.startswith("unix://"):
            why = f"the Unix socket at {url} failed security validation"
            fix = (
                "Ensure the socket is a non-symlink AF_UNIX socket owned by the "
                "current user with 0600 permissions."
            )
        else:
            why = f"the configured bearer would cross unauthenticated HTTP at {url}"
            fix = (
                "Use HTTPS (recommended) or local authenticated IPC "
                "(UNITARES_LEASE_PLANE_UNIX_SOCKET), or for a loopback development "
                "lease plane set UNITARES_ALLOW_INSECURE_LOOPBACK_LEASE_HTTP=1."
            )
    elif reason == "not_a_lease_plane":
        why = f"the service at {url} does not answer as a v1 lease plane"
        fix = "Point LEASE_PLANE_BASE_URL at the UNITARES lease plane."
    else:
        why = f"the lease plane at {url} answered {reason}"
        fix = "Check the lease plane's health."
    return (
        f"File leases: OFF ({why}). Edits here are not protected against another "
        f"agent editing the same file at the same time. {fix}"
    )


def cmd_status(args: argparse.Namespace) -> int:
    status = lease_status()
    if args.format == "line":
        line = _status_line(status)
        if line:
            print(line)
    else:
        print(json.dumps(status, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=[
            "pre-edit",
            "release-edit",
            "release-batch",
            "heartbeat-session",
            "release-session",
            "status",
        ],
    )
    parser.add_argument("--workspace", default=os.getcwd())
    parser.add_argument("--host", choices=("claude", "codex", "agy"), default="claude")
    parser.add_argument(
        "--budget",
        type=float,
        default=None,
        help="Optional aggregate release-session deadline in seconds.",
    )
    parser.add_argument(
        "--format",
        choices=("json", "line"),
        default="json",
        help="status output: the JSON record, or a context line only when leases are off.",
    )
    return parser


def main(argv: list[str] | None = None, stdin_text: str | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "status":
        return cmd_status(args)
    text = sys.stdin.read() if stdin_text is None else stdin_text
    if args.command == "pre-edit":
        return cmd_pre_edit(args, text)
    if args.command == "release-edit":
        return cmd_release_edit(args, text)
    if args.command == "release-batch":
        return cmd_release_batch(args, text)
    if args.command == "heartbeat-session":
        return cmd_heartbeat_session(args, text)
    if args.command == "release-session":
        return cmd_release_session(args, text)
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
