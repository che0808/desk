# The Lab: the brain's research and self-improvement program

Goal: make the brain **demonstrably** more capable, measured, not just more elaborate.
The model's weights never change; what improves is everything around it: instructions, memory,
tools, agents, hooks, tests, and domain knowledge.

## The loop
RESEARCH -> ANALYZE -> PRIORITIZE -> IMPLEMENT -> TEST -> MEASURE -> DOCUMENT -> REPEAT

1. **Research**: parallel agents, primary sources. Reports are auto-saved to
   `brain/knowledge/private/reports/` (hook `brain/hooks/capture.py`). Search first: `python3 brain/kb.py "<topic>"`.
2. **Analyze**: each meaningful finding becomes a row in `FINDINGS.md` with a status tag.
3. **Prioritize**: score = benefit (1-5) x confidence (1-5) / (cost (1-5) x risk (1-5)). Work top-down.
4. **Implement**: on the git branch, one change at a time, reversible.
5. **Test**: `python3 -m unittest discover -s brain/tests`, `python3 brain/doctor.py`.
6. **Measure**: `python3 lab/bench.py "<note>"` (free), `python3 lab/bench.py --evals "<note>"` (~$1) before and after.
7. **Document**: an entry in `EXPERIMENTS.md` (hypothesis, change, before, after, keep/revert).
8. **Repeat**: `ROADMAP.md` holds what is next.

## Status tags (never blur these)
| Tag | Meaning |
|---|---|
| VERIFIED | Read in a primary source (docs, paper, source code) |
| CLAIMED | Secondary source or anecdote, not checked |
| THEORETICAL | Plausible idea, no evidence yet |
| IMPLEMENTED | Built and tests pass, benefit not yet measured |
| VALIDATED | Built, and measured better than baseline |
| REJECTED | Tried or evaluated and dropped (reason recorded) |

## Rules
- Never fabricate a source, benchmark or result. Unknown is a valid answer.
- No untrusted installs, no third-party services that receive personal data, no money/school actions.
- Personal data stays in `brain/**/private/`. Everything in `lab/` is public and holds none.
- Simpler wins ties. A change that adds complexity must show a measured gain.
