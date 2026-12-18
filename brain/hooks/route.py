#!/usr/bin/env python3
"""UserPromptSubmit hook: point the coordinator at the right skill/agent for common asks.

Reads the hook JSON on stdin, prints a one-line hint (added to context) when a rule matches.
Local only, no network. Silent when nothing matches.
"""
import json
import re
import sys

RULES = [
    (r"\b(gpa|grade|grades|what if|whatif|how am i doing in)\b", "Use the /grades skill (live Canvas: grades, breakdown, whatif)."),
    (r"\b(briefing|morning|what'?s going on|catch me up|what do i need to know)\b", "Use the /briefing skill (school, money, investing agents in parallel)."),
    (r"\b(due|deadline|assignment|exam|quiz|canvas|syllabus|study)\b", "School question: check live Canvas (school agent / brain/school/canvas.py)."),
    (r"\b(budget|spend|spending|bill|balance|afford|savings|bank|card)\b", "Money question: finance agent; read live balances."),
    (r"\b(signal|dip|trade|stock|btc|spy|qqq|invest|portfolio|paper)\b", "Investing question: investing agent; any order needs the owner's explicit yes."),
    (r"\b(refresh|update) (the )?(app|hq|dashboard)\b", "Use the /refresh-hq skill."),
    (r"\b(remember|from now on|don'?t ever|never again|always do)\b", "Owner is stating a rule or fact: save it to brain/private/lessons.md or profile.md this turn."),
]

try:
    prompt = json.load(sys.stdin).get("prompt", "")
except ValueError:
    sys.exit(0)
# Only the owner's own words: skip background-agent reports and system notices, and look at the
# start of the message (long pastes and reports otherwise match everything).
if re.search(r"<task-notification|SYSTEM NOTIFICATION|<agent-message|Subagent hand-back", prompt):
    sys.exit(0)
prompt = prompt[:400].lower()
hints = [h for pat, h in RULES if re.search(pat, prompt)]
if hints:
    print("Router: " + " ".join(dict.fromkeys(hints)))
