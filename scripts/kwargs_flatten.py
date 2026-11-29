"""Flatten ``kwargs`` wrappers the way UNITARES dispatch will read them.

Upstream ``params_step.unwrap_kwargs`` merges a ``kwargs`` object or
JSON-object string over the outer arguments, inner keys winning, and some
paths unwrap again (``use_tool`` dispatches its target as a call of its own;
``params_step.unwrapped_view`` looks four levels deep). A client that checks
or rewrites a call must act on the same flat view the server acts on, and
forward that flat view, so no wrapper is left for the server to unwrap
differently. Shared by the identity sidecar and the pre-governance-call hook;
kept free of heavy imports because the hook runs on every governance call.
"""

from __future__ import annotations

import json
from typing import Any

MAX_KWARGS_DEPTH = 4


def flatten_kwargs(
    arguments: dict[str, Any],
    where: str = "arguments",
    error: type[Exception] = ValueError,
) -> dict[str, Any]:
    """The arguments as upstream dispatch will act on them, with no ``kwargs``.

    Each ``kwargs`` level (an object or a JSON-object string) is merged over
    the outer keys, inner keys winning. Any other ``kwargs`` value, or
    wrapping deeper than MAX_KWARGS_DEPTH, raises ``error``.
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
            raise error(f"refusing {where}.kwargs that is not an object or a JSON object string")
        flat.update({key: value for key, value in wrapped.items() if key != "kwargs"})
        layer = wrapped
    if "kwargs" in layer:
        raise error(f"refusing {where}.kwargs nested more than {MAX_KWARGS_DEPTH} deep")
    return flat
