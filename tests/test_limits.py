#!/usr/bin/env python3
"""Rate-limit readings: which snapshot wins when sessions disagree inside one window.

Run: python3 tests/test_limits.py
"""
import importlib.machinery, importlib.util, sys
from pathlib import Path

BIN = Path(__file__).resolve().parent.parent / "bin"
sys.path.insert(0, str(BIN))
loader = importlib.machinery.SourceFileLoader("usage_panel", str(BIN / "claude-usage-panel"))
spec = importlib.util.spec_from_loader("usage_panel", loader)
up = importlib.util.module_from_spec(spec)
loader.exec_module(up)

NOW = 1_000_000.0
RESET = NOW + 5 * 86400                   # the current 7-day window
OLD_RESET = NOW - 3600                    # a window that has already closed

def snap(pct, seen=None, reset=RESET, key="seven_day"):
    s = {"rate_limits": {key: {"used_percentage": pct, "resets_at": reset}}}
    if seen is not None:
        s["_limits_seen_at"] = {key: seen}
    return s

fails = []
def check(name, got, want):
    ok = got == want
    print(("  ok   " if ok else "  FAIL ") + f"{name}: got {got!r}, want {want!r}")
    if not ok:
        fails.append(name)

print("free reset mid-window (the Nov 11 case)")
# Readings as they were: 7% / 14% / 16% from sessions idle since before the reset, 2% from sessions
# that have talked to the API since. /usage says 2%.
case = [snap(7, NOW - 80000), snap(14, NOW - 40000), snap(16, NOW - 39000),
        snap(2, NOW - 3600), snap(2, NOW - 60)]
check("newest reading wins, not the highest", up.limit(case, "seven_day", NOW), (RESET, 2))

print("\nnormal growth: an idle session's stale low reading must not win")
check("active session's higher reading wins",
      up.limit([snap(30, NOW - 80000), snap(60, NOW - 120)], "seven_day", NOW), (RESET, 60))

print("\nsnapshots without a stamp (written by the old statusline)")
check("falls back to the highest", up.limit([snap(30), snap(60)], "seven_day", NOW), (RESET, 60))
check("a stamped reading beats unstamped ones of unknown age",
      up.limit([snap(60), snap(2, NOW - 60)], "seven_day", NOW), (RESET, 2))

print("\nhousekeeping")
check("closed windows are ignored", up.limit([snap(50, NOW - 60, OLD_RESET)], "seven_day", NOW), None)
check("no readings at all", up.limit([{}], "seven_day", NOW), None)
check("the newest window wins over an older one",
      up.limit([snap(90, NOW - 60, NOW + 3600), snap(5, NOW - 50, RESET)], "seven_day", NOW), (RESET, 5))
check("same stamp, highest wins",
      up.limit([snap(4, NOW - 60), snap(9, NOW - 60)], "seven_day", NOW), (RESET, 9))
check("five_hour gets the same rule",
      up.limit([snap(40, NOW - 9000, NOW + 600, "five_hour"), snap(3, NOW - 60, NOW + 600, "five_hour")],
               "five_hour", NOW), (NOW + 600, 3))

print()
if fails:
    print(f"{len(fails)} failing: " + ", ".join(fails)); sys.exit(1)
print("all passed")
