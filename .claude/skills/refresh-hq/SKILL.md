---
name: refresh-hq
description: Refresh the owner's Life HQ dashboard app with current school, money and investing data. Use after a briefing, when the owner says the app is stale, or on a scheduled run.
---

The app: private claude.ai artifact, slug `14b934cd-d305-4764-b44f-7c7e37469f70`.
The repo is PUBLIC: everything below writes only to gitignored `private/` folders. Never commit them.

1. School: `python3 brain/school/canvas.py json > brain/school/private/canvas.json`
2. Money: finance agent rewrites `brain/finance/private/snapshot.json` (skip if nothing new is
   connected; the old file stays).
3. Investing: investing agent rewrites `brain/investing/private/state.json` (from `research/`:
   `mkdir -p ext`, refresh prices, signals, dip_signals, paper_log; no commits, no orders).
4. `python3 brain/app/build_snapshot.py`
5. Read the db doc `hq/snapshot` with db_get to get its version, then db_write op `set` with
   `ifVersion` and the JSON from `brain/app/private/snapshot.json`. Shorten long text fields
   (meanings, notes) to one plain sentence each.
6. Never write to `hq_todos/*` or `hq_money/plan`: those are the owner's own entries.
Reply with one line: what changed since the last snapshot.
