# Findings register

One row per meaningful finding. Status tags: see README.md. Score = benefit x confidence / (cost x risk), each 1-5.
Full source text lives in the knowledge base (`python3 brain/kb.py "<words>"`).

## Implemented in rounds 1-2 (2026-12-18)
| ID | Finding | Source | Status | Where |
|---|---|---|---|---|
| F01 | SessionStart plain stdout becomes context; use it to load memory every session | code.claude.com/docs/en/hooks | VERIFIED, IMPLEMENTED | brain/context.py |
| F02 | PreCompact stdout steers the compaction summary (not context); exit 2 blocks compaction | hooks docs | VERIFIED, IMPLEMENTED | settings.json |
| F03 | "CLAUDE.md advises, hooks enforce": put must-never-break rules in hooks | Claude Code best practices | VERIFIED, IMPLEMENTED | money_guard.sh, privacy.py |
| F04 | Repo hooks do not run in multi-repo sessions or project threads | cloud-environments docs | VERIFIED; mitigated by CLAUDE.md fallback | CLAUDE.md |
| F05 | Corrections -> lessons file -> periodic promotion to rules (self-improving CLAUDE.md) | community repos, talks | CLAIMED, IMPLEMENTED | lessons.md, /reflect |
| F06 | Skill auto-activation via prompt-submit hook + rules | infrastructure-showcase repo | CLAIMED, IMPLEMENTED | brain/hooks/route.py |
| F07 | Deterministic steps belong in scripts, not prose | skills best practices | VERIFIED, VALIDATED (16 tests) | brain/school/gpa.py |
| F08 | Evals: start with 20-50 tasks from real failures; code graders; pass^k for hard rules | Anthropic "Demystifying evals" | VERIFIED, IMPLEMENTED (19 cases) | evals/ |
| F09 | Learning science: retrieval practice, spacing, interleaving, worked->faded examples | Dunlosky 2013, Cepeda 2008 | VERIFIED, IMPLEMENTED | brain/school/PLAYBOOK.md |
| F10 | Backtest overfitting: deflated Sharpe, PBO, t>3, MinTRL | Bailey & Lopez de Prado; Harvey-Liu-Zhu | VERIFIED, IMPLEMENTED | brain/investing/STANDARD.md |
| F11 | Save every agent report; index it; load index at start | owner request; memory research | IMPLEMENTED | capture.py, INDEX.md |
| F12 | Local BM25 search makes "check before re-research" cheap (0.06s) | E1 | IMPLEMENTED | brain/kb.py |
| F13 | Public-repo leak guard enforced at commit time | E2 incident (course codes in evals) | IMPLEMENTED, tested both ways | brain/privacy.py |

## Rejected (with reason)
| Idea | Why rejected |
|---|---|
| Install claude-mem / hosted memory services | Sends private data to third parties |
| Vector DB at current scale (~20 docs) | BM25 is enough; revisit past ~500 docs or when keyword misses show up in retrieval tests |
| Downgrade subagents to smaller models | Owner prioritizes quality; revisit with cost data from evals |

## Round 3 (in progress)
Five research agents: memory/self-improvement, agent frameworks, accuracy/verification, context/efficiency, MCP/tools/security.
