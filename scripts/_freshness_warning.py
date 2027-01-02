#!/usr/bin/env python3
"""Output a freshness warning if a skill's last_verified is stale. Used by session-start hook.

Stdlib-only so hooks launched with `/usr/bin/python3 -I` (isolated mode, Python 3.9+)
do not depend on PyYAML in user site-packages.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
import sys
from typing import Dict, Optional, Tuple


def _strip_yaml_scalar(raw: str) -> str:
    """Unquote a single-line YAML scalar and drop trailing inline comments."""
    val = raw.strip()
    if not val:
        return ""
    if val[0] in ("'", '"'):
        quote = val[0]
        end = val.find(quote, 1)
        if end != -1:
            return val[1:end].strip()
        return val[1:].strip()
    # Unquoted scalar: strip `# ...` only when `#` starts the value or follows whitespace.
    for idx, ch in enumerate(val):
        if ch == "#" and (idx == 0 or val[idx - 1].isspace()):
            val = val[:idx].rstrip()
            break
    return val


def _unquote_key(raw: str) -> str:
    key = raw.strip()
    if len(key) >= 2 and key[0] == key[-1] and key[0] in ("'", '"'):
        return key[1:-1].strip()
    return key


def _extract_frontmatter_lines(content: str) -> Optional[list]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            return lines[1:idx]
    return None


def parse_freshness_fields(content: str) -> Tuple[Optional[str], Optional[str]]:
    """Return (last_verified, freshness_days) from YAML frontmatter without PyYAML.

    Supports both the current top-level keys (`last_verified`, `freshness_days`)
    and the legacy nested `metadata:` block (`unitares.last_verified`,
    `unitares.freshness_days`), matching `scripts/_check_freshness.py`.
    """
    fm_lines = _extract_frontmatter_lines(content)
    if fm_lines is None:
        return None, None

    top: Dict[str, str] = {}
    meta: Dict[str, str] = {}
    in_metadata = False
    meta_indent: Optional[int] = None
    in_block_scalar = False

    for line in fm_lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        indent = len(line) - len(line.lstrip(" \t"))
        if indent == 0:
            in_block_scalar = False
            in_metadata = False
            meta_indent = None
            if ":" not in stripped:
                continue
            raw_key, raw_val = stripped.split(":", 1)
            key = _unquote_key(raw_key)
            val_stripped = raw_val.strip()
            if key == "metadata":
                if not val_stripped or val_stripped.startswith("#"):
                    in_metadata = True
                elif val_stripped.startswith("{"):
                    try:
                        parsed_meta = json.loads(val_stripped)
                    except ValueError:
                        parsed_meta = None
                    if isinstance(parsed_meta, dict):
                        for mk in ("unitares.last_verified", "unitares.freshness_days"):
                            mv = parsed_meta.get(mk)
                            if mv is not None and str(mv).strip():
                                meta[mk] = str(mv).strip()
                continue
            if val_stripped in (">", "|", ">-", "|-", ">+", "|+"):
                in_block_scalar = True
                continue
            if key in ("last_verified", "freshness_days"):
                parsed = _strip_yaml_scalar(raw_val)
                if parsed:
                    top[key] = parsed
            continue

        if in_block_scalar or not in_metadata:
            continue

        if meta_indent is None:
            meta_indent = indent
        if indent != meta_indent:
            continue
        if ":" not in stripped:
            continue
        raw_key, raw_val = stripped.split(":", 1)
        key = _unquote_key(raw_key)
        if key in ("unitares.last_verified", "unitares.freshness_days"):
            parsed = _strip_yaml_scalar(raw_val)
            if parsed:
                meta[key] = parsed

    last_verified = meta.get("unitares.last_verified") or top.get("last_verified")
    freshness_days = meta.get("unitares.freshness_days") or top.get("freshness_days")
    return last_verified, freshness_days


def format_freshness_warning(
    content: str, *, now: Optional[datetime] = None
) -> str:
    """Return a warning string when `content` is past its freshness window, else ''."""
    last_verified_raw, freshness_days_raw = parse_freshness_fields(content)
    if not last_verified_raw or not freshness_days_raw:
        return ""
    try:
        verified = datetime.strptime(last_verified_raw, "%Y-%m-%d").replace(
            tzinfo=timezone.utc
        )
        max_days = int(freshness_days_raw)
    except (ValueError, TypeError):
        return ""
    if max_days <= 0:
        return ""

    ref = now if now is not None else datetime.now(timezone.utc)
    if ref.tzinfo is None:
        ref = ref.replace(tzinfo=timezone.utc)
    age = (ref - verified).days
    if age > max_days:
        return (
            f"WARNING: This skill was last verified {age} days ago (threshold: {max_days} days). "
            f"Treat specific thresholds and behavioral claims as potentially outdated."
        )
    return ""


def main(argv: Optional[list] = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    content = args[0] if args else ""
    warning = format_freshness_warning(content)
    if warning:
        print(warning)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
