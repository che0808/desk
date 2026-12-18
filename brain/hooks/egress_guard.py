#!/usr/bin/env python3
"""PreToolUse guard on Bash/WebFetch: enforce hard rules at the network edge.

1. DENY any write to Canvas (the proxy attaches the owner's token to every request to the Canvas host,
   so a POST/PUT/PATCH/DELETE would act as the owner: hard rule 2).
2. ASK when one command both reads private brain data and uses a network tool (exfiltration shape).
3. DENY cloud metadata / private-range IPs (SSRF).
4. ASK before installing packages (no untrusted installs).
Fails closed (settings: onFailure block). Pattern guard, not a sandbox: it raises the bar.
"""
import json
import re
import sys

CANVAS = re.compile(r"instructure\.com|canvas_host", re.I)
WRITE = re.compile(r"-X\s*['\"]?(POST|PUT|PATCH|DELETE)|--request\s+(POST|PUT|PATCH|DELETE)|--data\b|--data-\w+|\s-d\s|"
                   r"\s-F\s|--form\b|--upload-file|requests\.(post|put|patch|delete)|"
                   r"method\s*=\s*['\"](POST|PUT|PATCH|DELETE)", re.I)
PRIVATE = re.compile(r"/private/|brain-data|canvas\.json|profile\.md|lessons\.md")
NET = re.compile(r"\b(curl|wget|nc|ncat|scp|rsync|ssh)\b|requests\.|urllib|http\.client|fetch\(|socket\.")
SSRF = re.compile(r"169\.254\.169\.254|metadata\.google|\b(10|127)\.\d+\.\d+\.\d+|\b192\.168\.\d+\.\d+|\b172\.(1[6-9]|2\d|3[01])\.\d+\.\d+")
INSTALL = re.compile(r"\b(pip3?|uv)\s+install\b|\bnpm\s+(i|install|add)\b|\bnpx\s+(-y\s+)?[a-z@]|\buvx\b|\byarn\s+add\b|\bcurl\b[^|]*\|\s*(ba)?sh")
READONLY = re.compile(r"^\s*(grep|rg|cat|head|tail|less|wc|ls|sed -n|awk|git (diff|log|show|grep|status))\b")
GIT_SAFE = re.compile(r"^\s*(cd [^;&]+&&\s*)?git\s+(push|pull|fetch|clone|commit)\b")


def decide(tool, inp):
    text = inp.get("command", "") if tool == "Bash" else inp.get("url", "") + " " + inp.get("prompt", "")
    if tool == "Bash" and GIT_SAFE.search(text) and not CANVAS.search(text):
        return None
    readonly = tool == "Bash" and READONLY.search(text) and not NET.search(text)
    if CANVAS.search(text) and WRITE.search(text) and not readonly:
        return "deny", "Hard rule 2: no writes to Canvas (POST/PUT/PATCH/DELETE or form data). Canvas is read-only for the brain; draft it and let the owner submit."
    if SSRF.search(text):
        return "deny", "Blocked request to a cloud-metadata or private-network address."
    if tool == "Bash" and PRIVATE.search(text) and NET.search(text) and "sync.sh" not in text:
        return "ask", "This command reads private brain data AND uses a network tool. Confirm it isn't sending personal data anywhere."
    if tool == "Bash" and INSTALL.search(text):
        return "ask", "Package install: confirm the package is trusted (no untrusted installs)."
    return None


def main():
    try:
        hook = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return 0
    d = decide(hook.get("tool_name", "Bash"), hook.get("tool_input") or {})
    if d:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": d[0], "permissionDecisionReason": d[1]}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
