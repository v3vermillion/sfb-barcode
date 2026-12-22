"""Run the whole Python suite with the wall clock moved ahead: `python tests/later_clock.py [days]` (default 400).

Five orchestrator tests failed on main from 2026-12-10 without any change to the code they test (issue #61): their
fixtures were dated relative to a fixed day while the plans read the real clock, so a "sized yesterday" file turned 30
days old on 2026-11-06. tests.yml runs the suite a second time through this file, so a test that only passes near the
day it was written fails in the pull request that adds it, not weeks later on main."""
import datetime as _dt
import sys
import time
import unittest
from pathlib import Path

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 400
_shift = _dt.timedelta(days=DAYS)
_real_time = time.time


class _Later(_dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return super().now(tz) + _shift

    @classmethod
    def utcnow(cls):
        return super().utcnow() + _shift

    @classmethod
    def today(cls):
        return super().today() + _shift


class _LaterDate(_dt.date):
    @classmethod
    def today(cls):
        return super().today() + _shift


if __name__ == "__main__":
    _dt.datetime, _dt.date = _Later, _LaterDate            # before any crawler module does `from datetime import datetime`
    time.time = lambda: _real_time() + DAYS * 86400
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root.parent)); sys.path.insert(0, str(root))
    suite = unittest.defaultTestLoader.discover(str(root))
    print(f"wall clock moved {DAYS} days ahead: {_dt.datetime.now(_dt.timezone.utc).date()}")
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
