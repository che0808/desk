#!/usr/bin/env python3
"""Memory retrieval benchmark: does brain/kb.py put the right file in its top 3?

  python3 lab/memeval.py          # prints recall@1, recall@3, misses
Queries are paraphrased on purpose (not copied from the target), like real questions.
Gold = a substring of the file path that should rank in the top 3. No LLM, free, ~1s.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kb", ROOT / "brain" / "kb.py")
kb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kb)

CASES = [
    ("how do I stop the model from inventing facts", "accuracy-verification"),
    ("does asking the model to double check its own answer help", "accuracy-verification"),
    ("which papers show self-correction failing without feedback", "accuracy-verification"),
    ("best way to organize long-term memory for an agent", "memory-self-improvement"),
    ("context collapse when rewriting the playbook", "memory-self-improvement"),
    ("is a vector database worth it at small scale", "memory-self-improvement"),
    ("why did the session cost so much money", "context-engineering"),
    ("prompt cache misses after switching models", "context-engineering"),
    ("which model should subagents use", "context-engineering"),
    ("prompt injection through tool results and the lethal trifecta", "mcp-tools"),
    ("public prediction market data without an api key", "mcp-tools"),
    ("stuck loop detection for agents", "agent-frameworks"),
    ("human approval checkpoint that survives a restart", "agent-frameworks"),
    ("spaced repetition and retrieval practice for exams", "learning-science"),
    ("how many trades before a backtest result means anything", "investing"),
    ("roth ira limit for a student", "finance"),
    ("hook output during compaction", "hooks-settings"),
    ("skill auto activation from the prompt", "github-repos"),
]


def main():
    r1 = r3 = 0
    misses = []
    for q, gold in CASES:
        hits = kb.search(q, 60)
        files = []
        for _, p, _, _ in hits:
            if str(p) not in files:
                files.append(str(p))
        top = files[:3]
        if top and gold in top[0]:
            r1 += 1
        if any(gold in f for f in top):
            r3 += 1
        else:
            misses.append(f"  MISS {q!r} -> want *{gold}*, got {[Path(f).name[:45] for f in top]}")
    n = len(CASES)
    print(f"recall@1 {r1}/{n} = {r1 / n:.2f}   recall@3 {r3}/{n} = {r3 / n:.2f}")
    print("\n".join(misses))
    return 0


if __name__ == "__main__":
    sys.exit(main())
