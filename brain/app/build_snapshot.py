#!/usr/bin/env python3
"""Merge each agent's private data into the one snapshot the Life HQ app reads.

Inputs (gitignored, written by the agents):
  brain/school/private/canvas.json      python3 brain/school/canvas.py json
  brain/finance/private/snapshot.json   finance agent
  brain/investing/private/state.json    investing agent
Output: brain/app/private/snapshot.json, written into the app's database (doc hq/snapshot)
by the coordinator with db_write. Personal data never gets committed: this repo is public.
"""
import json, os
from datetime import datetime, timezone

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(p):
    p = os.path.join(R, p)
    return json.load(open(p)) if os.path.exists(p) else None

school = load("school/private/canvas.json") or {}
fin = load("finance/private/snapshot.json") or {}
inv = load("investing/private/state.json") or {}

accts = fin.get("accounts") or []
finance = {
    "as_of": fin.get("as_of"),
    "net_worth": fin.get("net_worth"),
    "accounts": [{"name": a.get("name"), "type": a.get("type"), "balance": a.get("balance")} for a in accts],
    "card": fin.get("card"),
    "spending": fin.get("spending"),
    "upcoming": fin.get("upcoming") or [],
    "flags": fin.get("flags") or [],
    "connected": {"bank": any(a.get("type") == "bank" for a in accts),
                  "card": any(a.get("type") == "card" for a in accts)},
}
snap = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "school": {k: school.get(k) for k in ("as_of", "courses", "upcoming", "missing")},
        "finance": finance, "investing": inv}
os.makedirs(os.path.join(R, "app/private"), exist_ok=True)
out = os.path.join(R, "app/private/snapshot.json")
json.dump(snap, open(out, "w"), separators=(",", ":"))
print(out, os.path.getsize(out), "bytes")
