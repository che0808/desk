---
name: briefing
description: The owner's daily briefing across school, money and investing. Use for "briefing", "morning", "what's going on", "what do I need to know", "catch me up".
---

Run these in parallel (they're independent), all read-only:
- School: `python3 brain/school/canvas.py upcoming 7`, `python3 brain/school/canvas.py missing`,
  `python3 brain/school/canvas.py grades`.
- Money: the finance agent (Agent tool, subagent_type `finance`) for balances, anything due in
  7 days and anything odd. Skip if the owner only has the near-empty Robinhood accounts and no new
  source is connected; just say "no bank connected yet".
- Investing: from `research/`, `mkdir -p ext` then `BOOST=1 python3 scripts/dip_signals.py`
  (daily signals) - full refresh only on Sundays or when asked.

Reply in this order, short:
1. **Needs you today** - deadlines within 48h, decisions, anything time-sensitive (with the time).
2. **School** - next 7 days, grade changes, missing work.
3. **Money** - balances, due soon, flags.
4. **Investing** - oil filter, BTC trend, dip rules firing, any action due (never place orders).
End with at most one suggested next step. If the Life HQ app should reflect this, run /refresh-hq.
