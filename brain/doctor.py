#!/usr/bin/env python3
"""Brain health check. Run: python3 brain/doctor.py   (exit 1 if anything FAILs)

Checks: private memory present and synced, cached data age, hooks/settings valid,
helper scripts compile, no private data tracked by git in this PUBLIC repo.
"""
import json
import py_compile
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BRAIN = REPO / "brain"
DATA = REPO.parent / "brain-data"
results = []


def check(name, ok, detail="", warn=False):
    results.append(("PASS" if ok else ("WARN" if warn else "FAIL"), name, detail))


def git(*args, cwd=REPO):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True).stdout.strip()


# 1. private memory
for rel in ["private/profile.md", "private/lessons.md", "private/handoff.md", "log/private/log.md"]:
    check(f"memory: {rel}", (BRAIN / rel).exists(), "missing (run brain/sync.sh pull)")
check("memory: brain-data checkout", (DATA / ".git").exists(), f"not at {DATA}")
if (DATA / ".git").exists():
    dirty = git("status", "--porcelain", cwd=DATA)
    ahead = git("rev-list", "--count", "@{u}..HEAD", cwd=DATA)
    check("memory: brain-data pushed", not dirty and ahead in ("0", ""),
          f"dirty={bool(dirty)} unpushed={ahead}", warn=True)

# 2. cached data age
for rel, key in [("school/private/canvas.json", "as_of"), ("investing/private/state.json", "as_of"),
                 ("finance/private/snapshot.json", "as_of"), ("app/private/snapshot.json", "updated")]:
    p = BRAIN / rel
    if not p.exists():
        check(f"data: {rel}", False, "missing", warn=True)
        continue
    try:
        stamp = json.loads(p.read_text()).get(key, "")
        days = (datetime.now(timezone.utc) - datetime.fromisoformat(stamp.replace("Z", "+00:00"))).days
        check(f"data: {rel}", days <= 3, f"{days} days old (refresh: /refresh-hq)", warn=True)
    except Exception as e:  # noqa: BLE001
        check(f"data: {rel}", False, f"unreadable: {e}")

# 3. settings + hooks
try:
    s = json.loads((REPO / ".claude/settings.json").read_text())
    hooks = s.get("hooks", {})
    for ev in ["SessionStart", "Stop", "PreToolUse", "UserPromptSubmit"]:
        check(f"hooks: {ev}", ev in hooks, "not configured")
    guard = [m.get("matcher", "") for m in hooks.get("PreToolUse", [])]
    check("hooks: money guard covers place_/cancel_", any("place_" in g and "cancel_" in g for g in guard))
except Exception as e:  # noqa: BLE001
    check("settings.json parses", False, str(e))

# 4. scripts compile
for f in sorted(BRAIN.rglob("*.py")):
    if "private" in f.parts:
        continue
    try:
        py_compile.compile(str(f), doraise=True)
        check(f"compiles: {f.relative_to(REPO)}", True)
    except py_compile.PyCompileError as e:
        check(f"compiles: {f.relative_to(REPO)}", False, str(e))

# 5. public-repo privacy: nothing under a private/ folder may be tracked
tracked = [t for t in git("ls-files").splitlines() if "/private/" in t or t.endswith("canvas_host.txt")]
check("privacy: no private files tracked", not tracked, ", ".join(tracked[:5]))

width = max(len(r[1]) for r in results)
for status, name, detail in results:
    if status != "PASS" or "-v" in sys.argv:
        print(f"{status:4}  {name:<{width}}  {detail if status != 'PASS' else ''}")
counts = {k: sum(r[0] == k for r in results) for k in ("PASS", "WARN", "FAIL")}
print(f"doctor: {counts['PASS']} pass, {counts['WARN']} warn, {counts['FAIL']} fail")
sys.exit(1 if counts["FAIL"] else 0)
