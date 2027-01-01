#!/usr/bin/env python3
"""Lightweight Stop launcher arming ITIMER_REAL before importing test_outcomes."""
from __future__ import annotations

import signal
import sys
import time
from pathlib import Path

_TOTAL_BUDGET_S = 2.0
_started = time.monotonic()


class _StartupBudgetTimeout(BaseException):
    pass


_has_itimer = hasattr(signal, "ITIMER_REAL") and hasattr(signal, "SIGALRM")
_prev_handler = None
if _has_itimer:
    def _on_startup_alarm(_signum: int, _frame: object) -> None:
        raise _StartupBudgetTimeout("test_outcomes startup budget exceeded")

    _prev_handler = signal.signal(signal.SIGALRM, _on_startup_alarm)
    signal.setitimer(signal.ITIMER_REAL, _TOTAL_BUDGET_S)


def main() -> int:
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import test_outcomes  # noqa: E402

        return test_outcomes._cli(started=_started, prev_alarm_handler=_prev_handler)
    except _StartupBudgetTimeout:
        print("budget_exhausted")
        return 0
    finally:
        if _has_itimer:
            try:
                signal.setitimer(signal.ITIMER_REAL, 0.0)
            except OSError:
                pass
            if _prev_handler is not None:
                signal.signal(signal.SIGALRM, _prev_handler)


if __name__ == "__main__":
    raise SystemExit(main())
