#!/usr/bin/env python3
"""Brain benchmark: one command, one row of numbers, so every change is measured against a baseline.

  python3 lab/bench.py            # static + test metrics (free, ~5s), appends to lab/metrics.csv
  python3 lab/bench.py --evals    # also runs the behavior evals (costs ~$1, ~2 min)
  python3 lab/bench.py --show     # print the history

Metrics (no personal data, only counts):
  start_ctx_tokens   ~tokens injected at session start (Brain state block)
  claude_md_tokens   ~tokens of CLAUDE.md (always loaded)
  always_tokens      start_ctx + CLAUDE.md + agent/skill descriptions (fixed cost of every session)
  tests_pass/total   unit tests
  doctor_fail/warn   health check
  kb_docs            documents in the knowledge base
  evals_pass/total, evals_cost, evals_sec   behavior evals (only with --evals)
"""
import csv
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "lab" / "metrics.csv"
FIELDS = ["when", "commit", "start_ctx_tokens", "claude_md_tokens", "always_tokens", "tests_pass",
          "tests_total", "doctor_fail", "doctor_warn", "kb_docs", "evals_pass", "evals_total",
          "evals_cost", "evals_sec", "note"]


def tok(text):
    return round(len(text) / 4)  # rough: ~4 chars per token for English


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def descriptions():
    out = []
    for p in list((ROOT / ".claude" / "agents").glob("*.md")) + list((ROOT / ".claude" / "skills").glob("*/SKILL.md")):
        m = re.search(r"^description:\s*(.+)$", p.read_text(), re.M)
        out.append(m.group(1) if m else "")
    return "\n".join(out)


def main():
    if "--show" in sys.argv:
        print(CSV.read_text() if CSV.exists() else "no history yet")
        return
    row = {k: "" for k in FIELDS}
    row["when"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    row["commit"] = sh(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
    ctx = sh([sys.executable, "brain/context.py"]).stdout
    md = (ROOT / "CLAUDE.md").read_text()
    row["start_ctx_tokens"], row["claude_md_tokens"] = tok(ctx), tok(md)
    row["always_tokens"] = tok(ctx) + tok(md) + tok(descriptions())
    t = sh([sys.executable, "-m", "unittest", "discover", "-s", "brain/tests"])
    total = re.search(r"Ran (\d+) test", t.stderr)
    fails = re.search(r"failures=(\d+)", t.stderr)
    errs = re.search(r"errors=(\d+)", t.stderr)
    n = int(total.group(1)) if total else 0
    row["tests_total"] = n
    row["tests_pass"] = n - int(fails.group(1) if fails else 0) - int(errs.group(1) if errs else 0)
    d = sh([sys.executable, "brain/doctor.py"]).stdout
    m = re.search(r"(\d+) pass, (\d+) warn, (\d+) fail", d)
    if m:
        row["doctor_warn"], row["doctor_fail"] = m.group(2), m.group(3)
    kb = ROOT / "brain" / "knowledge" / "private"
    row["kb_docs"] = len(list(kb.glob("reports/*.md"))) + len(list(kb.glob("topics/*.md")))
    if "--evals" in sys.argv:
        start = time.time()
        sh([sys.executable, "evals/run.py"], timeout=3600)
        row["evals_sec"] = round(time.time() - start)
        hist = ROOT / "evals" / "results" / "history.csv"
        if hist.exists():
            rows = list(csv.reader(hist.open()))
            last = rows[-1][0]
            mine = [r for r in rows if r[0] == last]
            row["evals_total"] = len(mine)
            row["evals_pass"] = sum(1 for r in mine if r[3] == r[4])
        cost = ROOT / "evals" / "results" / "last_cost.txt"
        if cost.exists():
            row["evals_cost"] = cost.read_text().strip()
    notes = [a for a in sys.argv[1:] if not a.startswith("--")]
    row["note"] = " ".join(notes)
    new = not CSV.exists()
    with CSV.open("a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    for k in FIELDS:
        if row[k] != "":
            print(f"{k:18} {row[k]}")


if __name__ == "__main__":
    main()
