# The Brain: blueprint

One coordinator plus specialist agents, each owning one area of life. `CLAUDE.md` (repo root)
holds the coordinator's instructions and the hard rules; `.claude/agents/*.md` define each agent.

## Why it's built in this repo first

Everything an agent knows lives in plain files here: instructions, notes, scripts, data.
- **Now:** open a Claude Code session on this repo (claude.ai/code or the Claude app) and talk
  to the Brain. Scheduled tasks wake it up on their own.
- **Later (the app):** a small app built on Anthropic's Agent SDK loads these same agent files
  and adds a dashboard, phone access and push notifications. Nothing built now is thrown away.

## Agents

| Phase | Agent | Data source | Status |
|---|---|---|---|
| 1 | `school` | Canvas API (read-only) via `brain/school/canvas.py` | Built; needs Canvas host + access token |
| 1 | `investing` | `research/` (156 batches, signals, paper log), broker positions | Built |
| 1 | `finance` | Broker connection: bank, card, brokerage (read-only) | Built |
| 2 | `betting` | Sports odds + Kalshi/Polymarket; Up/Down Desk logger in `logger/` | Built, paper only |
| 2 | `life` | Calendar, reminders, goals | Built; no calendar connected |
| 2 | `builder`, `business`, `clipping`, `games` | Skills and handbooks per field | Built; drafts only |
| 2 | `critic` | Whatever it is handed (read-only) | Built |
| 3 | The app | Agent SDK + dashboard + phone notifications | Planned |

## Shared rules

Nothing involving money or school happens without the owner's explicit yes, each time.
Agents read, plan, prepare and recommend. Full list in `CLAUDE.md`.

## Scheduled runs (planned)

- Daily morning briefing: school deadlines, money due, investing signals.
- Weekday ~3:40pm ET: dip-rule check (investing).
- Sunday: weekly investing run + paper log (already running as a scheduled task).

## Notes files

This repo is PUBLIC. Personal facts go in gitignored `brain/<agent>/private/` (they do not survive
a new cloud session until a private storage repo is added). `notes.md` holds only non-personal setup.
Never commit tokens, passwords or account numbers.
