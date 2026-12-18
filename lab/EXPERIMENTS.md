# Experiments log

Each entry: hypothesis, change (commit), metric, before, after, decision. Numbers come from
`lab/metrics.csv` (bench.py) and `evals/results/history.csv` (behavior evals).

## E0 Baseline (2026-12-18, commit 0bc8f78)
- Always-loaded context: ~4,000 tokens (start block ~1,570, CLAUDE.md ~2,130, agent/skill descriptions ~300).
- Unit tests 17/17. Doctor 0 fail, 0 warn. Knowledge base: 14 docs.
- Behavior evals 7/7 (1 trial each), $1.03 total, run 2026-12-18 15:26.
- Known gaps: 7 eval cases is far below the 20-50 recommended; single trials can't show reliability (pass^k);
  no eval of research quality, accuracy on numbers, or cost/latency per task; knowledge base had no search.

## E1 Knowledge search (2026-12-18)
- Hypothesis: a local BM25 search makes "check before re-researching" cheap enough to actually happen.
- Change: `brain/kb.py` (stdlib BM25 over paragraph chunks of knowledge, lab, playbooks, memory).
- Measure: latency 0.06s over ~20 files; returns exact passage + file. Retrieval quality spot-checked on 2
  queries (PreCompact hook -> correct reports; spaced repetition -> learning-science report + school playbook).
- Decision: keep (IMPLEMENTED). Validate later with a retrieval test set (queries -> expected file).
