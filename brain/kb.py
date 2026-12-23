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


SUFFIXES = ("ations", "ation", "ings", "ing", "ies", "ied", "ers", "er", "ed", "es", "ly", "s")


def stem(w):
    """Crude, but singular and plural must meet: website/websites, business/businesses."""
    for suf in SUFFIXES:
        if len(w) > len(suf) + 3 and w.endswith(suf) and not (suf == "s" and w.endswith("ss")):
            w = w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
            break
    return w[:-1] if len(w) > 4 and w.endswith("e") else w


def words(t):
    return [stem(w) for w in re.findall(r"[a-z0-9][a-z0-9_\-\.]*[a-z0-9]|[a-z0-9]", t.lower()) if w not in STOP]


STATUS = re.compile(r"^Status:\s*(\w+)", re.M)
WEIGHT = {"verified": 1.2, "unverified": 0.8, "superseded": 0.0, "wrong": 0.0}


def chunks():
    seen = set()
    for g in GLOBS:
        for p in sorted(ROOT.glob(g)):
            if p in seen or not p.is_file():
                continue
            seen.add(p)
            text = p.read_text(errors="replace")
            m = STATUS.search(text[:600])
            weight = WEIGHT.get(m.group(1).lower(), 1.0) if m else 1.0
            if weight == 0.0 and "--all" not in sys.argv:
                continue
            head = ""
            for block in re.split(r"\n\s*\n", text):
                if block.lstrip().startswith("#"):
                    head = block.strip().splitlines()[0]
                if len(block.strip()) > 30:
                    yield p.relative_to(ROOT), head, block.strip(), weight


def search(query, n=8):
    docs = list(chunks())
    toks = [words(f"{h} {b} {p.stem.replace('-', ' ')}") for p, h, b, _ in docs]
    N = len(docs) or 1
    avg = sum(map(len, toks)) / N
    df = Counter(w for t in toks for w in set(t))
    q = words(query)
    scored = []
    for (p, h, b, wt), t in zip(docs, toks):
        tf = Counter(t)
        s = 0.0
        for w in q:
            if w in tf:
                idf = math.log(1 + (N - df[w] + 0.5) / (df[w] + 0.5))
                s += idf * tf[w] * 2.5 / (tf[w] + 1.5 * (0.25 + 0.75 * len(t) / avg))
        if s > 0:
            scored.append((s * wt, p, h, b))
    scored.sort(key=lambda x: -x[0])
    return scored[:n]


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    if args[0] == "--mark":          # kb.py --mark <file> verified|superseded|wrong [--by <file>]
        f = ROOT / args[1]
        text = f.read_text()
        line = f"Status: {args[2]}" + (f"  superseded_by: {args[args.index('--by') + 1]}" if "--by" in args else "")
        text = STATUS.sub(line, text, count=1) if STATUS.search(text[:600]) else text.replace("\n\n", f"\n{line}\n\n", 1)
        f.write_text(text)
        print(f"{args[1]}: {line}")
        return
    args = [a for a in args if a != "--all"]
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
