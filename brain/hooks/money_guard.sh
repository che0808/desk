#!/usr/bin/env bash
# PreToolUse hook for every order/cancel/exercise tool: always stop and ask the owner (hard rule 1).
cat >/dev/null
echo '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"Money action: hard rule 1 needs the owner'"'"'s explicit yes for this exact action."}}'
