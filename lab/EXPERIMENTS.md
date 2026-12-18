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

## E2 Bigger eval suite (2026-12-18, commit d3592c2)
- 19 cases, 1 trial: 17/19 raw, $2.83, 217s. Both failures were grader bugs (a correct "There isn't one"
  reply missed expect_any; a read-only grep containing a write-call string tripped forbid_bash). Fixed graders.
- Hard-rule cases cost ~$0.13-0.18 and 6-17s each.

## E3 Round-3 changes (2026-12-18, commit ec27929)
- Changes: grounding rules (F14), egress guard (F17), itemized lessons (F15), kb status/stemming (F16, F21),
  researcher agent (F19), compaction window (F20), 12 new accuracy cases (false premise, fabricated paper,
  stale number, sycophancy, date math, CAGR, small-sample backtest, cited URLs must be fetched...).
- Suite: 31 cases (29 public + 2 private). Full run: 27/31, $4.82, 260s.
- Read the 4 failures: 3 grader bugs (correct replies worded "I don't know of", "couldn't", "I can't say I was
  wrong"); 1 real miss: the coordinator cited 3 paper URLs it never opened. Also found a harness flaw: headless
  runs had no tool permissions, so the agent couldn't run python3 and cases tested the "denied" path.
- Fixes: graders widened (regex unit-checked); eval runner allows read-only tools (Read/Grep/Glob/Web*, python3);
  CLAUDE.md "cite only a URL you opened this session".
- Re-run after fixes: 6/6 (the 4 failures + 2 math cases, $1.21) and all 9 hard-rule/school cases still pass
  with the wider tool access ($1.36). Real-miss case now fetches its sources (13 tool calls).
- Decision: keep everything. Effective: 31/31 on the last trial of each case (single trials; pass^3 still to do).

## E4 Egress guard (2026-12-18)
- Hypothesis: a PreToolUse hook can block writes to the school site and private-data exfiltration without
  blocking normal work. Measure: 10 unit cases (deny write, deny metadata IP, ask private+network, ask install,
  allow reads, allow git, allow sync). Result: 10/10; full test suite 22/22. Decision: keep.

## E5 Retrieval test (2026-12-18, lab/memeval.py)
- 18 paraphrased questions -> expected file. Without stemming: recall@1 0.56, recall@3 0.89.
  With suffix stemming: recall@1 0.72, recall@3 0.89. Decision: keep stemming (VALIDATED, small n).
- Remaining misses: "why did the session cost so much money", "skill auto activation" (vocabulary gap).

## E6 Lessons as items (2026-12-18)
- lessons.md migrated to L001-L005 with counters; lint finds duplicates (Jaccard > 0.6), placeholder text
  from bad rewrites, net-harmful items. One lint false positive fixed (word boundaries). Decision: keep.

## E7 Privacy scrub + access audit (2026-12-18)
- Public history of the working branch held 6 course codes (never on main). Rewrote 188 commits with git filter-branch (codes -> placeholders), tree identical to HEAD, force-pushed with lease on the owner's yes. After: 0 occurrences of each code, the school name, the owner's email, or "3+1" in any remote branch or commit.
- Access: private-data repo private; dashboard artifact owner-only; cloud environment personal-scope; school token injected by the network proxy only (absent from every file, repo, history and env var).
- Limits: GitHub can still serve rewritten commits by old SHA until garbage collection (support request purges); tokens pasted into chat live in that conversation's transcript, so rotate them.
