#!/usr/bin/env python3
"""Search everything the brain knows: knowledge base, lab findings, playbooks, memory notes.

  python3 brain/kb.py "prompt caching cost"        # top 8 passages, BM25-ranked
  python3 brain/kb.py "memory consolidation" -n 3
  python3 brain/kb.py --files "evals"               # matching files only

Stdlib only, local only. Ranks paragraph-sized chunks with BM25 (k1=1.5, b=0.75), so a hit
points at the exact passage and file. Use it before researching anything again.
"""
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOBS = ["brain/knowledge/private/**/*.md", "lab/*.md", "brain/**/PLAYBOOK.md", "brain/**/STANDARD.md",
         "brain/private/*.md", "brain/*/private/notes.md", "research/*.md", "CLAUDE.md", "brain/README.md"]
STOP = set("the a an and or of to in for on with is are be it this that as by at from was were not but if "
           "we you they our your their can do does did has have had will would should could so than then "
           "into about over more most also any all each which what when how who use used using".split())


def words(t):
    return [w for w in re.findall(r"[a-z0-9][a-z0-9_\-\.]*[a-z0-9]|[a-z0-9]", t.lower()) if w not in STOP]


def chunks():
    seen = set()
    for g in GLOBS:
        for p in sorted(ROOT.glob(g)):
            if p in seen or not p.is_file():
                continue
            seen.add(p)
            text = p.read_text(errors="replace")
            head = ""
            for block in re.split(r"\n\s*\n", text):
                if block.lstrip().startswith("#"):
                    head = block.strip().splitlines()[0]
                if len(block.strip()) > 30:
                    yield p.relative_to(ROOT), head, block.strip()


def search(query, n=8):
    docs = list(chunks())
    toks = [words(f"{h} {b} {p.stem.replace('-', ' ')}") for p, h, b in docs]
    N = len(docs) or 1
    avg = sum(map(len, toks)) / N
    df = Counter(w for t in toks for w in set(t))
    q = words(query)
    scored = []
    for (p, h, b), t in zip(docs, toks):
        tf = Counter(t)
        s = 0.0
        for w in q:
            if w in tf:
                idf = math.log(1 + (N - df[w] + 0.5) / (df[w] + 0.5))
                s += idf * tf[w] * 2.5 / (tf[w] + 1.5 * (0.25 + 0.75 * len(t) / avg))
        if s > 0:
            scored.append((s, p, h, b))
    scored.sort(key=lambda x: -x[0])
    return scored[:n]


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    n = 8
    if "-n" in args:
        i = args.index("-n")
        n = int(args[i + 1])
        del args[i:i + 2]
    files_only = "--files" in args
    args = [a for a in args if a != "--files"]
    hits = search(" ".join(args), 200 if files_only else n)
    if files_only:
        best = {}
        for s, p, _, _ in hits:
            best[p] = max(best.get(p, 0), s)
        for p, s in sorted(best.items(), key=lambda x: -x[1])[:n * 2]:
            print(f"{s:6.2f}  {p}")
        return
    if not hits:
        print("No matches. Nothing saved on this yet: research it, then save to brain/knowledge/private/topics/.")
    for s, p, h, b in hits:
        print(f"--- {p}  [{h[:60]}]  score {s:.1f}")
        print(b[:600] + (" ..." if len(b) > 600 else ""))


if __name__ == "__main__":
    main()
