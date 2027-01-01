#!/usr/bin/env python3
"""Local UNITARES identity sidecar.

This is a thin REST sidecar for clients that do not have lifecycle hooks. It
does not implement governance policy and does not replace the UNITARES server.
It wraps the server's `/v1/tools/call` surface with local lifecycle help:

* lazy onboard when a slot has no cached `client_session_id`
* inject `client_session_id` into attribution-relevant governance calls
* force fresh posture for bare `onboard` / `start_session` calls
* check and forward the same call: tool names and `kwargs` wrappers are
  canonicalized the way the server reads them before any check, and a call
  it cannot canonicalize is refused
* keep a bound slot's identity on tool calls: forward only a resume of the
  bound identity, refuse foreign proof and identity tools sent through
  use_tool before the upstream call, and persist only successful responses
  for the bound uuid (a binding marked `prior_process` is never used as
  proof). `POST /session/start` re-onboards a slot with a fresh identity;
  on a bound slot, or one whose protected binding is unreadable, it is
  refused unless the body carries `replace_existing: true`. That flag is an
  accident guard, not an authority boundary: every holder of the sidecar
  capability can send it, and u-run sends it on its own start call.
* stamp the slot cache after successful check-ins
* expose the local identity-contract audit
* proxy minimal JSON-RPC MCP `tools/call` requests through `/mcp/`

Phase 1 intentionally stays dependency-free: REST plus minimal JSON-RPC MCP.
A full streamable-MCP/SSE proxy can reuse the same core behavior once that
transport boundary is worth owning directly.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import signal
import socket
import socketserver
import stat
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from contextlib import ExitStack
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None  # type: ignore[assignment]

sys.path.insert(0, str(Path(__file__).resolve().parent))

from audit_identity_contract import audit_checkin_log, audit_session_caches, parse_since  # noqa: E402
from checkin import _plugin_version, submit_checkin  # noqa: E402
from governance_call_inject import (  # noqa: E402
    GATEWAY_SUFFIXES,
    INJECT_SUFFIXES,
    PROOF_FIELDS,
    SLOT_BOUND_PROOF_FIELDS,
)
from governance_tool_name import parse_mcp_tool_name  # noqa: E402
from _http_auth import authorization_safe_urlopen, read_limited_response  # noqa: E402
from _redact import sanitize_model_visible_payload  # noqa: E402
from onboard_helper import (  # noqa: E402
    CacheGenerationToken,
    DEFAULT_SERVER_URL,
    _cache_path,
    _home_cache_path,
    _peek_cache_snapshot,
    _read_cache,
    _read_cache_snapshot,
    _tool_layer_failed,
    _update_cache,
    _update_cache_transaction,
    _write_cache,
    run_onboard,
    unwrap_tool_response,
)
_DEFAULT_UPDATE_CACHE=_update_cache
from _session_cache_io import (
    _read_authority_unlocked,
    _read_transaction_current_unlocked,
    _session_cache_locks,
    _transaction_paths,
    _write_authority_unlocked,
    read_cache_generation_unlocked,
    session_cache_lock,
    write_json_dict_unlocked,
)  # noqa: E402
from _session_lookup import load_authoritative_session_for_hook  # noqa: E402
from governance_call_inject import _is_unbound_safe_read  # noqa: E402
from _slot_from_stdin import canonical_vendor_owner_id, slot_key_for_vendor_id  # noqa: E402


IDENTITY_TOOL_NAMES = {"onboard", "start_session", "identity", "bind_session"}
START_TOOL_NAMES = {"onboard", "start_session"}
CHECKIN_TOOL_NAMES = {"process_agent_update", "sync_state"}
DEFAULT_PORT = 8768
DEFAULT_TIMEOUT = 20.0
MAX_REQUEST_BYTES = 1024 * 1024
CLIENT_SOCKET_TIMEOUT = 5.0
#: Tight wall-clock bound on reading the request line and headers before
#: capability authentication succeeds.
AUTH_HEADER_DEADLINE = 1.0
#: Wall-clock bound on reading one authenticated request (line, headers, then
#: body); the per-recv socket timeout alone lets a client trickle bytes
#: indefinitely.
REQUEST_READ_DEADLINE = 10.0
#: The clock the request read deadline is measured on (replaceable in tests).
_read_clock = time.monotonic
MAX_REQUEST_WORKERS = 32


class RequestBodyError(ValueError):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


#: The upstream REST parser strips ``mcp_<server name>_`` from a tool name
#: (unitares src/services/http_request_parser.py; the server is "unitares").
UPSTREAM_NAME_PREFIX = "mcp_unitares_"
#: ``kwargs`` wrapper levels the sidecar flattens. Upstream dispatch merges a
#: ``kwargs`` object or JSON-object string over the outer arguments, inner
#: keys winning, and some handlers unwrap again (params_step.unwrapped_view
#: looks four levels deep). Deeper wrapping is refused.
MAX_KWARGS_DEPTH = 4


class ForeignSlotProofError(ValueError):
    """A call the sidecar refuses before any upstream call: proof for another
    identity, a mint into a bound slot, or a shape it cannot canonicalize."""


def canonical_tool_name(value: object) -> str:
    """The tool name the server will dispatch, which the sidecar forwards.

    Applies every name normalization the server applies (the REST
    ``mcp_unitares_`` prefix) plus the sidecar's own (surrounding space, the
    ``mcp__<server>__<tool>`` form, case; every server tool name is lower
    case). A name still carrying an ``mcp_`` prefix could be read another
    way by the server and is refused.
    """
    if not isinstance(value, str):
        raise ForeignSlotProofError("sidecar refuses a tool name that is not a string")
    stripped = value.strip()
    parsed = parse_mcp_tool_name(stripped)
    name = (parsed[1] if parsed else stripped).casefold()
    if name.startswith(UPSTREAM_NAME_PREFIX):
        name = name[len(UPSTREAM_NAME_PREFIX):]
    if not name or name.startswith("mcp_") or name != name.strip() or len(name) > 100:
        raise ForeignSlotProofError(
            f"sidecar refuses tool name {value!r}: it cannot tell which tool the server would run"
        )
    return name


def flatten_kwargs(arguments: dict[str, Any], where: str = "arguments") -> dict[str, Any]:
    """The arguments as upstream dispatch will act on them, with no ``kwargs``.

    Each ``kwargs`` level (an object or a JSON-object string) is merged over
    the outer keys, inner keys winning, as upstream unwrap_kwargs does. The
    sidecar checks and forwards this flat copy, so the server never sees a
    wrapper it could unwrap differently. Any other ``kwargs`` value, or
    wrapping deeper than MAX_KWARGS_DEPTH, is refused.
    """
    flat = {key: value for key, value in arguments.items() if key != "kwargs"}
    layer: dict[str, Any] = arguments
    for _ in range(MAX_KWARGS_DEPTH):
        if "kwargs" not in layer:
            return flat
        wrapped = layer["kwargs"]
        if isinstance(wrapped, str):
            try:
                wrapped = json.loads(wrapped)
            except (ValueError, RecursionError):
                wrapped = None
        if not isinstance(wrapped, dict):
            raise ForeignSlotProofError(
                f"sidecar refuses {where}.kwargs that is not an object or a JSON object string"
            )
        flat.update({key: value for key, value in wrapped.items() if key != "kwargs"})
        layer = wrapped
    if "kwargs" in layer:
        raise ForeignSlotProofError(
            f"sidecar refuses {where}.kwargs nested more than {MAX_KWARGS_DEPTH} deep"
        )
    return flat


def canonicalize_call(name: object, arguments: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """The exact (name, arguments) the sidecar checks and then forwards.

    For use_tool the target name and its arguments are canonicalized the
    same way, since the server dispatches them as a call of their own. The
    server refuses use_tool invoking itself, so only one gateway layer
    exists and a nested one is refused here.
    """
    name = canonical_tool_name(name)
    arguments = flatten_kwargs(arguments)
    if name in GATEWAY_SUFFIXES:
        if arguments.get("tool_name") is not None:
            arguments["tool_name"] = canonical_tool_name(arguments["tool_name"])
        if arguments.get("tool_name") in GATEWAY_SUFFIXES:
            raise ForeignSlotProofError("sidecar refuses use_tool invoking use_tool")
        nested = arguments.get("arguments")
        if nested is not None:
            if not isinstance(nested, dict):
                raise ForeignSlotProofError(
                    "sidecar refuses use_tool arguments that are not an object: arguments"
                )
            arguments["arguments"] = flatten_kwargs(nested, "arguments.arguments")
    return name, arguments


def _send_503_and_close(server: Any, request: Any) -> None:
    try:
        try:
            request.sendall(
                b"HTTP/1.1 503 Service Unavailable\r\n"
                b"Connection: close\r\nContent-Length: 0\r\n\r\n"
            )
            request.shutdown(socket.SHUT_WR)
            # Drain any immediately buffered request bytes without blocking so
            # closing the socket on Linux does not emit ECONNRESET and discard
            # the 503 response from the peer's receive buffer.
            request.setblocking(False)
            drained = 0
            try:
                while drained < 65_536:
                    chunk = request.recv(min(4096, 65_536 - drained))
                    if not chunk:
                        break
                    drained += len(chunk)
            except (BlockingIOError, OSError):
                pass
        except OSError:
            pass
    finally:
        server.shutdown_request(request)


class BoundedThreadingHTTPServer(ThreadingHTTPServer):
    """Threaded loopback server with bounded worker and pre-auth admission caps."""

    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 64

    def __init__(
        self,
        *args: Any,
        max_workers: int = MAX_REQUEST_WORKERS,
        max_preauth: int | None = None,
        **kwargs: Any,
    ) -> None:
        workers = max(1, max_workers)
        preauth = (
            min(8, max(1, workers // 4))
            if max_preauth is None
            else min(workers, max(1, max_preauth))
        )
        self.max_workers = workers
        self.max_preauth = preauth
        self._request_slots = threading.BoundedSemaphore(workers)
        self._preauth_slots = threading.BoundedSemaphore(preauth)
        self._preauth_lock = threading.Lock()
        self._preauth_requests: set[int] = set()
        super().__init__(*args, **kwargs)

    def release_preauth_slot(self, request: Any) -> bool:
        """Release the pre-auth admission slot for ``request`` at most once."""
        req_id = id(request)
        with self._preauth_lock:
            if req_id not in self._preauth_requests:
                return False
            self._preauth_requests.remove(req_id)
        self._preauth_slots.release()
        return True

    def process_request(self, request: Any, client_address: Any) -> None:
        if not self._request_slots.acquire(blocking=False):
            _send_503_and_close(self, request)
            return
        if not self._preauth_slots.acquire(blocking=False):
            self._request_slots.release()
            _send_503_and_close(self, request)
            return
        with self._preauth_lock:
            self._preauth_requests.add(id(request))
        try:
            super().process_request(request, client_address)
        except Exception:
            self.release_preauth_slot(request)
            self._request_slots.release()
            raise

    def process_request_thread(self, request: Any, client_address: Any) -> None:
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.release_preauth_slot(request)
            self._request_slots.release()


_UMASK_LOCK = threading.Lock()


def _current_effective_uid() -> int | None:
    geteuid = getattr(os, "geteuid", getattr(os, "getuid", None))
    return geteuid() if callable(geteuid) else None


def _validate_safe_ancestry(existing_ancestor: Path, expected_uid: int | None) -> Path:
    """Verify both unresolved and resolved ancestor chains are safe, returning resolved path.

    Walks the unresolved ancestor chain first so an attacker-writable directory
    or non-root user symlink sitting before an intermediate symlink cannot be
    bypassed by ``.resolve()``. Only root-owned system symlinks (e.g. macOS
    ``/var -> private/var``, ``/tmp -> private/tmp``) are tolerated in the
    unresolved chain; every non-root symlink is refused immediately. Then
    validates every resolved ancestor up to ``/`` for safe ownership (``0`` or
    ``expected_uid``) and no group/world write bits without the sticky bit.
    """
    for ancestor in (existing_ancestor, *existing_ancestor.parents):
        info = os.lstat(ancestor)
        if stat.S_ISLNK(info.st_mode):
            if os.name != "nt" and info.st_uid == 0:
                continue
            raise ValueError(f"Unix socket ancestor must not be a symlink: {ancestor}")
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Unix socket ancestor is not a directory: {ancestor}")
        if os.name != "nt":
            if (info.st_mode & 0o022) and not (info.st_mode & stat.S_ISVTX):
                raise PermissionError(
                    "Unix socket ancestor directory is group- or world-writable "
                    f"without sticky bit: {ancestor}"
                )
            if expected_uid is not None and info.st_uid not in (0, expected_uid):
                raise PermissionError(
                    f"Unix socket ancestor directory is owned by another user: {ancestor}"
                )

    resolved = existing_ancestor.resolve()
    for ancestor in (resolved, *resolved.parents):
        info = os.lstat(ancestor)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Unix socket ancestor is not a real directory: {ancestor}")
        if os.name != "nt":
            if (info.st_mode & 0o022) and not (info.st_mode & stat.S_ISVTX):
                raise PermissionError(
                    "Unix socket ancestor directory is group- or world-writable "
                    f"without sticky bit: {ancestor}"
                )
            if expected_uid is not None and info.st_uid not in (0, expected_uid):
                raise PermissionError(
                    f"Unix socket ancestor directory is owned by another user: {ancestor}"
                )
    return resolved


def _prepare_unix_socket_parent(raw_path: str) -> Path:
    """Validate and prepare the owner-only parent directory for a Unix socket.

    Requires an absolute path without ``..`` segments and safe unresolved +
    resolved ancestor chains. Missing parent directories are created with
    ``0o700`` permissions under the resolved safe ancestor; pre-existing parent
    directories are never silently ``chmod``ed and must already be real
    non-symlink directories owned by the current effective UID with no group
    or world permission bits. Returns ``resolved_parent / socket_name`` so
    locking, binding, lstat, and unlink all operate on one canonical path.
    """
    if not hasattr(socket, "AF_UNIX") or not hasattr(socketserver, "UnixStreamServer"):
        raise OSError("Unix domain sockets are not supported on this platform")
    cleaned = raw_path.strip()
    if not cleaned or "\x00" in cleaned:
        raise ValueError("Unix socket path must be a non-empty path without NUL bytes")
    expanded = os.path.expanduser(cleaned)
    if not os.path.isabs(expanded):
        raise ValueError(f"Unix socket path must be absolute: {raw_path!r}")
    sock_path = Path(expanded)
    if not sock_path.name or ".." in sock_path.parts:
        raise ValueError("Unix socket path must name a socket file without '..' segments")

    parent = sock_path.parent
    expected_uid = _current_effective_uid()
    try:
        parent_info = os.lstat(parent)
    except FileNotFoundError:
        missing_names: list[str] = []
        cursor = parent
        while True:
            try:
                os.lstat(cursor)
                break
            except FileNotFoundError:
                missing_names.append(cursor.name)
                if cursor.parent == cursor:
                    break
                cursor = cursor.parent
        resolved_base = _validate_safe_ancestry(cursor, expected_uid)
        open_flags = (
            os.O_RDONLY
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_DIRECTORY", 0)
        )
        current = resolved_base
        for name in reversed(missing_names):
            current = current / name
            os.mkdir(current, 0o700)
            if os.name != "nt":
                fd = os.open(current, open_flags)
                try:
                    os.fchmod(fd, 0o700)
                finally:
                    os.close(fd)
        resolved_parent = current
        parent_info = os.lstat(resolved_parent)
    else:
        if stat.S_ISLNK(parent_info.st_mode):
            raise ValueError(f"Unix socket parent directory must not be a symlink: {parent}")
        if not stat.S_ISDIR(parent_info.st_mode):
            raise ValueError(f"Unix socket parent is not a directory: {parent}")
        resolved_parent = _validate_safe_ancestry(parent, expected_uid)
        parent_info = os.lstat(resolved_parent)

    if stat.S_ISLNK(parent_info.st_mode):
        raise ValueError(f"Unix socket parent directory must not be a symlink: {resolved_parent}")
    if not stat.S_ISDIR(parent_info.st_mode):
        raise ValueError(f"Unix socket parent is not a directory: {resolved_parent}")
    if os.name != "nt" and expected_uid is not None and parent_info.st_uid != expected_uid:
        raise PermissionError(
            f"Unix socket parent directory must be owned by current user: {resolved_parent}"
        )
    if os.name != "nt" and (parent_info.st_mode & 0o077):
        raise PermissionError(
            "Unix socket parent directory must already have 0700 (owner-only) "
            f"permissions, got {oct(stat.S_IMODE(parent_info.st_mode))}: {resolved_parent}"
        )
    return resolved_parent / sock_path.name


def _acquire_unix_socket_lock(sock_path: Path) -> tuple[int, Path, tuple[int, int]]:
    """Acquire an exclusive lifetime flock serializing probe/unlink/bind/listen."""
    lock_path = sock_path.parent / f".{sock_path.name}.lock"
    expected_uid = _current_effective_uid()
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    for _attempt in range(5):
        fd = os.open(lock_path, flags, 0o600)
        try:
            fd_info = os.fstat(fd)
            if not stat.S_ISREG(fd_info.st_mode):
                raise ValueError(f"Unix socket lock path is not a regular file: {lock_path}")
            if os.name != "nt" and expected_uid is not None and fd_info.st_uid != expected_uid:
                raise PermissionError(f"Unix socket lock file is owned by another user: {lock_path}")
            if fcntl is not None:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError as exc:
                    raise OSError(f"Unix socket is already in use: {sock_path}") from exc
            try:
                path_info = os.lstat(lock_path)
            except FileNotFoundError:
                os.close(fd)
                continue
            if (path_info.st_dev, path_info.st_ino) != (fd_info.st_dev, fd_info.st_ino):
                os.close(fd)
                continue
            return fd, lock_path, (fd_info.st_dev, fd_info.st_ino)
        except BaseException:
            os.close(fd)
            raise
    raise OSError(f"could not acquire lock for Unix socket: {sock_path}")


def _prepare_unix_socket_target(sock_path: Path) -> None:
    """Validate and remove any stale socket at ``sock_path`` while holding lock."""
    expected_uid = _current_effective_uid()
    try:
        target_info = os.lstat(sock_path)
    except FileNotFoundError:
        return
    if stat.S_ISLNK(target_info.st_mode):
        raise ValueError(f"refusing to bind Unix socket at symlink path: {sock_path}")
    if not stat.S_ISSOCK(target_info.st_mode):
        raise ValueError(f"refusing to replace non-socket path with Unix socket: {sock_path}")
    if os.name != "nt" and expected_uid is not None and target_info.st_uid != expected_uid:
        raise PermissionError(f"refusing to replace Unix socket owned by another user: {sock_path}")

    # Refuse to steal a socket that currently has an active listener.
    probe = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        probe.settimeout(0.1)
        probe.connect(str(sock_path))
    except ConnectionRefusedError:
        os.unlink(sock_path)
    except FileNotFoundError:
        pass
    except OSError as exc:
        raise OSError(f"cannot verify existing Unix socket {sock_path}: {exc}") from exc
    else:
        raise OSError(f"Unix socket is already in use: {sock_path}")
    finally:
        probe.close()


if hasattr(socketserver, "UnixStreamServer"):

    class BoundedThreadingUnixHTTPServer(
        socketserver.ThreadingMixIn, socketserver.UnixStreamServer
    ):
        """Threaded AF_UNIX HTTP server with owner-only socket and worker cap."""

        daemon_threads = True
        request_queue_size = 64

        def __init__(
            self,
            socket_path: str | Path,
            RequestHandlerClass: Any,
            *,
            max_workers: int = MAX_REQUEST_WORKERS,
            bind_and_activate: bool = True,
        ) -> None:
            workers = max(1, max_workers)
            self.max_workers = workers
            self._request_slots = threading.BoundedSemaphore(workers)
            self._socket_path = _prepare_unix_socket_parent(str(socket_path))
            self._bound_inode: tuple[int, int] | None = None
            self._lock_fd: int | None = None
            self._lock_path: Path | None = None
            self._lock_inode: tuple[int, int] | None = None
            self._lock_fd, self._lock_path, self._lock_inode = _acquire_unix_socket_lock(
                self._socket_path
            )
            try:
                _prepare_unix_socket_target(self._socket_path)
                super().__init__(
                    str(self._socket_path),
                    RequestHandlerClass,
                    bind_and_activate=bind_and_activate,
                )
            except BaseException:
                self._release_lock()
                raise

        def _release_lock(self) -> None:
            lock_fd, self._lock_fd = self._lock_fd, None
            lock_path, self._lock_path = self._lock_path, None
            lock_inode, self._lock_inode = self._lock_inode, None
            if lock_path is not None and lock_inode is not None:
                try:
                    info = os.lstat(lock_path)
                    if (info.st_dev, info.st_ino) == lock_inode:
                        os.unlink(lock_path)
                except OSError:
                    pass
            if lock_fd is not None:
                try:
                    os.close(lock_fd)
                except OSError:
                    pass

        def server_bind(self) -> None:
            # Restrict umask across bind() so the AF_UNIX inode is created
            # with 0600 permissions immediately, avoiding any path-following chmod.
            with _UMASK_LOCK:
                old_umask = os.umask(0o177)
                try:
                    super().server_bind()
                finally:
                    os.umask(old_umask)
            info = os.lstat(self._socket_path)
            expected_uid = _current_effective_uid()
            if (
                stat.S_ISLNK(info.st_mode)
                or not stat.S_ISSOCK(info.st_mode)
                or (os.name != "nt" and expected_uid is not None and info.st_uid != expected_uid)
                or (os.name != "nt" and (info.st_mode & 0o077))
            ):
                raise PermissionError(
                    f"bound Unix socket failed owner-only verification: {self._socket_path}"
                )
            self._bound_inode = (info.st_dev, info.st_ino)
            self.server_name = "localhost"
            self.server_port = 0

        def process_request(self, request: Any, client_address: Any) -> None:
            if not self._request_slots.acquire(blocking=False):
                _send_503_and_close(self, request)
                return
            try:
                super().process_request(request, client_address)
            except Exception:
                self._request_slots.release()
                raise

        def process_request_thread(self, request: Any, client_address: Any) -> None:
            try:
                super().process_request_thread(request, client_address)
            finally:
                self._request_slots.release()

        def server_close(self) -> None:
            try:
                super().server_close()
            finally:
                bound_inode = self._bound_inode
                self._bound_inode = None
                if bound_inode is not None:
                    try:
                        info = os.lstat(self._socket_path)
                        if (info.st_dev, info.st_ino) == bound_inode:
                            os.unlink(self._socket_path)
                    except OSError:
                        pass
                self._release_lock()

else:  # pragma: no cover

    class BoundedThreadingUnixHTTPServer:  # type: ignore[no-redef]
        def __init__(self, *_args: Any, **_kwargs: Any) -> None:
            raise OSError("Unix domain sockets are not supported on this platform")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _workspace_hash(workspace: Path) -> str:
    return hashlib.md5(str(workspace).encode("utf-8")).hexdigest()[:8]


def _json_response(
    handler: BaseHTTPRequestHandler,
    status: int,
    payload: Any,
    *,
    sanitize: bool = True,
    keep_alive: bool = False,
) -> None:
    visible = sanitize_model_visible_payload(payload) if sanitize else payload
    body = (json.dumps(visible, indent=2, sort_keys=True) + "\n").encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    if keep_alive:
        handler.send_header("Connection", "keep-alive")
    handler.end_headers()
    handler.wfile.write(body)


def _read_request_body(handler: BaseHTTPRequestHandler) -> bytes:
    raw_len = handler.headers.get("Content-Length")
    if raw_len is None:
        raise RequestBodyError(411, "Content-Length required")
    try:
        length = int(raw_len)
    except ValueError:
        raise RequestBodyError(400, "invalid Content-Length") from None
    if length < 0:
        raise RequestBodyError(400, "invalid Content-Length")
    if length > MAX_REQUEST_BYTES:
        raise RequestBodyError(413, "request body too large")
    try:
        raw = handler.rfile.read(length) if length else b""
    except (TimeoutError, socket.timeout):
        raise RequestBodyError(408, "request body timed out") from None
    if len(raw) != length:
        raise RequestBodyError(400, "incomplete request body")
    return raw


def _decode_request_json(raw: bytes) -> Any:
    if not raw:
        return {}
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RequestBodyError(400, "request body must be valid UTF-8 JSON") from None
    return data


def _handler_base_url(handler: BaseHTTPRequestHandler) -> str:
    forwarded_proto = handler.headers.get("X-Forwarded-Proto", "")
    scheme = (forwarded_proto.split(",")[0].strip() if forwarded_proto else "") or "http"
    forwarded_host = handler.headers.get("X-Forwarded-Host", "")
    host = (forwarded_host.split(",")[0].strip() if forwarded_host else "") or handler.headers.get("Host")
    if not host:
        address = handler.server.server_address
        if isinstance(address, tuple) and len(address) >= 2:
            host = f"{address[0]}:{address[1]}"
        else:
            host = "localhost"
    return f"{scheme}://{host}".rstrip("/")


def _post_json(url: str, payload: dict[str, Any], timeout: float, token: str | None) -> tuple[dict[str, Any], int, str | None]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    started = time.monotonic()
    try:
        with authorization_safe_urlopen(req, timeout=timeout) as resp:
            raw = read_limited_response(resp).decode("utf-8")
    except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as exc:
        return {}, int((time.monotonic() - started) * 1000), str(getattr(exc, "reason", exc))
    try:
        data = json.loads(raw)
    except Exception as exc:
        return {}, int((time.monotonic() - started) * 1000), f"invalid json: {exc}"
    return data if isinstance(data, dict) else {}, int((time.monotonic() - started) * 1000), None


def _post_json_any(
    url: str,
    payload: Any,
    timeout: float,
    token: str | None,
) -> tuple[Any, int, int, str | None]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    started = time.monotonic()
    try:
        with authorization_safe_urlopen(req, timeout=timeout) as resp:
            raw = read_limited_response(resp).decode("utf-8")
            status = int(resp.status)
    except urllib.error.HTTPError as exc:
        raw = read_limited_response(exc).decode("utf-8", errors="replace")
        status = int(exc.code)
    except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as exc:
        return None, 502, int((time.monotonic() - started) * 1000), str(getattr(exc, "reason", exc))
    try:
        data = json.loads(raw) if raw else {}
    except Exception as exc:
        return None, status, int((time.monotonic() - started) * 1000), f"invalid json: {exc}"
    return data, status, int((time.monotonic() - started) * 1000), None


class IdentitySidecar:
    def __init__(
        self,
        *,
        server_url: str,
        workspace: Path,
        agent_name: str,
        model_type: str,
        default_slot: str,
        timeout: float = DEFAULT_TIMEOUT,
        auth_token: str | None = None,
        capability_token: str | None = None,
        startup_secret: str | None = None,
        log_path: Path | None = None,
        audit_log_tail: int | None = 200,
    ) -> None:
        self.server_url = server_url.rstrip("/")
        self.workspace = workspace
        self.agent_name = agent_name
        self.model_type = model_type
        self.default_slot = default_slot
        self.timeout = timeout
        self.auth_token = auth_token
        self.capability_token = capability_token or secrets.token_urlsafe(32)
        self.startup_secret = startup_secret
        self.log_path = (
            log_path
            or Path(os.environ.get("UNITARES_CHECKIN_LOG", "~/.unitares/checkins.log")).expanduser()
        )
        self.audit_log_tail = audit_log_tail

    def slot_from(self, body: dict[str, Any], headers: Any) -> str:
        # The capability is minted for exactly one server-assigned slot.
        # Caller-controlled headers and JSON can no longer select another
        # session cache or borrow its governance authority.
        del body, headers
        return self.default_slot or f"sidecar-{_workspace_hash(self.workspace)}"

    def authorized(self, headers: Any) -> bool:
        raw = str(headers.get("Authorization") or "") if headers else ""
        prefix = "Bearer "
        if not raw.startswith(prefix):
            return False
        supplied = raw[len(prefix) :]
        return bool(supplied) and hmac.compare_digest(supplied, self.capability_token)

    def startup_proof(self, challenge: str) -> str | None:
        if not self.startup_secret:
            return None
        return hmac.new(
            self.startup_secret.encode("utf-8"),
            challenge.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _cache_slot_and_owner(self, slot: str) -> tuple[str, str]:
        return (
            slot_key_for_vendor_id(slot, sanitize=False) or slot,
            canonical_vendor_owner_id(slot) or slot,
        )

    def read_session(self, slot: str) -> dict[str, Any]:
        payload_str = json.dumps({"session_id": slot})
        return load_authoritative_session_for_hook(
            self.workspace,
            payload_str,
            allow_exact_legacy_slot=True,
        )

    def _slot_record_collides(
        self, raw_slot: str, cache_slot: str, host_sid: str, record: dict[str, Any]
    ) -> bool:
        if not record:
            return False
        ex_hsid, ex_slot = (
            str(record.get("host_session_id") or "").strip(),
            str(record.get("slot") or "").strip(),
        )
        safe_slot = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in cache_slot)[
            :64
        ]
        return bool(
            (ex_hsid and host_sid and ex_hsid != host_sid)
            or (ex_slot and ex_slot not in {raw_slot, cache_slot, safe_slot})
        )

    def _session_is_idle(self, cache_slot: str, session: dict[str, Any]) -> bool:
        if not session or session.get("prior_process") is True:
            return False
        u, c = (
            str(session.get("uuid") or "").strip(),
            str(session.get("client_session_id") or "").strip(),
        )
        if not (cache_slot and u and c):
            return False
        try:
            from binding_activity import is_idle

            return bool(is_idle(_cache_path(Path.home(), cache_slot), cache_slot, u, c))
        except Exception:
            return False

    def _session_is_inherited_or_idle(self, cache_slot: str, session: dict[str, Any]) -> bool:
        return bool(
            session.get("prior_process") is True or self._session_is_idle(cache_slot, session)
        )

    @staticmethod
    def _response_conflicts_binding(val: Any, exp_uuid: str, exp_csid: str, depth: int = 0) -> bool:
        if depth > 12:
            return True
        if isinstance(val, list):
            return any(
                IdentitySidecar._response_conflicts_binding(it, exp_uuid, exp_csid, depth + 1)
                for it in val
            )
        if isinstance(val, str):
            s = val.strip()
            if (s[:1], s[-1:]) in {("{", "}"), ("[", "]")}:
                try:
                    return IdentitySidecar._response_conflicts_binding(
                        json.loads(s), exp_uuid, exp_csid, depth + 1
                    )
                except Exception:
                    return False
            return False
        if not isinstance(val, dict):
            return False
        if (
            any(val.get(k) is True for k in ("isError", "is_error", "refused"))
            or "Err" in val
            or any(val.get(k) is False for k in ("bound", "rebound"))
            or val.get("unbound_reason")
            or val.get("credentials_withheld")
        ):
            return True
        bid = val.get("bound_identity") if isinstance(val.get("bound_identity"), dict) else {}
        srf = val.get("surface_context") if isinstance(val.get("surface_context"), dict) else {}
        if exp_uuid and any(
            isinstance(u, str) and u.strip() and u.strip() != exp_uuid
            for d in (val, bid, srf)
            for u in (d.get("agent_uuid"), d.get("uuid"))
        ):
            return True
        if exp_csid and any(
            isinstance(c, str) and c.strip() and c.strip() != exp_csid
            for d in (val, bid, srf)
            for c in (d.get("client_session_id"),)
        ):
            return True
        return any(
            k in val
            and IdentitySidecar._response_conflicts_binding(val[k], exp_uuid, exp_csid, depth + 1)
            for k in ("structuredContent", "result", "content", "text", "raw_governance", "Ok")
        )

    def _verified_active_binding(
        self, slot: str, sent_csid: str = "", exp_uuid: str = "", *, allow_idle: bool = False
    ) -> tuple[str, str, CacheGenerationToken]:
        cache_slot, host_sid = self._cache_slot_and_owner(slot)
        snap, gen = _peek_cache_snapshot(self.workspace, cache_slot)
        auth = self.read_session(slot)
        ac, au = (
            str(auth.get("client_session_id") or "").strip(),
            str(auth.get("uuid") or "").strip(),
        )
        bad = (
            snap.get("prior_process") is True
            if allow_idle
            else self._session_is_inherited_or_idle(cache_slot, snap)
        )
        if (
            not auth
            or self._slot_record_collides(slot, cache_slot, host_sid, snap)
            or bad
            or not ac
            or not au
            or str(snap.get("client_session_id") or "").strip() != ac
            or str(snap.get("uuid") or "").strip() != au
            or (sent_csid and sent_csid != ac)
            or (exp_uuid and exp_uuid != au)
        ):
            raise ForeignSlotProofError("sidecar session binding invalidated before forwarding")
        return ac, au, gen

    @staticmethod
    def _effective_forwarded_csid(name: str, arguments: dict[str, Any]) -> str:
        if name in GATEWAY_SUFFIXES:
            raw_nested = arguments.get("arguments")
            if raw_nested is not None and not isinstance(raw_nested, dict):
                return ""
            if isinstance(raw_nested, dict) and "client_session_id" in raw_nested:
                inner_c = raw_nested.get("client_session_id")
                return inner_c.strip() if isinstance(inner_c, str) else ""
        outer_c = arguments.get("client_session_id")
        return outer_c.strip() if isinstance(outer_c, str) else ""

    def _verify_post_prepare_binding(
        self, slot: str, name: str, arguments: dict[str, Any], lifecycle: dict[str, Any]
    ) -> CacheGenerationToken | None:
        prep_u, prep_c = lifecycle.pop("_prep_bind", ("", ""))
        idle_resume, idle_exp = (
            bool(lifecycle.pop("_idle_resume", False)),
            bool(lifecycle.pop("_idle_explicit_proof", False)),
        )
        matched_top_proof = bool(lifecycle.pop("_matched_top_proof", False))
        cache_slot, host_sid = self._cache_slot_and_owner(slot)
        if name in IDENTITY_TOOL_NAMES:
            snap_id, gen_id = _read_cache_snapshot(self.workspace, cache_slot)
            auth_id = self.read_session(slot)
            if prep_u:
                bad_id = (
                    snap_id.get("prior_process") is True
                    if idle_resume
                    else self._session_is_inherited_or_idle(cache_slot, snap_id)
                )
                if (
                    not snap_id
                    or not auth_id
                    or self._slot_record_collides(slot, cache_slot, host_sid, snap_id)
                    or bad_id
                    or str(snap_id.get("uuid") or "").strip() != prep_u
                    or str(auth_id.get("uuid") or "").strip() != prep_u
                    or (
                        prep_c
                        and (
                            str(snap_id.get("client_session_id") or "").strip() != prep_c
                            or str(auth_id.get("client_session_id") or "").strip() != prep_c
                        )
                    )
                ):
                    raise ForeignSlotProofError("sidecar slot binding changed after preparation")
            elif (
                snap_id
                or auth_id
                or _cache_path(Path.home(), cache_slot).exists()
                or _cache_path(Path.home(), cache_slot).is_symlink()
            ):
                raise ForeignSlotProofError(
                    "sidecar slot became bound or invalid after preparation"
                )
            return gen_id
        if name not in INJECT_SUFFIXES:
            return None
        nested = (
            arguments.get("arguments")
            if name in GATEWAY_SUFFIXES and isinstance(arguments.get("arguments"), dict)
            else {}
        )
        sent_csid = self._effective_forwarded_csid(name, arguments)
        ens_status = str((lifecycle.get("ensure_session") or {}).get("status") or "")
        target_tool = (
            str(arguments.get("tool_name") or "").strip() if name in GATEWAY_SUFFIXES else name
        )
        if not sent_csid and not (
            matched_top_proof
            and bool(prep_u)
            and not idle_exp
            and ens_status in {"cached", "ok", "onboarded"}
        ):
            if not _is_unbound_safe_read(
                target_tool, nested if name in GATEWAY_SUFFIXES else arguments
            ):
                if ens_status in {"cache_lock_timeout", "onboard_in_progress"}:
                    raise TimeoutError(ens_status)
                raise ForeignSlotProofError(
                    f"sidecar refuses proofless {target_tool or name} call while slot binding is unavailable ({ens_status or 'unbound'})"
                )
            if not (name in CHECKIN_TOOL_NAMES and ens_status in {"cached", "ok", "onboarded"}):
                return None
        return self._verified_active_binding(
            slot, sent_csid, prep_u, allow_idle=idle_exp and bool(sent_csid)
        )[2]

    def write_session(self, slot: str, payload: dict[str, Any]) -> None:
        slot, hsid = self._cache_slot_and_owner(slot)
        clean = {k: v for k, v in payload.items() if k != "continuity_token"}
        clean.setdefault("schema_version", 2)
        clean["slot"] = slot
        clean.setdefault("host_session_id", hsid)
        clean["updated_at"] = _now_iso()
        _write_cache(self.workspace, clean, slot)

    def stamp_session(
        self,
        slot: str,
        *,
        expected_generation: CacheGenerationToken | None = None,
        arguments: dict[str, Any] | None = None,
        response: Any = None,
    ) -> None:
        raw_slot = slot
        slot, hsid = self._cache_slot_and_owner(slot)
        arg_d = arguments if isinstance(arguments, dict) else {}
        rsp_d = response if isinstance(response, dict) else {}
        arg_c = (
            self._effective_forwarded_csid("use_tool", arg_d)
            if "tool_name" in arg_d and "arguments" in arg_d
            else self._effective_forwarded_csid("sync_state", arg_d)
        )
        exp_u = str(
            arg_d.get("agent_uuid")
            or arg_d.get("uuid")
            or rsp_d.get("uuid")
            or rsp_d.get("agent_uuid")
            or ""
        ).strip()
        exp_c = str(arg_c or rsp_d.get("client_session_id") or "").strip()
        stamped_rep: dict[str, Any] | None = None
        did_commit = False

        def stamp(session: dict[str, Any]) -> dict[str, Any] | None:
            nonlocal stamped_rep
            if (
                not session
                or session.get("prior_process") is True
                or self._slot_record_collides(raw_slot, slot, hsid, session)
            ):
                return None
            cur_u = str(session.get("uuid") or "").strip()
            cur_c = str(session.get("client_session_id") or "").strip()
            if self._session_is_idle(slot, session) and not (arg_c and cur_c and arg_c == cur_c):
                return None
            if (
                not (cur_u or cur_c)
                or (exp_u and cur_u and exp_u != cur_u)
                or (exp_c and cur_c and exp_c != cur_c)
            ):
                return None
            if response is not None and self._response_conflicts_binding(response, cur_u, cur_c):
                return None
            session.pop("continuity_token", None)
            session.setdefault("schema_version", 2)
            session.setdefault("host_session_id", hsid)
            session["last_checkin_ts"] = int(time.time())
            session["updated_at"] = _now_iso()
            stamped_rep = session
            return session

        if expected_generation is not None and _update_cache is _DEFAULT_UPDATE_CACHE:
            eg, eag = (
                expected_generation
                if isinstance(expected_generation, tuple)
                else (expected_generation, None)
            )
            p_s, h_s, auth_p, hip = _transaction_paths(
                _cache_path(self.workspace, slot), _home_cache_path(slot)
            )
            hc_p = p_s if hip else h_s
            with _session_cache_locks(p_s, h_s, authority_path=auth_p) as (l_hm, _):
                cur_s = _read_transaction_current_unlocked(
                    p_s, authority_path=auth_p, home_is_primary=hip
                )
                ag_c = (
                    int(_read_authority_unlocked(auth_p, hc_p).get("generation") or 0)
                    if (auth_p and hc_p)
                    else None
                )
                gen_ok = read_cache_generation_unlocked(p_s) == eg and (
                    eag is None or (auth_p is not None and ag_c == eag)
                )
                if gen_ok and (rep := stamp(dict(cur_s))) is not None:
                    if not hip and auth_p and hc_p and ag_c is not None:
                        _write_authority_unlocked(auth_p, generation=ag_c, mirror_valid=False)
                    write_json_dict_unlocked(p_s, rep)
                    mw = hip
                    did_commit = True
                    if l_hm is not None:
                        try:
                            write_json_dict_unlocked(l_hm, rep)
                            mw = True
                        except Exception:
                            try:
                                l_hm.unlink(missing_ok=True)
                            except OSError:
                                pass
                    if auth_p and hc_p and ag_c is not None and mw:
                        _write_authority_unlocked(auth_p, generation=ag_c, mirror_valid=True)
        else:
            _update_cache(self.workspace, stamp, slot)
            did_commit = stamped_rep is not None
        if did_commit and stamped_rep is not None:
            try:
                from binding_activity import touch as _touch_ba

                tu, tc = (
                    str(stamped_rep.get("uuid") or "").strip(),
                    str(stamped_rep.get("client_session_id") or "").strip(),
                )
                if slot and tu and tc:
                    _touch_ba(slot, tu, tc)
            except Exception:
                pass

    def ensure_session(self, slot: str) -> dict[str, Any]:
        raw_slot, (slot, hsid) = slot, self._cache_slot_and_owner(slot)
        # The HTTP server is threaded. A distinct stable lock prevents two
        # processes or threads from both minting an upstream identity for the
        # same empty slot while leaving ordinary cache/clear transactions free.
        onboard_claim = _cache_path(self.workspace, slot).with_name(
            f"{_cache_path(self.workspace, slot).name}.onboard"
        )
        with ExitStack() as stack:
            try:
                stack.enter_context(session_cache_lock(onboard_claim))
            except TimeoutError:
                return {
                    "status": "onboard_in_progress",
                    "error": "another sidecar request is onboarding this slot",
                }
            session = self.read_session(raw_slot)
            if self._session_is_inherited_or_idle(slot, session):
                # The binding belongs to an earlier process (a resume marked
                # it inherited). It is no proof for this process's calls.
                return {
                    "status": "inherited_binding",
                    "error": (
                        "protected HOME session binding belongs to a prior "
                        "process; clear it explicitly before onboarding a replacement"
                    ),
                    **({"idle": True} if session.get("prior_process") is not True else {}),
                }
            sid = session.get("client_session_id")
            if isinstance(sid, str) and sid.strip():
                # The workspace cache is a compatibility mirror only.  A
                # protected HOME binding remains authoritative and repairs
                # a missing or attacker-modified workspace copy.
                workspace_session = _read_cache(self.workspace, slot)
                if workspace_session != session:
                    try:
                        _write_cache(self.workspace, session, slot)
                    except TimeoutError:
                        return {
                            "status": "cache_lock_timeout",
                            "error": "session cache lock timed out while repairing workspace mirror",
                        }
                return {
                    "status": "cached",
                    "uuid": session.get("uuid", ""),
                    "client_session_id": sid.strip(),
                    "session": session,
                }
            protected_path = _cache_path(Path.home(), slot)
            if protected_path.exists() or protected_path.is_symlink():
                return {
                    "status": "invalid_protected_binding",
                    "error": (
                        "protected HOME session binding is invalid; "
                        "clear it explicitly before onboarding a replacement"
                    ),
                }
            result = run_onboard(
                server_url=self.server_url,
                agent_name=self.agent_name,
                model_type=self.model_type,
                workspace=self.workspace,
                slot=slot,
                raw_host_session_id=raw_slot,
                force_new=False,
                auth_token=self.auth_token,
                timeout=self.timeout,
            )
            if result.get("status") != "ok":
                return result

            # run_onboard writes the cache; add schema/stamp fields for the
            # sidecar contract without persisting the transient
            # continuity_token. Keep this post-onboard stamp inside
            # onboard_claim so a concurrent ensure_session caller cannot
            # observe the un-stamped cache or the transient
            # mirror_valid=False window during _update_cache.
            def stamp_schema(session: dict[str, Any]) -> dict[str, Any] | None:
                if not session:
                    return None
                session.setdefault("schema_version", 2)
                session["slot"] = slot
                session.setdefault("host_session_id", hsid)
                session["updated_at"] = _now_iso()
                return session

            try:
                result["session"] = _update_cache(self.workspace, stamp_schema, slot)
            except TimeoutError:
                return {
                    "status": "cache_lock_timeout",
                    "error": "session cache lock timed out after onboarding",
                }
            current_sid = str(result["session"].get("client_session_id") or "").strip()
            if not current_sid or current_sid != str(result.get("client_session_id") or "").strip():
                return {
                    "status": "onboard_superseded",
                    "error": "session cache changed after onboarding; newer local state preserved",
                }
            return result

    def update_cache_from_identity_response(
        self,
        slot: str,
        parsed: dict[str, Any],
        *,
        expected_generation: CacheGenerationToken | None = None,
        arguments: dict[str, Any] | None = None,
        tool_name: str = "",
    ) -> str:
        """Persist an identity response for this slot, or say why not.

        Owner rule: a slot that already names an identity keeps it. Only a
        response for that same uuid (a resume refreshing its session id) is
        merged; the sidecar has no lineage support, so any other uuid is
        refused whatever the caller declared. Failed responses, responses
        without a uuid and declared subagent mints are never persisted.
        """
        if not isinstance(parsed, dict):
            return "no_identity"
        raw_slot = slot
        slot, hsid = self._cache_slot_and_owner(slot)
        if (
            "Err" in parsed
            or parsed.get("isError") is True
            or parsed.get("is_error") is True
            or parsed.get("success") is False
            or (parsed.get("error") not in (None, False, ""))
        ):
            return "refused_failed_response"
        env_c: list[dict[str, Any]] = [parsed]
        if "result" in parsed:
            res_d = parsed.get("result")
            if not isinstance(res_d, dict):
                return "refused_malformed_identity"
            env_c.append(res_d)
        else:
            res_d = parsed
        if (
            "Err" in res_d
            or res_d.get("isError") is True
            or res_d.get("is_error") is True
            or res_d.get("success") is False
            or (res_d.get("error") not in (None, False, ""))
        ):
            return "refused_failed_response"
        for _ in range(2):
            if (
                isinstance(res_d, dict)
                and "Ok" in res_d
                and "Err" not in res_d
                and "success" not in res_d
                and isinstance(res_d.get("Ok"), dict)
            ):
                res_d = res_d["Ok"]
                env_c.append(res_d)
                if (
                    "Err" in res_d
                    or res_d.get("isError") is True
                    or res_d.get("is_error") is True
                    or res_d.get("success") is False
                    or (res_d.get("error") not in (None, False, ""))
                ):
                    return "refused_failed_response"
            else:
                break
        has_sc = "structuredContent" in res_d and res_d.get("structuredContent") is not None
        has_cnt = "content" in res_d and res_d.get("content") is not None
        has_direct = any(
            (
                k in res_d
                for k in (
                    "uuid",
                    "agent_uuid",
                    "client_session_id",
                    "bound_identity",
                    "raw_governance",
                )
            )
        )
        if has_sc or has_cnt:
            cands = []
            if has_sc:
                if not isinstance(res_d["structuredContent"], dict):
                    return "refused_malformed_identity"
                cands.append(res_d["structuredContent"])
            if has_cnt:
                cnt_v = res_d["content"]
                if not isinstance(cnt_v, list):
                    if not (has_direct and isinstance(cnt_v, str)):
                        return "refused_malformed_identity"
                else:
                    for it_c in cnt_v:
                        if not isinstance(it_c, dict):
                            return "refused_malformed_identity"
                        if it_c.get("isError") is True or it_c.get("is_error") is True:
                            return "refused_failed_response"
                        tx_c = it_c.get("text")
                        if isinstance(tx_c, str) and tx_c.strip():
                            st_c = tx_c.strip()
                            if not (st_c.startswith("{") and st_c.endswith("}")):
                                if "{" in st_c or (not cands and not has_direct):
                                    return (
                                        "refused_malformed_identity"
                                        if ("{" in st_c or cands)
                                        else "refused_failed_response"
                                    )
                                continue
                            try:
                                dc_c = json.loads(st_c)
                            except (json.JSONDecodeError, TypeError):
                                return "refused_malformed_identity"
                            if not isinstance(dc_c, dict):
                                return "refused_malformed_identity"
                            cands.append(dc_c)
            if not cands:
                if has_direct:
                    cands = [
                        {
                            k: v
                            for k, v in res_d.items()
                            if k not in ("content", "structuredContent")
                        }
                    ]
                else:
                    return "no_identity"
        else:
            cands = [res_d]
        flat_c = []
        top_c = []
        layers_c = []
        chk_layers_c = []
        cand_full_c = []
        cand_groups = []
        env_top_c = []
        for ed in env_c:
            if ed not in cands:
                erg = ed.get("raw_governance")
                if erg is not None and (not isinstance(erg, dict)):
                    return "refused_malformed_identity"
                ecn = erg if isinstance(erg, dict) else {}
                eb1, eb2, es1, es2 = (
                    ed.get("bound_identity"),
                    ecn.get("bound_identity"),
                    ed.get("surface_context"),
                    ecn.get("surface_context"),
                )
                if any(x is not None and not isinstance(x, dict) for x in (eb1, eb2, es1, es2)):
                    return "refused_malformed_identity"
                flat_c.extend((ed, ecn))
                env_top_c.extend((ed, ecn))
                elr = (
                    ed,
                    ecn,
                    eb1 if isinstance(eb1, dict) else {},
                    eb2 if isinstance(eb2, dict) else {},
                )
                layers_c.extend(elr)
                chk_layers_c.extend(
                    (
                        *elr,
                        es1 if isinstance(es1, dict) else {},
                        es2 if isinstance(es2, dict) else {},
                    )
                )
        for cd in cands:
            rg_c = cd.get("raw_governance")
            if rg_c is not None and (not isinstance(rg_c, dict)):
                return "refused_malformed_identity"
            cn_c = rg_c if isinstance(rg_c, dict) else {}
            b1, b2, s1, s2 = (
                cd.get("bound_identity"),
                cn_c.get("bound_identity"),
                cd.get("surface_context"),
                cn_c.get("surface_context"),
            )
            if any(x is not None and not isinstance(x, dict) for x in (b1, b2, s1, s2)):
                return "refused_malformed_identity"
            b1d, b2d = (b1 if isinstance(b1, dict) else {}, b2 if isinstance(b2, dict) else {})
            flat_c.extend((cd, cn_c))
            top_c.extend((cd, cn_c))
            cand_full_c.extend((cd, cn_c, b1d, b2d))
            layers_c.extend((cd, cn_c, b1d, b2d))
            chk_layers_c.extend(
                (
                    cd,
                    cn_c,
                    b1d,
                    b2d,
                    s1 if isinstance(s1, dict) else {},
                    s2 if isinstance(s2, dict) else {},
                )
            )
            cand_groups.append(((cd, cn_c), (cd, cn_c, b1d, b2d)))
        for resp_d in flat_c:
            surf_d = (
                resp_d.get("surface_context")
                if isinstance(resp_d.get("surface_context"), dict)
                else {}
            )
            st_l = str(resp_d.get("status") or "").strip().lower()
            id_l = str(resp_d.get("identity_status") or "").strip().lower()
            sm_l = (
                str(resp_d["state_summary"].get("status") or "").strip().lower()
                if isinstance(resp_d.get("state_summary"), dict)
                else ""
            )
            if (
                "Err" in resp_d
                or resp_d.get("success") is False
                or resp_d.get("bound") is False
                or resp_d.get("isError") is True
                or resp_d.get("is_error") is True
                or resp_d.get("refused") is True
                or resp_d.get("resume_failed") is True
                or resp_d.get("rebound") is False
            ):
                return "refused_failed_response"
            if (
                bool(resp_d.get("rebind_refused"))
                or bool(resp_d.get("credentials_withheld"))
                or bool(resp_d.get("archived"))
                or bool(resp_d.get("unbound_reason"))
                or resp_d.get("cancelled") is True
                or resp_d.get("canceled") is True
                or resp_d.get("timed_out") is True
                or bool(str(surf_d.get("resume_rejected_reason") or "").strip())
            ):
                return "refused_failed_response"
            _fail_st = {
                "error",
                "failed",
                "refused",
                "rebind_refused",
                "duplicate_mint_refused",
                "rejected",
                "cancelled",
                "canceled",
                "timed_out",
                "timeout",
                "aborted",
                "denied",
            }
            if (
                resp_d.get("error") not in (None, False, "")
                or bool(str(resp_d.get("error_code") or "").strip())
                or id_l in {"unbound", "archived", "cancelled", "canceled", "failed", "error"}
                or st_l in _fail_st
                or sm_l in _fail_st
                or st_l.endswith("unbound")
                or sm_l.endswith("unbound")
            ):
                return "refused_failed_response"
        for src_d in chk_layers_c:
            for id_k in ("uuid", "agent_uuid", "client_session_id", "session_key"):
                if id_k in src_d and src_d[id_k] is not None and (not isinstance(src_d[id_k], str)):
                    return "refused_malformed_identity"
        all_u = [
            v.strip()
            for d_l in chk_layers_c
            for v in (d_l.get("uuid"), d_l.get("agent_uuid"))
            if isinstance(v, str) and v.strip()
        ]
        if len(set(all_u)) > 1:
            return "refused_malformed_identity"
        all_c = [
            v.strip()
            for d_l in chk_layers_c
            for v in (d_l.get("client_session_id"),)
            if isinstance(v, str) and v.strip()
        ]
        if len(set(all_c)) > 1:
            return "refused_malformed_identity"
        assur_list = [
            d_a
            for rd_a in flat_c
            for d_a in (
                rd_a.get("identity_assurance"),
                (
                    rd_a.get("identity_context")
                    if isinstance(rd_a.get("identity_context"), dict)
                    else {}
                ).get("identity_assurance"),
            )
            if isinstance(d_a, dict)
        ]
        weak_assur = any(
            (
                d_a.get("caller_proven") is False
                or str(d_a.get("proof_origin") or "").strip().lower() == "server_inferred"
                or str(d_a.get("tier") or "").strip().lower() == "weak"
                for d_a in assur_list
            )
        )
        any_new = any(
            (
                d.get("is_new") is True
                or str(d.get("identity_status") or "").strip().lower() == "created"
                for d in flat_c
            )
        )
        any_res = any(
            (
                d.get("is_new") is False
                or d.get("resumed") is True
                or str(d.get("identity_status") or "").strip().lower() == "resumed"
                for d in flat_c
            )
        )
        explicit_res = any(
            (
                d.get("resumed") is True
                or str(d.get("identity_status") or "").strip().lower() == "resumed"
                for d in flat_c
            )
        )
        resumed_false = any((d.get("resumed") is False for d in flat_c))
        if (any_new and any_res) or (explicit_res and resumed_false):
            return "refused_malformed_identity"
        creates_new = bool(any_new and (not any_res))
        any_bound_true = any((d.get("bound") is True for d in flat_c))
        is_bound_ok = bool(
            not weak_assur and any_bound_true and (not tool_name or tool_name == "bind_session")
        )
        eff_layers = cand_full_c if is_bound_ok else top_c
        rep_u_sets = {
            tuple(
                sorted(
                    {
                        v.strip()
                        for d_l in (g_full if is_bound_ok else g_top)
                        for v in (d_l.get("uuid"), d_l.get("agent_uuid"))
                        if isinstance(v, str) and v.strip()
                    }
                )
            )
            for (g_top, g_full) in cand_groups
        }
        rep_c_sets = {
            tuple(
                sorted(
                    {
                        v.strip()
                        for d_l in (g_full if is_bound_ok else g_top)
                        for v in (d_l.get("client_session_id"),)
                        if isinstance(v, str) and v.strip()
                    }
                )
            )
            for (g_top, g_full) in cand_groups
        }
        if len(rep_u_sets) > 1 or len(rep_c_sets) > 1:
            return "refused_malformed_identity"
        parsed = {}
        for cd in reversed(cands):
            parsed.update(cd)
        canonical = (
            parsed.get("raw_governance") if isinstance(parsed.get("raw_governance"), dict) else {}
        )
        u_cands = [
            v.strip()
            for d_l in eff_layers
            for v in (d_l.get("uuid"), d_l.get("agent_uuid"))
            if isinstance(v, str) and v.strip()
        ]
        c_cands = [
            v.strip()
            for d_l in eff_layers
            for v in (d_l.get("client_session_id"),)
            if isinstance(v, str) and v.strip()
        ]
        uuid = u_cands[0] if u_cands else ""
        sid = c_cands[0] if c_cands else ""
        env_u = [
            v.strip()
            for d_l in env_top_c
            for v in (d_l.get("uuid"), d_l.get("agent_uuid"))
            if isinstance(v, str) and v.strip()
        ]
        env_cs = [
            v.strip()
            for d_l in env_top_c
            for v in (d_l.get("client_session_id"),)
            if isinstance(v, str) and v.strip()
        ]
        if (env_u and not uuid) or (env_cs and not sid):
            return "refused_malformed_identity"
        if not uuid and not sid:
            return "refused_weak_assurance" if (weak_assur and (all_u or all_c)) else "no_identity"
        if not uuid:
            return "refused_no_uuid"

        def _id_truthy(v_fl: Any) -> bool:
            return (
                v_fl
                if isinstance(v_fl, bool)
                else (
                    v_fl != 0
                    if isinstance(v_fl, (int, float))
                    else (
                        v_fl.strip().lower() in {"1", "true", "yes", "on"}
                        if isinstance(v_fl, str)
                        else False
                    )
                )
            )

        raw_req_csid = (
            (arguments or {}).get("client_session_id") if isinstance(arguments, dict) else None
        )
        if raw_req_csid not in ("", None) and (not isinstance(raw_req_csid, str)):
            return "refused_malformed_identity"
        req_csid = str(raw_req_csid or "").strip()
        raw_req_au = (arguments or {}).get("agent_uuid") if isinstance(arguments, dict) else None
        raw_req_uu = (arguments or {}).get("uuid") if isinstance(arguments, dict) else None
        if (raw_req_au not in ("", None) and not isinstance(raw_req_au, str)) or (
            raw_req_uu not in ("", None) and not isinstance(raw_req_uu, str)
        ):
            return "refused_malformed_identity"
        req_au_s = str(raw_req_au or "").strip()
        req_uu_s = str(raw_req_uu or "").strip()
        if req_au_s and req_uu_s and (req_au_s.lower() != req_uu_s.lower()):
            return "refused_malformed_identity"
        req_uuid = req_au_s or req_uu_s
        arg_fn = _id_truthy(arguments.get("force_new")) if isinstance(arguments, dict) else False
        if req_uuid and not (creates_new and arg_fn) and (uuid.lower() != req_uuid.lower()):
            return "refused_failed_response"
        if tool_name == "identity" and isinstance(arguments, dict):
            id_fn = arg_fn
            id_res = (
                _id_truthy(arguments.get("resume"))
                or bool(str(arguments.get("continuity_token") or "").strip())
                or bool(req_csid)
            )
            id_nm = bool(str(arguments.get("name") or "").strip())
            id_uu = bool(req_uuid)
            if not id_fn and (not id_res):
                if id_nm and (not id_uu):
                    if not creates_new:
                        return "refused_readonly_lookup"
                elif id_uu:
                    pa_ro = assur_list[0] if assur_list else {}
                    rs_ro = (
                        str(
                            parsed.get("session_resolution_source")
                            or canonical.get("session_resolution_source")
                            or pa_ro.get("session_source")
                            or ""
                        )
                        .strip()
                        .lower()
                    )
                    sp_ro = bool(
                        not weak_assur
                        and (
                            any(
                                (
                                    d_a.get("caller_proven") is True
                                    or str(d_a.get("tier") or "").strip().lower() == "strong"
                                    for d_a in assur_list
                                )
                            )
                            or parsed.get("rebound") is True
                            or canonical.get("rebound") is True
                            or rs_ro
                            in {
                                "continuity_token",
                                "explicit_client_session_id",
                                "explicit_client_session_id_scoped",
                            }
                        )
                    )
                    if resumed_false or not (creates_new or explicit_res or sp_ro):
                        return "refused_readonly_lookup"
        if resumed_false and (not creates_new):
            return "refused_failed_response"
        spawn_reason = str((arguments or {}).get("spawn_reason") or "").strip().lower()
        if spawn_reason == "subagent":
            return "refused_subagent"
        decision = "superseded"

        def merge_identity(existing: dict[str, Any]) -> dict[str, Any] | None:
            nonlocal decision
            if self._slot_record_collides(raw_slot, slot, hsid, existing):
                decision = "refused_slot_collision"
                return None
            bound_uuid = str(existing.get("uuid") or "").strip()
            if bound_uuid and bound_uuid != uuid:
                decision = "refused_owner_mismatch"
                return None
            if req_csid and sid and (sid != req_csid):
                if tool_name == "bind_session" or (
                    not tool_name
                    and (parsed.get("bound") is True or canonical.get("bound") is True)
                    and (not creates_new)
                ):
                    decision = "refused_failed_response"
                    return None
                if not creates_new:
                    prim_a = assur_list[0] if assur_list else {}
                    res_src = (
                        str(
                            parsed.get("session_resolution_source")
                            or canonical.get("session_resolution_source")
                            or prim_a.get("session_source")
                            or ""
                        )
                        .strip()
                        .lower()
                    )
                    srv_proven = bool(
                        not weak_assur
                        and (
                            any(
                                (
                                    d_a.get("caller_proven") is True
                                    or str(d_a.get("tier") or "").strip().lower() == "strong"
                                    for d_a in assur_list
                                )
                            )
                            or parsed.get("rebound") is True
                            or canonical.get("rebound") is True
                            or res_src
                            in {
                                "continuity_token",
                                "explicit_client_session_id",
                                "explicit_client_session_id_scoped",
                            }
                        )
                    )
                    u_low, c_low = (uuid.lower(), sid.lower())
                    p12 = f"agent-{u_low[:12]}" if len(u_low) >= 12 else ""
                    if not (
                        srv_proven
                        and (
                            not p12
                            or c_low == p12
                            or (c_low.startswith(p12 + "-") and len(c_low) > len(p12) + 1)
                        )
                    ):
                        decision = "refused_failed_response"
                        return None
            prev_csid = str(existing.get("client_session_id") or "").strip()
            if weak_assur and not creates_new:
                _sc_idle = False
                try:
                    from binding_activity import is_idle as _ba_idle_sc

                    _sc_idle = bool(
                        bound_uuid
                        and prev_csid
                        and _ba_idle_sc(_home_cache_path(slot), slot, bound_uuid, prev_csid)
                    )
                except Exception:
                    _sc_idle = False
                if _sc_idle or not (
                    bound_uuid
                    and prev_csid
                    and sid
                    and sid == prev_csid
                    and existing.get("prior_process") is not True
                ):
                    decision = "refused_weak_assurance"
                    return None
            eff_sid = sid or (
                req_csid if is_bound_ok and bool(bound_uuid and bound_uuid == uuid) else ""
            )
            if not eff_sid and (not prev_csid or creates_new):
                # A bind_session reply names the agent but not the session;
                # a binding without one would be unusable and block the slot.
                decision = "refused_no_session_id"
                return None
            if req_csid and (not eff_sid) and (prev_csid != req_csid):
                decision = "refused_failed_response"
                return None
            decision = "updated"
            new_csid = eff_sid or prev_csid
            now_ts = _now_iso()
            payload: dict[str, Any] = {
                "server_url": self.server_url,
                "agent_name": self.agent_name,
                "slot": slot,
                "uuid": uuid or existing.get("uuid", ""),
                "agent_id": parsed.get("agent_id")
                or parsed.get("resolved_agent_id")
                or canonical.get("agent_id")
                or canonical.get("resolved_agent_id")
                or existing.get("agent_id", ""),
                "client_session_id": new_csid,
                "session_resolution_source": parsed.get("session_resolution_source")
                or canonical.get("session_resolution_source")
                or existing.get("session_resolution_source", ""),
                "display_name": parsed.get("display_name")
                or canonical.get("display_name")
                or existing.get("display_name", ""),
                "schema_version": 2,
                "updated_at": now_ts,
            }
            # Same identity, so who minted it, which host session owns it, and
            # its bind timestamps stay (rotating client_session_id stamps bound_at).
            for key in (
                "onboard_origin",
                "onboard_origin_basis",
                "prior_process",
                "host_session_id",
            ):
                if key in existing:
                    payload[key] = existing[key]
            if not creates_new and "last_checkin_ts" in existing:
                payload["last_checkin_ts"] = existing["last_checkin_ts"]
            payload.setdefault("host_session_id", hsid)
            if new_csid and prev_csid and (new_csid != prev_csid):
                payload["bound_at"] = now_ts
                payload["cache_bound_at"] = now_ts
            else:
                for key in ("bound_at", "cache_bound_at"):
                    if key in existing:
                        payload[key] = existing[key]
                if new_csid and (not prev_csid) and ("bound_at" not in payload):
                    payload["bound_at"] = now_ts
                    payload.setdefault("cache_bound_at", now_ts)
            return payload

        _authoritative, committed = _update_cache_transaction(
            self.workspace,
            merge_identity,
            slot,
            expected_generation=expected_generation,
        )
        if decision == "updated" and not committed:
            return "superseded"
        if (
            decision == "updated"
            and committed
            and isinstance(_authoritative, dict)
            and _authoritative.get("prior_process") is not True
        ):
            try:
                from binding_activity import touch as _touch_ba_id

                _au = str(_authoritative.get("uuid") or "").strip()
                _ac = str(_authoritative.get("client_session_id") or "").strip()
                if slot and _au and _ac:
                    _touch_ba_id(slot, _au, _ac)
            except Exception:
                pass
        return decision

    def refuse_identity_call_over_bound_slot(
        self,
        key: str,
        arguments: dict[str, Any],
        slot: str,
        lifecycle: dict[str, Any] | None = None,
    ) -> None:
        """Refuse, before any upstream call, an identity call that would
        bind or mint another identity into a slot that already names one.

        ``arguments`` are the flattened arguments the sidecar forwards. On a
        bound slot every proof given must name the bound identity, and an
        onboard, start_session or identity call must have the one shape
        known not to mint: a resume of the bound identity. That is
        force_new absent or false, resume absent or true, no
        parent_agent_id or spawn_reason, and the bound client_session_id
        (or, for identity, the bound agent_uuid, which the server resolves
        by uuid and never mints for). An accepted resume is forwarded with
        resume=true and force_new=false set explicitly, so the server's
        per-tool defaults cannot turn it into a mint. Anything else is
        refused. Unlike the
        pre-governance-call hook, declared lineage does not exempt a mint:
        the sidecar has no lineage support, so the owner rule would never
        cache the new identity and the caller never sees its session id. A
        declared subagent mint is refused even into an empty slot for the
        same reason. A binding marked prior_process belongs to an earlier
        process and a protected binding the sidecar cannot read is not
        empty; both refuse every identity call until the slot is cleared.
        The response owner rule stays the authority; this keeps the call
        from reaching the server under the sidecar's credential and minting
        an identity nobody can use.
        """
        if str(arguments.get("spawn_reason") or "").strip().lower() == "subagent":
            raise ForeignSlotProofError(
                "sidecar refuses spawn_reason=subagent: its slot never holds a "
                "subagent identity, so the new session would be unusable. Run the "
                "subagent through its own sidecar slot."
            )
        c_slot, _ = self._cache_slot_and_owner(slot)
        binding = self.read_session(slot)
        if not binding:
            protected_path = _cache_path(Path.home(), c_slot)
            if protected_path.exists() or protected_path.is_symlink():
                raise ForeignSlotProofError(
                    "sidecar slot's protected HOME session binding is invalid; "
                    "clear it explicitly before binding an identity"
                )
        bound_uuid = str(binding.get("uuid") or "").strip()
        if not bound_uuid:
            return
        if lifecycle is not None:
            lifecycle["_prep_bind"] = (
                bound_uuid,
                str(binding.get("client_session_id") or "").strip(),
            )
        switch_hint = (
            "To switch identity, clear the slot (session_cache.py clear) or "
            "run a separate sidecar on another slot."
        )
        if binding.get("prior_process") is True:
            raise ForeignSlotProofError(
                f"sidecar slot binding {bound_uuid} belongs to a prior process "
                "and is no proof for this one. " + switch_hint
            )
        is_idle_slot = self._session_is_idle(c_slot, binding)

        def provided(field: str) -> bool:
            value = arguments.get(field)
            return value is not None and not (isinstance(value, str) and not value.strip())

        mismatched = []
        for field in (*SLOT_BOUND_PROOF_FIELDS, "agent_uuid"):
            if not provided(field):
                continue
            value = arguments.get(field)
            expected = bound_uuid if field == "agent_uuid" else binding.get(field)
            if (
                not isinstance(value, str)
                or not isinstance(expected, str)
                or value != expected.strip()
            ):
                mismatched.append(field)
        agent_id = arguments.get("agent_id")
        # bind_session resolves the agent from client_session_id, checked
        # above, and the server compares agent_id against every alias of that
        # agent. Elsewhere agent_id is identity proof; it may name the bound
        # identity by its label or by its uuid.
        pinned_by_session = key == "bind_session" and provided("client_session_id")
        if provided("agent_id") and not pinned_by_session:
            accepted = {bound_uuid, str(binding.get("agent_id") or "").strip()} - {""}
            if not isinstance(agent_id, str) or agent_id not in accepted:
                mismatched.append("agent_id")
        if mismatched:
            raise ForeignSlotProofError(
                "sidecar identity proof does not match its configured slot binding: "
                + ", ".join(sorted(mismatched))
            )
        if key == "bind_session":
            if is_idle_slot and not provided("client_session_id"):
                raise ForeignSlotProofError(
                    f"sidecar slot binding {bound_uuid} is idle past the session lifetime; "
                    "pass the bound client_session_id to resume it. " + switch_hint
                )
            if is_idle_slot and lifecycle is not None:
                lifecycle["_idle_resume"] = True
            # bind_session never mints; without client_session_id the server
            # refuses it.
            return
        if "force_new" in arguments and arguments["force_new"] is not False:
            reason = "force_new"
        elif "resume" in arguments and arguments["resume"] is not True:
            reason = "resume other than true"
        elif arguments.get("parent_agent_id") is not None:
            reason = "a declared parent_agent_id"
        elif arguments.get("spawn_reason") is not None:
            reason = "a declared spawn_reason"
        elif not (
            provided("client_session_id")
            or (not is_idle_slot and key == "identity" and provided("agent_uuid"))
        ):
            reason = f"a {key} call without the bound client_session_id"
        else:
            # Forward the flags that were checked: the server's own defaults
            # differ by tool (identity defaults resume to false and can then
            # mint), so an omitted flag is never left for it to decide.
            arguments["resume"] = True
            arguments["force_new"] = False
            if is_idle_slot and lifecycle is not None:
                lifecycle["_idle_resume"] = True
            return
        raise ForeignSlotProofError(
            f"sidecar slot is already bound to agent_uuid {bound_uuid}; only a "
            f"resume of that identity is forwarded, and {reason} could make the "
            "server mint another one the sidecar cannot hold. " + switch_hint
        )

    def refuse_session_start_over_bound_slot(self, slot: str) -> str | None:
        """Say why ``POST /session/start`` must not re-onboard ``slot``, or None.

        The route mints a fresh identity and replaces the slot's binding. A
        slot whose protected binding names a uuid, or whose protected binding
        exists but cannot be read, is refused unless the caller sends
        ``replace_existing: true``. This is an accident guard, not an
        authority boundary: any holder of the sidecar capability may send
        the flag.
        """
        c_slot, _ = self._cache_slot_and_owner(slot)
        binding = self.read_session(slot)
        if not binding:
            protected_path = _cache_path(Path.home(), c_slot)
            try:
                present = protected_path.exists() or protected_path.is_symlink()
            except OSError:
                # The binding cannot even be looked at: treat it as present
                # and unreadable rather than as an empty slot.
                present = True
            if present:
                return (
                    "sidecar slot's protected HOME session binding is invalid; "
                    "clear it explicitly, or send replace_existing: true to "
                    "replace it with a new identity"
                )
            return None
        bound_uuid = str(binding.get("uuid") or "").strip()
        if not bound_uuid:
            return None
        return (
            f"sidecar slot is already bound to agent_uuid {bound_uuid}; "
            "/session/start would replace it with a new identity. Send "
            "replace_existing: true to replace it deliberately, clear the slot "
            "(session_cache.py clear), or use another slot."
        )

    def prepare_tool_arguments(
        self,
        *,
        name: object,
        arguments: dict[str, Any],
        slot: str,
        onboard: bool = True,
    ) -> tuple[str, dict[str, Any], dict[str, Any]]:
        """Return the canonical (name, arguments) to forward, and lifecycle
        notes. Every check runs on exactly what is forwarded.

        With ``onboard=False`` only the checks that need no session run, and
        nothing is written: a batch runs them on every call before any call
        may lazy-onboard the slot."""
        key, arguments = canonicalize_call(name, arguments)
        lifecycle: dict[str, Any] = {"slot": slot, "session_proof_injected": False}

        if key in IDENTITY_TOOL_NAMES:
            if key in START_TOOL_NAMES:
                arguments.setdefault("force_new", True)
                arguments.setdefault("name", self.agent_name)
                arguments.setdefault("model_type", self.model_type)
            self.refuse_identity_call_over_bound_slot(key, arguments, slot, lifecycle)
        elif key in INJECT_SUFFIXES:
            gateway = key in GATEWAY_SUFFIXES
            target = arguments.get("tool_name") if gateway else None
            if target in IDENTITY_TOOL_NAMES:
                # The gateway would carry it upstream under the sidecar's
                # credential while its reply is processed as a use_tool
                # result, so neither owner rule would apply.
                raise ForeignSlotProofError(
                    f"sidecar refuses {target} through use_tool: call it directly "
                    "so the slot owner rule applies"
                )
            if not onboard:
                return key, arguments, lifecycle
            ensured = self.ensure_session(slot)
            lifecycle["ensure_session"] = {k: v for k, v in ensured.items() if k != "session"}
            if ensured.get("status") == "invalid_protected_binding":
                raise ForeignSlotProofError(
                    "sidecar slot's protected HOME session binding is invalid; "
                    "clear it explicitly (session_cache.py clear) or send "
                    "POST /session/start with replace_existing: true"
                )
            sid = ensured.get("client_session_id")
            authority = ensured.get("session")
            idle_explicit_ok = False
            if not isinstance(authority, dict):
                idle_sess = (
                    self.read_session(slot)
                    if ensured.get("status") == "inherited_binding" and ensured.get("idle") is True
                    else {}
                )
                idle_explicit_ok = bool(idle_sess and idle_sess.get("prior_process") is not True)
                authority = idle_sess if idle_explicit_ok else ensured
            lifecycle["_prep_bind"] = (
                str(authority.get("uuid") or "").strip(),
                str(sid or "").strip(),
            )
            # Top level: every proof field. Inside use_tool layers only the
            # slot-bound proofs, as the PreToolUse hook does: agent_id and
            # agent_uuid there commonly name the agent a tool should look up.
            proof_sources = [("", arguments, PROOF_FIELDS)]
            raw_nested_gw = arguments.get("arguments") if gateway else None
            if gateway and raw_nested_gw is not None and not isinstance(raw_nested_gw, dict):
                raise ForeignSlotProofError(
                    "sidecar refuses use_tool call with non-object nested arguments"
                )
            nested = raw_nested_gw if isinstance(raw_nested_gw, dict) else None
            if isinstance(nested, dict):
                proof_sources.append(("arguments.", nested, SLOT_BOUND_PROOF_FIELDS))
            if (
                gateway
                and isinstance(nested, dict)
                and "client_session_id" in nested
                and (
                    nested.get("client_session_id") is None
                    or (
                        isinstance(nested.get("client_session_id"), str)
                        and not nested["client_session_id"].strip()
                    )
                )
            ):
                if isinstance(arguments.get("client_session_id"), str) and arguments[
                    "client_session_id"
                ].strip():
                    raise ForeignSlotProofError(
                        "sidecar refuses use_tool call whose empty nested client_session_id shadows outer client_session_id"
                    )
                gw_inner_target = str(arguments.get("tool_name") or "").strip()
                if not _is_unbound_safe_read(gw_inner_target, nested):
                    raise ForeignSlotProofError(
                        "sidecar refuses use_tool call with empty nested client_session_id"
                    )
            provided = [
                (prefix, field, value)
                for prefix, source, fields in proof_sources
                for field in fields
                if (value := source.get(field)) is not None
                and (not isinstance(value, str) or value.strip())
            ]
            mismatched = [
                f"{prefix}{field}"
                for prefix, field, value in provided
                if not isinstance(value, str)
                or not isinstance(authority.get(field), str)
                or value != str(authority.get(field)).strip()
            ]
            if mismatched:
                raise ForeignSlotProofError(
                    "sidecar proof does not match its configured slot binding: "
                    + ", ".join(sorted(mismatched))
                )
            if idle_explicit_ok:
                eff_idle_csid = self._effective_forwarded_csid(key, arguments)
                if eff_idle_csid:
                    lifecycle["_idle_explicit_proof"] = True
                    lifecycle["_prep_bind"] = (
                        str(authority.get("uuid") or "").strip(),
                        str(authority.get("client_session_id") or "").strip(),
                    )
                elif provided:
                    raise ForeignSlotProofError(
                        "sidecar slot binding is idle; pass client_session_id explicitly or resume it"
                    )
                else:
                    lifecycle["_prep_bind"] = ("", "")
            top_level_provided = any(not prefix for prefix, _field, _value in provided)
            if top_level_provided and not idle_explicit_ok and isinstance(sid, str) and sid.strip():
                lifecycle["_matched_top_proof"] = True
            if isinstance(sid, str) and sid.strip() and not top_level_provided:
                arguments["client_session_id"] = sid.strip()
                lifecycle["session_proof_injected"] = True
        return key, arguments, lifecycle

    def process_tool_response(
        self,
        *,
        name: str,
        slot: str,
        raw: Any,
        identity_generation: Any = ...,
        arguments: dict[str, Any] | None = None,
    ) -> str | None:
        eg = None if identity_generation is ... else identity_generation
        if not isinstance(raw, dict):
            return None
        decision = None
        if name in IDENTITY_TOOL_NAMES:
            try:
                decision = self.update_cache_from_identity_response(
                    slot,
                    raw,
                    expected_generation=eg,
                    arguments=arguments,
                    tool_name=name,
                )
            except TimeoutError:
                decision = "cache_lock_timeout"
        if name in CHECKIN_TOOL_NAMES and identity_generation is not None:
            if arguments and arguments.get("receipt_only") is True:
                return decision
            unwrapped = unwrap_tool_response(raw)
            res_chk = raw.get("result") if isinstance(raw.get("result"), dict) else {}
            ok_chk_layers: list[dict[str, Any]] = []
            cur_chk_src = res_chk if res_chk else raw
            for _ in range(2):
                if isinstance(cur_chk_src, dict) and isinstance(cur_chk_src.get("Ok"), dict):
                    cur_chk_src = cur_chk_src["Ok"]
                    ok_chk_layers.append(cur_chk_src)
                else:
                    break
            st_chk = (
                str(unwrapped.get("status") or "").strip().lower()
                if isinstance(unwrapped, dict)
                else ""
            )
            if (
                isinstance(unwrapped, dict)
                and unwrapped
                and unwrapped.get("success") is not False
                and st_chk
                not in {
                    "cancelled",
                    "canceled",
                    "failed",
                    "error",
                    "refused",
                    "denied",
                    "timeout",
                    "timed_out",
                }
                and not _tool_layer_failed(raw)
                and not _tool_layer_failed(res_chk)
                and not any(_tool_layer_failed(od) for od in ok_chk_layers)
                and not _tool_layer_failed(unwrapped)
                and not any(
                    layer.get("receipt_only") is True
                    for layer in (raw, res_chk, *ok_chk_layers, unwrapped)
                )
                and (
                    unwrapped.get("success") is True
                    or any(k in unwrapped for k in ("verdict", "metrics", "coherence", "guidance"))
                    or st_chk in {"ok", "proceed", "guide", "pause", "recorded"}
                )
            ):
                try:
                    self.stamp_session(
                        slot, expected_generation=eg, arguments=arguments, response=raw
                    )
                except TimeoutError:
                    decision = decision or "cache_lock_timeout"
        elif name in INJECT_SUFFIXES and identity_generation not in (None, ...):
            unwrapped = unwrap_tool_response(raw)
            res_d = raw.get("result") if isinstance(raw.get("result"), dict) else {}
            ok_layers: list[dict[str, Any]] = []
            cur_ok_src = res_d if res_d else raw
            for _ in range(2):
                if isinstance(cur_ok_src, dict) and isinstance(cur_ok_src.get("Ok"), dict):
                    cur_ok_src = cur_ok_src["Ok"]
                    ok_layers.append(cur_ok_src)
                else:
                    break
            st_unw = str(unwrapped.get("status") or "").strip().lower() if isinstance(unwrapped, dict) else ""
            affirmatively_ok = bool(
                isinstance(unwrapped, dict)
                and st_unw
                not in {
                    "cancelled",
                    "canceled",
                    "failed",
                    "error",
                    "refused",
                    "denied",
                    "timeout",
                    "timed_out",
                }
                and (
                    unwrapped.get("success") is True
                    or st_unw in {"ok", "proceed", "guide", "pause", "recorded", "active", "healthy", "present"}
                    or any(
                        k in unwrapped
                        for k in (
                            "verdict",
                            "metrics",
                            "coherence",
                            "guidance",
                            "results",
                            "discoveries",
                            "memory_suggestions",
                            "agents",
                            "tools",
                            "finding_id",
                            "discovery_id",
                            "note_id",
                        )
                    )
                )
            )
            if (
                affirmatively_ok
                and unwrapped.get("success") is not False
                and not _tool_layer_failed(raw)
                and not _tool_layer_failed(res_d)
                and not any(_tool_layer_failed(od) for od in ok_layers)
                and not _tool_layer_failed(unwrapped)
            ):
                try:
                    c_sl, hs_t = self._cache_slot_and_owner(slot)
                    ad_t = arguments if isinstance(arguments, dict) else {}
                    ec_t, eu_t = (
                        self._effective_forwarded_csid(name, ad_t),
                        str(ad_t.get("agent_uuid") or ad_t.get("uuid") or "").strip(),
                    )
                    sn_t, cg_t = _peek_cache_snapshot(self.workspace, c_sl)
                    cur_t = self.read_session(slot) if (eg is None or cg_t == eg) else {}
                    cu_t, cc_t = (
                        str(cur_t.get("uuid") or "").strip(),
                        str(cur_t.get("client_session_id") or "").strip(),
                    )
                    if (
                        cur_t
                        and cur_t.get("prior_process") is not True
                        and not self._slot_record_collides(slot, c_sl, hs_t, sn_t)
                        and c_sl
                        and cu_t
                        and cc_t
                        and (not eu_t or eu_t == cu_t)
                        and (not ec_t or ec_t == cc_t)
                        and (not self._session_is_idle(c_sl, cur_t) or ec_t == cc_t)
                        and not self._response_conflicts_binding(raw, cu_t, cc_t)
                    ):
                        from binding_activity import touch as _touch_ba

                        _touch_ba(c_sl, cu_t, cc_t)
                except Exception:
                    pass
        return decision

    def tool_call(self, body: dict[str, Any], headers: Any) -> tuple[int, dict[str, Any]]:
        name = body.get("name")
        if not isinstance(name, str) or not name.strip():
            return 400, {"success": False, "error": "missing tool name"}
        arguments = body.get("arguments")
        if arguments is None:
            arguments = {}
        if not isinstance(arguments, dict):
            return 400, {"success": False, "error": "arguments must be an object"}
        slot = self.slot_from(body, headers)
        try:
            name, arguments, lifecycle = self.prepare_tool_arguments(
                name=name,
                arguments=arguments,
                slot=slot,
            )
        except ForeignSlotProofError as exc:
            return 409, {"success": False, "error": str(exc)}
        except TimeoutError:
            return 503, {"success": False, "error": "cache_lock_timeout"}
        try:
            identity_generation = self._verify_post_prepare_binding(
                slot, name, arguments, lifecycle
            )
        except ForeignSlotProofError as exc:
            return 409, {"success": False, "error": str(exc)}
        except TimeoutError:
            return 503, {"success": False, "error": "cache_lock_timeout"}

        upstream_payload = {"name": name, "arguments": arguments}
        raw, latency_ms, error = _post_json(
            f"{self.server_url}/v1/tools/call",
            upstream_payload,
            self.timeout,
            self.auth_token,
        )
        if error:
            return 502, sanitize_model_visible_payload(
                {
                    "success": False,
                    "error": error,
                    "sidecar": lifecycle | {"upstream_latency_ms": latency_ms},
                }
            )

        cache_decision = self.process_tool_response(
            name=name,
            slot=slot,
            raw=raw,
            identity_generation=identity_generation,
            arguments=arguments,
        )
        if cache_decision is not None:
            lifecycle["identity_cache_update"] = cache_decision

        raw.setdefault("sidecar", {})
        if isinstance(raw["sidecar"], dict):
            raw["sidecar"].update(lifecycle | {"upstream_latency_ms": latency_ms})
        return 200, sanitize_model_visible_payload(raw)

    def mcp_proxy(self, body: Any, headers: Any, path: str) -> tuple[int, Any]:
        """Proxy a minimal JSON-RPC MCP request, intercepting tools/call.

        This intentionally covers JSON request/response MCP traffic. It is not
        an SSE stream implementation; callers needing full streamable transport
        should continue to use the upstream MCP endpoint directly until that
        path is explicitly implemented here.
        """
        slot = self.slot_from(body if isinstance(body, dict) else {}, headers)
        requests = body if isinstance(body, list) else [body]
        if not all(isinstance(item, dict) for item in requests):
            return 400, {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "invalid JSON-RPC request"},
            }

        # Replies are matched to calls by id, so each tools/call id must be a
        # JSON-RPC scalar no other call in the batch shares.
        call_ids = [item.get("id") for item in requests if item.get("method") == "tools/call"]
        if any(
            isinstance(call_id, bool) or not isinstance(call_id, (str, int, float, type(None)))
            for call_id in call_ids
        ) or len(call_ids) != len(set(call_ids)):
            return 409, {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32001,
                    "message": "sidecar refuses tools/call ids that are repeated or not a string or number",
                },
            }

        def prepare(
            req: dict[str, Any], onboard: bool
        ) -> tuple[str, dict[str, Any], dict[str, Any]]:
            # Every tools/call is checked and forwarded in canonical form;
            # one the sidecar cannot read is refused, never passed through.
            params = req.get("params")
            arguments = params.get("arguments") if isinstance(params, dict) else None
            if not isinstance(params, dict):
                raise ForeignSlotProofError(
                    "sidecar refuses tools/call params that are not an object"
                )
            if arguments is not None and not isinstance(arguments, dict):
                raise ForeignSlotProofError(
                    "sidecar refuses tools/call arguments that are not an object"
                )
            return self.prepare_tool_arguments(
                name=params.get("name"),
                arguments=arguments or {},
                slot=slot,
                onboard=onboard,
            )

        # Two passes: every call's session-free checks run before any call
        # may lazy-onboard the slot, so a batch refused for one call's
        # canonical form, identity or arguments mints nothing upstream.
        metadata_by_id: dict[Any, tuple[str, dict[str, Any], Any, dict[str, Any]]] = {}
        calls = [item for item in requests if item.get("method") == "tools/call"]
        prepared_calls: dict[int, tuple[str, dict[str, Any], dict[str, Any]]] = {}
        for onboard in (False, True):
            p1_keys: list[tuple[Any, str]] = []
            for item in calls:
                try:
                    name, prepared, lifecycle = prepare(item, onboard)
                except ForeignSlotProofError as exc:
                    return 409, {
                        "jsonrpc": "2.0",
                        "id": item.get("id"),
                        "error": {"code": -32001, "message": str(exc)},
                    }
                except TimeoutError:
                    return 503, {
                        "jsonrpc": "2.0",
                        "id": item.get("id"),
                        "error": {"code": -32000, "message": "cache_lock_timeout"},
                    }
                if not onboard:
                    p1_keys.append((item.get("id"), name))
                    continue
                prepared_calls[id(item)] = (name, prepared, lifecycle)
            if not onboard:
                id_cnt = sum(1 for _, k in p1_keys if k in IDENTITY_TOOL_NAMES)
                if id_cnt and (id_cnt > 1 or any(k in INJECT_SUFFIXES for _, k in p1_keys)):
                    bad_id = [
                        cid
                        for cid, k in p1_keys
                        if k in IDENTITY_TOOL_NAMES or k in INJECT_SUFFIXES
                    ][1]
                    try:
                        has_sess = bool(self.read_session(slot))
                    except TimeoutError:
                        return 503, {
                            "jsonrpc": "2.0",
                            "id": bad_id,
                            "error": {"code": -32000, "message": "cache_lock_timeout"},
                        }
                    if not has_sess:
                        return 409, {
                            "jsonrpc": "2.0",
                            "id": bad_id,
                            "error": {
                                "code": -32001,
                                "message": "sidecar refuses mixing identity and session-requiring calls on an unbound slot",
                            },
                        }
        for want_id in (True, False):
            for item in calls:
                name, prepared, lifecycle = prepared_calls[id(item)]
                if (name in IDENTITY_TOOL_NAMES) != want_id:
                    continue
                try:
                    identity_generation = self._verify_post_prepare_binding(
                        slot, name, prepared, lifecycle
                    )
                except ForeignSlotProofError as exc:
                    return 409, {
                        "jsonrpc": "2.0",
                        "id": item.get("id"),
                        "error": {"code": -32001, "message": str(exc)},
                    }
                except TimeoutError:
                    return 503, {
                        "jsonrpc": "2.0",
                        "id": item.get("id"),
                        "error": {"code": -32000, "message": "cache_lock_timeout"},
                    }
                metadata_by_id[item.get("id")] = (
                    name,
                    lifecycle,
                    identity_generation,
                    prepared,
                )
        mutated: list[dict[str, Any]] = []
        for item in requests:
            req = dict(item)
            if id(item) in prepared_calls:
                name, prepared, _lifecycle = prepared_calls[id(item)]
                req["params"] = {**req["params"], "name": name, "arguments": prepared}
            mutated.append(req)

        outbound: Any = mutated if isinstance(body, list) else mutated[0]
        upstream_path = path if path.startswith("/") else f"/{path}"
        upstream, status, _latency_ms, error = _post_json_any(
            f"{self.server_url}{upstream_path}",
            outbound,
            self.timeout,
            self.auth_token,
        )
        if error:
            first_id = requests[0].get("id") if requests and isinstance(requests[0], dict) else None
            return 502, sanitize_model_visible_payload(
                {
                    "jsonrpc": "2.0",
                    "id": first_id,
                    "error": {"code": -32000, "message": error},
                }
            )

        responses = sorted(
            upstream if isinstance(upstream, list) else [upstream],
            key=lambda r: bool(
                isinstance(r, dict)
                and (metadata_by_id.get(r.get("id")) or ("",))[0] in IDENTITY_TOOL_NAMES
            ),
        )
        if 200 <= status < 300:
            for response in responses:
                if not isinstance(response, dict):
                    continue
                if "error" in response:
                    continue
                meta = metadata_by_id.get(response.get("id"))
                if not meta:
                    continue
                name, _lifecycle, identity_generation, prepared = meta
                self.process_tool_response(
                    name=name,
                    slot=slot,
                    raw=response,
                    identity_generation=identity_generation,
                    arguments=prepared,
                )
        return status, sanitize_model_visible_payload(upstream)

    def turn_checkin(self, body: dict[str, Any], headers: Any) -> tuple[int, dict[str, Any]]:
        slot = self.slot_from(body, headers)
        try:
            ensured = self.ensure_session(slot)
        except TimeoutError:
            return 503, sanitize_model_visible_payload(
                {"success": False, "error": "cache_lock_timeout", "slot": slot}
            )
        sid = ensured.get("client_session_id")
        if not isinstance(sid, str) or not sid.strip():
            return 502, sanitize_model_visible_payload(
                {
                    "success": False,
                    "error": "sidecar could not establish client_session_id",
                    "onboard": ensured,
                }
            )
        ens_sess = ensured.get("session") if isinstance(ensured.get("session"), dict) else {}
        ens_u = str(ensured.get("uuid") or ens_sess.get("uuid") or "").strip()
        try:
            sid, uuid_s, tc_gen = self._verified_active_binding(slot, sid.strip(), ens_u)
        except ForeignSlotProofError:
            return 409, sanitize_model_visible_payload(
                {
                    "success": False,
                    "error": "sidecar session binding invalidated before check-in",
                    "slot": slot,
                }
            )
        except TimeoutError:
            return 503, sanitize_model_visible_payload(
                {
                    "success": False,
                    "error": "cache_lock_timeout",
                    "slot": slot,
                }
            )
        session = {"uuid": uuid_s}
        event = str(body.get("event") or "turn_stop")
        status = submit_checkin(
            event=event,
            response_text=str(
                body.get("response_text") or body.get("summary") or "Sidecar turn check-in"
            ),
            complexity=float(body.get("complexity", 0.3)),
            # Pass through only what the caller actually stated. Defaulting a
            # missing confidence mints a tactical prediction the caller never
            # made; None omits the field and mints nothing.
            confidence=(float(body["confidence"]) if body.get("confidence") is not None else None),
            client_session_id=sid.strip(),
            slot=slot,
            uuid=str(session.get("uuid", "")),
            server_url=self.server_url,
            plugin_version=_plugin_version(),
            epistemic_class=body.get("epistemic_class") or "agent_report",
        )
        if status == "sent" and tc_gen is not None:
            try:
                self.stamp_session(
                    slot,
                    expected_generation=tc_gen,
                    arguments={"client_session_id": sid.strip(), "uuid": uuid_s},
                )
            except TimeoutError:
                pass
        return 200 if status in {
            "sent",
            "skip_kill_switch",
        } else 502, sanitize_model_visible_payload(
            {
                "success": status in {"sent", "skip_kill_switch"},
                "status": status,
                "slot": slot,
                "session_bound": True,
                "client_session_id": sid.strip(),
                "uuid": session.get("uuid", ""),
            }
        )

    def audit(self, *, log_tail: int | None = None, since: str | None = None) -> dict[str, Any]:
        since_dt = parse_since(since)
        tail = self.audit_log_tail if log_tail is None else log_tail
        findings = audit_session_caches(self.workspace) + audit_checkin_log(
            self.log_path,
            log_tail=tail,
            since=since_dt,
        )
        return {
            "success": True,
            "workspace": str(self.workspace),
            "log": str(self.log_path),
            "log_tail": tail,
            "since": since_dt.isoformat() if since_dt else None,
            "errors": sum(1 for f in findings if f.severity == "error"),
            "warnings": sum(1 for f in findings if f.severity == "warning"),
            "findings": [f.as_dict() for f in findings],
        }

    def client_config(self, *, sidecar_url: str, slot: str) -> dict[str, Any]:
        base = sidecar_url.rstrip("/")
        slot = slot.strip() or self.default_slot
        mcp_url = f"{base}/mcp/"
        return {
            "success": True,
            "sidecar_url": base,
            "server_url": self.server_url,
            "workspace": str(self.workspace),
            "default_slot": self.default_slot,
            "slot": slot,
            "transport": {
                "mcp": {
                    "mode": "jsonrpc-http",
                    "url": mcp_url,
                    "slot_header": "X-UNITARES-Slot",
                    "intercepts": ["tools/call"],
                    "passes_through": ["tools/list", "initialize", "notifications/*"],
                },
                "rest_tool_call": f"{base}/v1/tools/call",
                "turn_checkin": f"{base}/turn/checkin",
                "turn_stop": f"{base}/turn/stop",
                "session": f"{base}/session",
                "audit": f"{base}/audit?log_tail=200",
            },
            "mcp_config": {
                "mcpServers": {
                    "unitares-governance-sidecar": {
                        "type": "url",
                        "url": mcp_url,
                        "headers": {
                            "Authorization": f"Bearer {self.capability_token}",
                            "X-UNITARES-Slot": slot,
                        },
                    }
                }
            },
            "environment": {
                "UNITARES_SIDECAR_URL": base,
                "UNITARES_SIDECAR_SLOT": slot,
                "UNITARES_SIDECAR_CAPABILITY": self.capability_token,
                "UNITARES_SERVER_URL": self.server_url,
            },
            "notes": [
                "Use this sidecar MCP URL only for clients that send JSON request/response MCP over HTTP.",
                "Clients requiring streamable HTTP or SSE should use the upstream governance MCP endpoint until sidecar support is added.",
                "The sidecar stores slot-scoped client_session_id continuity and never persists continuity_token.",
            ],
        }


def make_handler(sidecar: IdentitySidecar) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = "UNITARESIdentitySidecar/0.1"

        def setup(self) -> None:
            super().setup()
            self.connection.settimeout(CLIENT_SOCKET_TIMEOUT)
            self._read_lock = threading.Lock()
            self._read_timer: threading.Timer | None = None
            self._read_deadline_hit = False
            self._request_started = 0.0
            self._request_read_deadline = 0.0
            self._proof_kept_connection = False

        def address_string(self) -> str:
            if isinstance(self.client_address, tuple) and self.client_address:
                return str(self.client_address[0])
            return "unix"

        def _on_authenticated(self) -> None:
            """Release pre-auth admission capacity and escalate read deadline."""
            release_preauth = getattr(self.server, "release_preauth_slot", None)
            if callable(release_preauth):
                release_preauth(self.connection)
            self._request_read_deadline = self._request_started + REQUEST_READ_DEADLINE

        def _arm_read_deadline(self) -> None:
            """Arm the current request's read deadline for its remaining time."""
            self._disarm_read_deadline()

            def expire() -> None:
                with self._read_lock:
                    if self._read_timer is not timer:
                        return
                    self._read_timer = None
                    self._read_deadline_hit = True
                self.close_connection = True
                try:
                    self.connection.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

            remaining = max(0.0, self._request_read_deadline - _read_clock())
            timer = threading.Timer(remaining, expire)
            timer.daemon = True
            with self._read_lock:
                self._read_timer = timer
            timer.start()

        def _disarm_read_deadline(self) -> bool:
            """Stop the read deadline; False when it has passed.

            The watchdog can run late, so an armed deadline is also checked on
            the clock: a read that finished after it is refused and the
            connection closed, as if the watchdog had cut it.
            """
            with self._read_lock:
                timer, self._read_timer = self._read_timer, None
                if timer is not None:
                    timer.cancel()
                    if _read_clock() >= self._request_read_deadline:
                        self._read_deadline_hit = True
                hit = self._read_deadline_hit
            if hit:
                self.close_connection = True
            return not hit

        def handle_one_request(self) -> None:
            # Start with a tight pre-auth header deadline; only after capability
            # auth succeeds does the request escalate to REQUEST_READ_DEADLINE
            # (still measured from request start so headers + body share one cap).
            self._request_started = _read_clock()
            self._request_read_deadline = self._request_started + min(
                AUTH_HEADER_DEADLINE, REQUEST_READ_DEADLINE
            )
            self._arm_read_deadline()
            try:
                super().handle_one_request()
            except OSError:
                if not self._read_deadline_hit:
                    raise
                # The deadline already closed this socket; a reply cannot be sent.
                self.close_connection = True
            finally:
                self._disarm_read_deadline()

        def log_message(self, fmt: str, *args: Any) -> None:  # keep stdout clean for agents
            if os.environ.get("UNITARES_SIDECAR_ACCESS_LOG", "off").lower() in {"1", "on", "true"}:
                super().log_message(fmt, *args)

        def do_GET(self) -> None:  # noqa: N802
            if not self._disarm_read_deadline():
                return
            parsed = urllib.parse.urlparse(self.path)
            query = urllib.parse.parse_qs(parsed.query)
            path = parsed.path
            if path == "/startup-proof":
                challenge = (query.get("challenge") or [""])[0]
                proof = sidecar.startup_proof(challenge)
                if not challenge or proof is None:
                    _json_response(self, 404, {"success": False, "error": "not found"})
                    return
                # A wrapper sends its capability on the same connection that
                # proved the listener, so a process that takes the port later
                # never receives it. Keep the connection open for one more
                # request when asked, once per connection.
                keep_alive = (
                    not self._proof_kept_connection
                    and self.headers.get("Connection", "").strip().lower() == "keep-alive"
                )
                _json_response(self, 200, {"success": True, "proof": proof}, keep_alive=keep_alive)
                if keep_alive:
                    self._proof_kept_connection = True
                    self.close_connection = False
                return
            if not sidecar.authorized(self.headers):
                _json_response(self, 401, {"success": False, "error": "unauthorized"})
                return
            self._on_authenticated()
            if path == "/health":
                health_payload: dict[str, Any] = {
                    "success": True,
                    "capability_id": hashlib.sha256(
                        sidecar.capability_token.encode("utf-8")
                    ).hexdigest(),
                    "server_url": sidecar.server_url,
                    "workspace": str(sidecar.workspace),
                    "default_slot": sidecar.default_slot,
                    "client_config": f"{_handler_base_url(self)}/client-config",
                    "mcp": f"{_handler_base_url(self)}/mcp/",
                }
                if isinstance(self.server.server_address, str):
                    health_payload["unix_socket"] = self.server.server_address
                _json_response(self, 200, health_payload)
                return
            if path in {"/client-config", "/config"}:
                requested_slot = (query.get("slot") or [""])[0]
                body = {"slot": requested_slot} if requested_slot else {}
                slot = sidecar.slot_from(body, self.headers)
                _json_response(
                    self,
                    200,
                    sidecar.client_config(sidecar_url=_handler_base_url(self), slot=slot),
                    sanitize=False,
                )
                return
            if path == "/session":
                slot = sidecar.slot_from({}, self.headers)
                session = dict(sidecar.read_session(slot))
                session.pop("continuity_token", None)
                _json_response(self, 200, {"success": True, "slot": slot, "session": session})
                return
            if path == "/audit":
                raw_tail = (query.get("log_tail") or [None])[0]
                try:
                    log_tail = int(raw_tail) if raw_tail else None
                    _json_response(
                        self,
                        200,
                        sidecar.audit(
                            log_tail=log_tail,
                            since=(query.get("since") or [None])[0],
                        ),
                    )
                except ValueError as exc:
                    _json_response(self, 400, {"success": False, "error": str(exc)})
                return
            _json_response(self, 404, {"success": False, "error": "not found"})

        def do_POST(self) -> None:  # noqa: N802
            try:
                self._do_post()
            except TimeoutError:
                err_b = (
                    {
                        "jsonrpc": "2.0",
                        "id": None,
                        "error": {"code": -32000, "message": "cache_lock_timeout"},
                    }
                    if urllib.parse.urlparse(self.path).path.rstrip("/") == "/mcp"
                    else {"success": False, "error": "cache_lock_timeout"}
                )
                _json_response(self, 503, err_b)

        def _do_post(self) -> None:
            if not self._disarm_read_deadline():
                return
            if not sidecar.authorized(self.headers):
                _json_response(self, 401, {"success": False, "error": "unauthorized"})
                return
            self._on_authenticated()
            self._arm_read_deadline()
            try:
                raw = _read_request_body(self)
            except RequestBodyError as exc:
                if self._disarm_read_deadline():
                    _json_response(self, exc.status, {"success": False, "error": str(exc)})
                return
            # The deadline bounds reading the request, not handling it.
            if not self._disarm_read_deadline():
                return
            try:
                body = _decode_request_json(raw)
            except RequestBodyError as exc:
                _json_response(self, exc.status, {"success": False, "error": str(exc)})
                return
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            if path not in {"/mcp", "/mcp/"} and not isinstance(body, dict):
                _json_response(self, 400, {"success": False, "error": "JSON object required"})
                return
            if path == "/v1/tools/call":
                status, payload = sidecar.tool_call(body, self.headers)
                _json_response(self, status, payload)
                return
            if path in {"/mcp", "/mcp/"}:
                status, payload = sidecar.mcp_proxy(body, self.headers, path or "/mcp/")
                _json_response(self, status, payload)
                return
            if path in {"/turn/checkin", "/turn/stop"}:
                if path == "/turn/stop":
                    body.setdefault("event", "turn_stop")
                    body.setdefault("epistemic_class", "substrate_interpretation")
                status, payload = sidecar.turn_checkin(body, self.headers)
                _json_response(self, status, payload)
                return
            if path == "/session/start":
                slot = sidecar.slot_from(body, self.headers)
                if body.get("replace_existing") is not True:
                    refusal = sidecar.refuse_session_start_over_bound_slot(slot)
                    if refusal:
                        _json_response(
                            self, 409, {"success": False, "slot": slot, "error": refusal}
                        )
                        return
                c_slot, _ = sidecar._cache_slot_and_owner(slot)
                result = run_onboard(
                    server_url=sidecar.server_url,
                    agent_name=str(body.get("agent_name") or sidecar.agent_name),
                    model_type=str(body.get("model_type") or sidecar.model_type),
                    workspace=sidecar.workspace,
                    slot=c_slot,
                    raw_host_session_id=slot,
                    force_new=bool(body.get("ignore_lineage", False)),
                    auth_token=sidecar.auth_token,
                    timeout=sidecar.timeout,
                )
                status = 200 if result.get("status") == "ok" else 502
                _json_response(
                    self, status, {"success": status == 200, "slot": slot, "result": result}
                )
                return
            _json_response(self, 404, {"success": False, "error": "not found"})

    return Handler


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=os.environ.get("UNITARES_SIDECAR_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("UNITARES_SIDECAR_PORT", DEFAULT_PORT)))
    parser.add_argument(
        "--unix-socket",
        default=os.environ.get("UNITARES_SIDECAR_SOCKET", ""),
        help="Listen on an owner-only Unix domain socket (0600 in 0700 parent dir) instead of loopback TCP.",
    )
    parser.add_argument("--server-url", default=os.environ.get("UNITARES_SERVER_URL", DEFAULT_SERVER_URL))
    parser.add_argument("--workspace", default=os.getcwd())
    parser.add_argument("--slot", default=os.environ.get("UNITARES_SIDECAR_SLOT", ""))
    parser.add_argument("--name", default=os.environ.get("UNITARES_AGENT_NAME", ""))
    parser.add_argument("--model-type", default=os.environ.get("UNITARES_MODEL_TYPE", "sidecar"))
    parser.add_argument("--timeout", type=float, default=float(os.environ.get("UNITARES_SIDECAR_TIMEOUT", DEFAULT_TIMEOUT)))
    parser.add_argument("--audit-log-tail", type=int, default=int(os.environ.get("UNITARES_SIDECAR_AUDIT_LOG_TAIL", "200")),
                        help="default number of check-in log lines included by GET /audit")
    args = parser.parse_args(argv)

    unix_socket = args.unix_socket.strip()
    if not unix_socket:
        raw_host = args.host.strip()
        try:
            address = ipaddress.ip_address(raw_host.strip("[]"))
        except ValueError:
            if raw_host.lower() != "localhost":
                parser.error("--host must be localhost or a loopback IP address")
        else:
            if not address.is_loopback:
                parser.error("--host must be localhost or a loopback IP address")

    workspace = Path(args.workspace).expanduser().resolve()
    default_slot = args.slot.strip() or f"sidecar-{_workspace_hash(workspace)}"
    capability_token = (os.environ.get("UNITARES_SIDECAR_CAPABILITY") or "").strip()
    if not capability_token:
        parser.error("UNITARES_SIDECAR_CAPABILITY is required")
    sidecar = IdentitySidecar(
        server_url=args.server_url,
        workspace=workspace,
        agent_name=args.name.strip() or workspace.name,
        model_type=args.model_type,
        default_slot=default_slot,
        timeout=args.timeout,
        auth_token=os.environ.get("UNITARES_HTTP_API_TOKEN") or None,
        capability_token=capability_token,
        startup_secret=(
            os.environ.get("UNITARES_SIDECAR_STARTUP_SECRET") or ""
        ).strip() or None,
        audit_log_tail=args.audit_log_tail,
    )
    if unix_socket:
        try:
            httpd: Any = BoundedThreadingUnixHTTPServer(unix_socket, make_handler(sidecar))
        except (OSError, ValueError) as exc:
            parser.error(f"invalid --unix-socket: {exc}")
        startup_info: dict[str, Any] = {
            "success": True,
            "sidecar_url": f"unix://{httpd._socket_path}",
            "unix_socket": str(httpd._socket_path),
            "server_url": sidecar.server_url,
            "workspace": str(workspace),
            "default_slot": default_slot,
        }
    else:
        httpd = BoundedThreadingHTTPServer((args.host, args.port), make_handler(sidecar))
        startup_info = {
            "success": True,
            "sidecar_url": f"http://{args.host}:{args.port}",
            "server_url": sidecar.server_url,
            "workspace": str(workspace),
            "default_slot": default_slot,
        }
    print(json.dumps(startup_info), flush=True)

    previous_sigterm = None
    if hasattr(signal, "SIGTERM"):
        def _handle_sigterm(_signum: int, _frame: Any) -> None:
            raise SystemExit(0)

        previous_sigterm = signal.getsignal(signal.SIGTERM)
        signal.signal(signal.SIGTERM, _handle_sigterm)
    try:
        httpd.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        if previous_sigterm is not None and hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, previous_sigterm)
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
