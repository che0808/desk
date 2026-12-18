#!/usr/bin/env python3
"""Lessons as an itemised playbook: IDs, helpful/harmful counters, edited only by small deltas.

Why (lab/FINDINGS.md F15, ACE arXiv 2510.04618; ExpeL 2308.10144): rewriting a lessons file wholesale
causes "context collapse" (detail silently lost); itemised bullets with counters, updated in place,
avoid it, and counters give automatic, owner-approved forgetting.

  python3 brain/lessons.py list
  python3 brain/lessons.py add "text" [--area school]      # new lesson, prints its ID
  python3 brain/lessons.py mark L003 helpful|harmful        # bump a counter
  python3 brain/lessons.py edit L003 "new text"             # in-place edit, keeps ID and counters
  python3 brain/lessons.py retire L003                      # moves to the Retired section (never deleted)
  python3 brain/lessons.py select "query" [-k 5]            # most relevant + highest-scored lessons
  python3 brain/lessons.py lint                             # near-duplicates, placeholder text
File: brain/private/lessons.md. Line format:  - [L003] 2026-12-18 (+2/-0) {area} text
"""
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILE = ROOT / "private" / "lessons.md"
LINE = re.compile(r"^- \[(L\d{3,})\] (\d{4}-\d{2}-\d{2}) \(\+(\d+)/-(\d+)\)(?: \{(\w+)\})? (.+)$")
OLD = re.compile(r"^- (\d{4}-\d{2}-\d{2}) (.+)$")
HEADER = ("# Lessons (private)\n\nCorrections and preferences learned from the owner. Edited ONLY with "
          "brain/lessons.py (add/mark/edit/retire), never rewritten wholesale.\n\n")
BAD = re.compile(r"\[\.\.\.\]|\bprevious content\b|\bunchanged\b|\bas before\b", re.I)


def load():
    active, retired, section = [], [], "active"
    if not FILE.exists():
        return active, retired
    n = 0
    for line in FILE.read_text().splitlines():
        if line.startswith("## Retired"):
            section = "retired"
        m = LINE.match(line)
        if m:
            item = dict(id=m[1], date=m[2], up=int(m[3]), down=int(m[4]), area=m[5] or "", text=m[6])
        else:
            o = OLD.match(line)
            if not o:
                continue
            n += 1
            item = dict(id=None, date=o[1], up=0, down=0, area="", text=o[2])
        (retired if section == "retired" else active).append(item)
    used = [int(i["id"][1:]) for i in active + retired if i["id"]]
    nxt = max(used, default=0)
    for i in active + retired:          # migrate old undated-ID lines
        if not i["id"]:
            nxt += 1
            i["id"] = f"L{nxt:03d}"
    return active, retired


def fmt(i):
    area = f" {{{i['area']}}}" if i["area"] else ""
    return f"- [{i['id']}] {i['date']} (+{i['up']}/-{i['down']}){area} {i['text']}"


def save(active, retired):
    body = HEADER + "\n".join(fmt(i) for i in active) + "\n"
    if retired:
        body += "\n## Retired (kept for history)\n" + "\n".join(fmt(i) for i in retired) + "\n"
    FILE.write_text(body)


def score(i):
    return i["up"] - 2 * i["down"]


def words(t):
    return {w[:6] for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2}


def select(active, query, k):
    q = words(query)
    ranked = sorted(active, key=lambda i: (-(len(q & words(i["text"] + " " + i["area"])) * 3 + score(i)), i["date"]),
                    reverse=False)
    return ranked[:k]


def main():
    a = sys.argv[1:]
    active, retired = load()
    if not a or a[0] == "list":
        for i in active:
            print(fmt(i))
        return 0
    cmd = a[0]
    find = {i["id"]: i for i in active + retired}
    if cmd == "add":
        text = a[1]
        if BAD.search(text):
            print("refused: placeholder text"); return 1
        if len(text.split()) < 4:
            print("refused: too short to be a lesson (put the text first, then --area)"); return 1
        area = a[a.index("--area") + 1] if "--area" in a else ""
        nid = f"L{max([int(x[1:]) for x in find] or [0]) + 1:03d}"
        active.append(dict(id=nid, date=date.today().isoformat(), up=0, down=0, area=area, text=text))
        save(active, retired); print(nid)
    elif cmd == "mark":
        i = find[a[1]]; i["up" if a[2] == "helpful" else "down"] += 1
        save(active, retired); print(fmt(i))
    elif cmd == "edit":
        if BAD.search(a[2]):
            print("refused: placeholder text"); return 1
        find[a[1]]["text"] = a[2]; save(active, retired); print(fmt(find[a[1]]))
    elif cmd == "retire":
        i = find[a[1]]; active.remove(i); retired.append(i); save(active, retired); print("retired", a[1])
    elif cmd == "select":
        k = int(a[a.index("-k") + 1]) if "-k" in a else 5
        for i in select(active, a[1], k):
            print(fmt(i))
    elif cmd == "lint":
        issues = []
        for x in range(len(active)):
            for y in range(x + 1, len(active)):
                wx, wy = words(active[x]["text"]), words(active[y]["text"])
                if wx and wy and len(wx & wy) / len(wx | wy) > 0.6:
                    issues.append(f"near-duplicate: {active[x]['id']} {active[y]['id']}")
            if BAD.search(active[x]["text"]):
                issues.append(f"placeholder text: {active[x]['id']}")
            if len(active[x]["text"].split()) < 4:
                issues.append(f"too short: {active[x]['id']}")
            if score(active[x]) < 0:
                issues.append(f"net harmful, propose retiring: {active[x]['id']}")
        print("\n".join(issues) or "lessons: clean")
    elif cmd == "migrate":
        save(active, retired); print(f"{len(active)} lessons with IDs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
