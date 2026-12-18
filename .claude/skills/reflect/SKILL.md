---
name: reflect
description: Self-improvement and memory upkeep for the brain. Use for "reflect", "clean up memory", "what have you learned", "improve yourself", at the end of a big session, or weekly.
---

# Reflect: turn what happened into better rules and cleaner memory

Private files only (`brain/**/private/`); never put personal data in committed files.

1. **Read** `brain/private/profile.md`, `brain/private/lessons.md`, `brain/private/handoff.md`,
   `brain/log/private/log.md`, and each agent's `brain/<area>/private/notes.md` if present.
2. **Harvest** from this session: corrections the owner made, facts they stated, decisions, things
   that took several tries. Owner-stated facts and direct corrections: save now (profile or lessons).
   Anything you inferred: list it as a *proposal* and save only after the owner says yes.
3. **Consolidate**: merge duplicate lessons, mark stale facts (dated), keep `lessons.md` under ~40
   lines and the log one line per event. Move resolved items out of `handoff.md`.
4. **Promote**: a lesson that applies to every session and has held for a while becomes a line in
   `CLAUDE.md` or the right agent file (public: wording must contain no personal data). A rule that
   must never be broken becomes a hook in `.claude/settings.json` instead. Show the diff to the owner
   before committing changes to CLAUDE.md, agents, or hooks.
5. **Check health**: `python3 brain/context.py` runs clean; cached data ages (refresh if > 3 days:
   `/refresh-hq`); hooks valid (`jq . .claude/settings.json`).
6. **Rewrite** `brain/private/handoff.md` (in progress / waiting on owner / next up), then
   `bash brain/sync.sh push`.
7. Report in 5 lines max: what was saved, what is proposed (needs a yes), what is stale.
