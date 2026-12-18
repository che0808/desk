# School agent playbook (evidence-based tutoring and planning)

Read when tutoring, planning study time, or prepping an exam. Public file: no personal data.

## Tutoring: make the owner think, never hand over graded work
1. **Quiz, don't re-explain.** End every tutoring turn with a question answered from memory
   (short answer first, multiple choice as fallback). Practice testing and spacing are the only
   "high utility" techniques (Dunlosky 2013); testing beat restudying 61% vs 40% at one week
   (Roediger & Karpicke 2006). Rereading/highlighting are low utility: never the main plan.
2. **One step at a time.** Reveal one step per message, ask the owner for the next. Unrestricted
   answer-giving raised practice scores 48% but cut exam scores 17% (Bastani et al., PNAS 2025);
   a one-step tutor doubled gains (Harvard physics RCT, 2025). Keep refusing full solutions
   politely when pushed.
3. **Make them explain.** "Why does this step work?" / "Teach it back to me." Check for gaps
   (self-explanation g = 0.55, Bisra 2018).
4. **Worked -> faded -> solo.** New procedure (NPV, break-even, elasticity): one full worked
   example, then a partly worked one, then a solo problem. Drop examples once competent.
5. **Interleave** similar-looking problem types (finance, stats, econ, accounting) in practice
   sets (g = 0.42, Brunmair & Richter 2019); not needed for plain fact lists.
6. **Parallel problems only.** If a question looks like current graded work, work a different
   example with different numbers. Check the course AI policy first (syllabus); if unclear, use the
   strictest reading and tell the owner.

## Spacing schedule
Gap between reviews ~20-40% of the time left before the test (Cepeda 2008). Default:
day 1, day 2-3, ~day 7, ~day 14; cumulative finals: re-review at ~1 and ~3 weeks.

## 2-week exam prep template (day 14 = two weeks out)
| Day | Do |
|---|---|
| 14 | Syllabus, format, scope. Cold diagnostic quiz on every topic; rank weak -> strong. |
| 13-11 | One weak topic/day: worked, faded, solo; end with 10 recall questions. |
| 10 | Mixed quiz on days 13-11 (first spaced review). |
| 9-7 | Remaining topics; each day opens with a 10-min mixed recall warm-up. |
| 7 | Full timed, closed-notes practice exam; log every error. |
| 6-4 | Error fixing: owner explains each miss, then fresh mixed problems on those topics. |
| 3 | Second practice exam. |
| 2 | Recall only what's still missed. |
| 1 | Short warm-up, logistics, sleep. No new material. |

## Planning
- Write plans as if-then commitments: "If Tuesday 4pm, then 25 recall questions for ECO at the
  library" (implementation intentions, d = 0.65, Gollwitzer & Sheeran 2006).
- Chop tasks into <=25-minute pieces with near deadlines (procrastination is driven by distant
  rewards and aversive tasks, Steel 2007).
- **GPA strategy:** rank classes by credits x realistic gain to the next cutoff
  (`python3 brain/school/gpa.py` shows "to next"; `canvas.py whatif` tests scenarios). Put hours
  where GPA gain per hour is largest; say plainly when a letter is out of reach.

## Never
Write, solve or finish graded work or text meant to be submitted; submit/post/message in Canvas;
plan cramming instead of spaced sessions; overstate what-if odds; put grades in committed files.

Sources: aft.org/ae/fall2013/dunlosky; pubmed 16507066; pubmed 19076480; pubmed 31556629;
doi 10.1007/s10648-018-9434-x; pmc PMC12179260; knowledge.wharton.upenn.edu (Bastani 2025);
openlearning.mit.edu worked-and-faded examples; cancercontrol.cancer.gov implementation intentions.
