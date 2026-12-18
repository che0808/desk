#!/usr/bin/env python3
"""Deterministic letter grades and GPA (no LLM arithmetic).

  python3 brain/school/gpa.py                 # from the Canvas cache (brain/school/private/canvas.json)
  python3 brain/school/gpa.py live            # fetch live grades first via canvas.py
  python3 brain/school/gpa.py mix "B+ A- A- A- A- A" [credits...]   # GPA of a hypothetical letter mix

Cutoffs/credits per course: brain/school/private/cutoffs.json (syllabus beats default).
Unknown courses use the DEFAULT scale and are marked "assumed".
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = {"A": 93, "A-": 90, "B+": 87, "B": 83, "B-": 80, "C+": 77, "C": 73, "C-": 70,
           "D+": 67, "D": 63, "D-": 60}
POINTS = {"A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7, "C+": 2.3, "C": 2.0, "C-": 1.7,
          "D+": 1.3, "D": 1.0, "D-": 0.7, "F": 0.0}
DEFAULT_CREDITS = 3


def config():
    p = HERE / "private" / "cutoffs.json"
    return json.loads(p.read_text()) if p.exists() else {"credits": {}, "courses": {}}


def letter(pct, cutoffs=None):
    """Highest letter whose cutoff pct meets. No rounding: 89.999 is below 90."""
    if pct is None:
        return None
    for ltr, low in sorted((cutoffs or DEFAULT).items(), key=lambda kv: -kv[1]):
        if pct >= low:
            return ltr
    return "F"


def gpa(rows):
    """rows: [(letter, credits)] -> credit-weighted GPA."""
    rows = [(l, c) for l, c in rows if l in POINTS and c]
    cr = sum(c for _, c in rows)
    return round(sum(POINTS[l] * c for l, c in rows) / cr, 3) if cr else None


def course_table(courses, cfg):
    out = []
    for c in courses:
        code, pct = c["code"], c.get("score")
        if pct is None:
            continue
        spec = cfg.get("courses", {}).get(code, {})
        ltr = letter(pct, spec.get("cutoffs"))
        cutoffs = spec.get("cutoffs") or DEFAULT
        above = [v for v in cutoffs.values() if v > pct]
        gap = round(min(above) - pct, 3) if above else None
        out.append({"code": code, "pct": pct, "letter": ltr,
                    "credits": cfg.get("credits", {}).get(code, DEFAULT_CREDITS),
                    "scale": "syllabus" if spec.get("cutoffs") else "assumed",
                    "to_next": gap})
    return out


def main(argv):
    cfg = config()
    if argv[:1] == ["mix"]:
        letters = argv[1].split()
        credits = [float(x) for x in argv[2:]] or [DEFAULT_CREDITS] * len(letters)
        print(f"GPA {gpa(list(zip(letters, credits))):.3f}  ({' '.join(letters)}; credits {credits})")
        return
    if argv[:1] == ["live"]:
        import subprocess
        raw = subprocess.run([sys.executable, str(HERE / "canvas.py"), "json"],
                             capture_output=True, text=True, check=True).stdout
        data = json.loads(raw)
    else:
        data = json.loads((HERE / "private" / "canvas.json").read_text())
    rows = course_table(data.get("courses", []), cfg)
    print(f"Grades as of {data.get('as_of')}")
    print(f"{'class':8} {'%':>7} {'letter':>6} {'cr':>3} {'to next':>8}  scale")
    for r in rows:
        nxt = f"+{r['to_next']}" if r["to_next"] is not None else "-"
        print(f"{r['code']:8} {r['pct']:7.2f} {r['letter']:>6} {r['credits']:>3g} {nxt:>8}  {r['scale']}")
    print(f"GPA (term, credit-weighted): {gpa([(r['letter'], r['credits']) for r in rows]):.3f}")


if __name__ == "__main__":
    main(sys.argv[1:])
