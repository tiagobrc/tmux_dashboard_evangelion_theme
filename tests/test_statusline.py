#!/usr/bin/env python3
"""claude-statusline stamps a rate-limit reading with the time it was first seen, and carries that
stamp over while the reading does not change.

Run: python3 tests/test_statusline.py
"""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path

BIN = Path(__file__).resolve().parent.parent / "bin" / "claude-statusline"
SID = "s1"
fails = []

def check(name, got, want):
    ok = got == want
    print(("  ok   " if ok else "  FAIL ") + f"{name}: got {got!r}, want {want!r}")
    if not ok:
        fails.append(name)

def run(home, pct, reset=2_000_000_000, five=None):
    rl = {"seven_day": {"used_percentage": pct, "resets_at": reset}}
    if five is not None:
        rl["five_hour"] = {"used_percentage": five, "resets_at": reset}
    blob = {"session_id": SID, "model": {"display_name": "Opus 5.5"}, "rate_limits": rl}
    out = subprocess.run([sys.executable, str(BIN)], input=json.dumps(blob), capture_output=True,
                         text=True, env={**os.environ, "HOME": str(home)})
    saved = json.load(open(Path(home) / ".claude/dash/status" / f"{SID}.json"))
    return out.stdout.strip(), saved

with tempfile.TemporaryDirectory() as home:
    line, a = run(home, 16)
    check("the status line still prints", line, "Opus 5.5 · 7d 16%")
    check("the reading is stamped", isinstance((a.get("_limits_seen_at") or {}).get("seven_day"), float), True)
    first = a["_limits_seen_at"]["seven_day"]
    check("stamped now", abs(first - time.time()) < 5, True)

    time.sleep(1.1)
    _, b = run(home, 16)
    check("an unchanged reading keeps its stamp", b["_limits_seen_at"]["seven_day"], first)
    check("the save time still moves", b["_saved_at"] > a["_saved_at"], True)

    _, c = run(home, 2)                                   # the free reset: same window, lower number
    check("a changed reading is re-stamped", c["_limits_seen_at"]["seven_day"] > first, True)

    _, d = run(home, 2, reset=2_000_003_600)              # a new window at the same percentage
    check("a new reset time is re-stamped", d["_limits_seen_at"]["seven_day"] > c["_limits_seen_at"]["seven_day"], True)

    _, e = run(home, 2, reset=2_000_003_600, five=40)     # windows are stamped independently
    check("the 7-day stamp survives a new 5-hour reading",
          e["_limits_seen_at"]["seven_day"], d["_limits_seen_at"]["seven_day"])
    check("the 5-hour window gets its own stamp",
          isinstance(e["_limits_seen_at"].get("five_hour"), float), True)

    # a corrupt previous snapshot must not cost the stamp or the line
    (Path(home) / ".claude/dash/status" / f"{SID}.json").write_text("{not json")
    line, f = run(home, 9)
    check("survives a corrupt previous snapshot", (line, isinstance(f["_limits_seen_at"]["seven_day"], float)),
          ("Opus 5.5 · 7d 9%", True))

    # no rate limits in the blob at all (a fresh session before its first response)
    out = subprocess.run([sys.executable, str(BIN)], input=json.dumps({"session_id": SID, "model": {"display_name": "X"}}),
                         capture_output=True, text=True, env={**os.environ, "HOME": home})
    saved = json.load(open(Path(home) / ".claude/dash/status" / f"{SID}.json"))
    check("no readings, no stamps", (out.stdout.strip(), saved["_limits_seen_at"]), ("X", {}))

print()
if fails:
    print(f"{len(fails)} failing: " + ", ".join(fails)); sys.exit(1)
print("all passed")
