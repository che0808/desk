# Roadmap (ranked; score = benefit x confidence / (cost x risk))

Continue from the top. Every item: baseline -> change -> test -> measure -> keep or revert -> log in EXPERIMENTS.md.

## Next (no owner decision needed)
1. Inject only the 1-3 lessons relevant to each request (route.py + `lessons.py select`) once lessons > 15. (F15/F16)
2. /reflect uses lessons.py add/mark/retire instead of rewriting files. (F15)
3. SubagentStop report check: report must have status tags and fetched sources; one capped retry. (frameworks report)
4. Stuck detector (PostToolUse): same failing command 3x -> stop and rethink. (OpenHands thresholds)
5. Cost tally script from transcripts (usage.py) so every eval/session has a $ number. (F18)
6. /research skill: perspectives -> parallel researchers -> claim check -> re-fetch cited URLs. (F14, F19)
7. Dated facts with supersession in profile.md ("as of" + replaced-by). (Zep)
8. Doctor check that the egress guard and money guard are wired and fail closed.
9. Run evals with 3 trials on hard-rule cases (pass^3) once per round.

## Needs the owner's yes
- Daily scheduled briefing (time zone; a Limited-network environment for unattended runs).
- Read-only bank/credit tools for finance; Gmail/Calendar for a life agent.
- Try Sonnet for school/finance agents (cheaper) - only after evals show no quality loss.
- Rewrite public git history to remove the course codes that leaked before the privacy guard.
- Read-only Kalshi/Polymarket data for the betting agent.
