#!/usr/bin/env python3
"""Privacy guard for this PUBLIC repo.

  python3 brain/privacy.py            # list leaks (exit 1 if any)
  as a PreToolUse hook on Bash: blocks `git commit` / `git push` while a leak exists

Secrets = course codes and school name read from the private profile, plus anything listed in
brain/private/sensitive.txt (one term per line). Checks tracked + new (untracked, not ignored) files.
"""
import json
import re
import select
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def terms():
    out = set()
    prof = ROOT / "brain" / "private" / "profile.md"
    if prof.exists():
        text = prof.read_text()
        out |= set(re.findall(r"\b[A-Z]{2,4}\d{3}\b", text))
        m = re.search(r"College:\s*([A-Z][a-z]+)", text)
        if m:
            out.add(m.group(1))
    extra = ROOT / "brain" / "private" / "sensitive.txt"
    if extra.exists():
        out |= {l.strip() for l in extra.read_text().splitlines() if l.strip() and not l.startswith("#")}
    return sorted(out)


def leaks():
    found = []
    for t in terms():
        r = subprocess.run(["git", "grep", "--untracked", "-l", "-w", "-F", t, "--", ".", ":!brain/tests/*"],
                           cwd=ROOT, capture_output=True, text=True)
        found += [f"{t} in {f}" for f in r.stdout.split()]
    return found


def main():
    hook = {}
    # Hook mode only if JSON arrives on stdin; never block on an open, silent stdin.
    if not sys.stdin.isatty() and select.select([sys.stdin], [], [], 2)[0]:
        try:
            hook = json.loads(sys.stdin.read() or "{}")
        except ValueError:
            hook = {}
        cmd = (hook.get("tool_input") or {}).get("command", "")
        if hook and not re.search(r"\bgit\b.*\b(commit|push)\b", cmd):
            return 0
        found = leaks()
        if found and hook:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse", "permissionDecision": "deny",
                "permissionDecisionReason": "Privacy guard: personal identifiers in files of this PUBLIC repo: "
                + "; ".join(found[:10]) + ". Remove them (move to brain/**/private/) before committing."}}))
            return 0
    found = leaks()
    for f in found:
        print(f)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
