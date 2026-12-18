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

## Implemented in round 3 (2026-12-18)
Five research agents: memory/self-improvement, agent frameworks, accuracy/verification, context/efficiency, MCP/tools/security.
| ID | Finding | Source | Status | Where |
|---|---|---|---|---|
| F14 | Verify with something external (re-read the source, run code); asking a model to re-check its own answer without new info makes it worse | Huang et al. 2023 (arXiv 2310.01798); CoVe; PAL | VERIFIED (papers), IMPLEMENTED | CLAUDE.md "Every number has a source", agent Grounding blocks |
| F15 | Memory as itemized lessons with helpful/harmful counters; edit items, never rewrite the whole file (rewrites collapse context) | ACE (arXiv 2510.04618) | CLAIMED, IMPLEMENTED | brain/lessons.py |
| F16 | Store selectively, mark items wrong/superseded, retrieve few (k=1-3); "add everything" can be worse than nothing | Xiong et al. 2025; ReasoningBank; Zep | CLAIMED, IMPLEMENTED | kb.py status weights, --mark |
| F17 | Lethal trifecta (private data + untrusted text + a way out). Network secret is injected on every HTTP method, so a prompt-injected write to the school site was possible | Willison; own audit | VERIFIED (own audit), IMPLEMENTED + 10 tests | brain/hooks/egress_guard.py |
| F18 | About half of a long session's cost was full prompt-cache rebuilds (model switches, resuming next day) | own transcript cost audit | VERIFIED (own data), IMPLEMENTED as rule | CLAUDE.md coordinator rules |
| F19 | Lead on the strong model + research workers on Sonnet beat a single agent by 90% on Anthropic's research eval, at ~15x tokens | Anthropic multi-agent research post | CLAIMED, IMPLEMENTED; awaiting own validation | .claude/agents/researcher.md |
| F20 | Compacting earlier (200k window) keeps average context smaller and cheaper | context-engineering report | THEORETICAL, IMPLEMENTED; awaiting validation | settings.json env |
| F21 | Suffix stemming lifts keyword retrieval | E5 | VALIDATED (recall@1 0.56 -> 0.72, n=18) | brain/kb.py |
| F22 | Grader bugs look like agent failures; read transcripts before blaming the agent | Anthropic "Demystifying evals"; E2 | VERIFIED (2 of 2 E2 failures were grader bugs) | evals/run.py, cases.json |

## Rejected in round 3
| Idea | Why rejected |
|---|---|
| Adopt LangGraph / CrewAI / AutoGen / OpenAI Agents SDK | Claude Code already gives the loop, tools and hooks; copy patterns (approval records, output guardrails, stuck detector), not code |
| Vector memory / knowledge graph (Zep, mem0) | Third-party data exposure; BM25 recall@3 already 0.89 at our size |
| Self-critique loops ("review your answer") | Makes answers worse without new information (F14) |
