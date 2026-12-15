#!/usr/bin/env python3
"""Read-only Canvas reader for the school agent.

Usage:  python3 brain/school/canvas.py <command>
  courses              active courses with current grade
  upcoming [days]      assignments/quizzes/events due in the next N days (default 14)
  missing              missing submissions
  grades               current score per course
  assignments <id>     upcoming assignments for one course, with submission status
  json [days]          dashboard data as JSON

Setup:
  - School's Canvas host goes in brain/school/canvas_host.txt (e.g. myschool.instructure.com)
    or the CANVAS_HOST environment variable. The host is not secret.
  - The access token is NEVER stored in this repo. In a Claude cloud session it is saved as a
    network secret for that host and injected by the proxy. Running locally, set CANVAS_TOKEN.

This script only sends GET requests. It cannot submit, post or change anything.
"""
import json, os, re, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TZ = ZoneInfo(os.environ.get("OWNER_TZ", "America/New_York"))

HERE = os.path.dirname(os.path.abspath(__file__))


def host():
    h = os.environ.get("CANVAS_HOST")
    if not h:
        p = os.path.join(HERE, "canvas_host.txt")
        if os.path.exists(p):
            h = open(p).read().strip()
    if not h:
        sys.exit("Canvas isn't connected yet: no host set (brain/school/canvas_host.txt).")
    return re.sub(r"^https?://", "", h).strip("/")


def get(path, params=None):
    """GET every page of a Canvas API list (or a single object)."""
    url = f"https://{host()}/api/v1/{path}"
    if params:
        url += "?" + "&".join(f"{k}={v}" for k, v in params)
    # In the cloud the proxy replaces this placeholder with the saved token.
    token = os.environ.get("CANVAS_TOKEN", "proxy-injected")
    out = []
    while url:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
                link = r.headers.get("Link", "")
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"Canvas refused access ({e.code}): the access token is missing or expired.")
            raise
        if not isinstance(data, list):
            return data
        out += data
        m = re.search(r'<([^>]+)>;\s*rel="next"', link)
        url = m.group(1) if m else None
    return out


def when(s):
    if not s:
        return "no date"
    d = datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(TZ)
    return d.strftime("%a %b %d %I:%M%p")


def courses():
    cs = get("courses", [("enrollment_state", "active"), ("include[]", "total_scores"), ("per_page", "100")])
    return [c for c in cs if c.get("name")]


def cmd_courses(_):
    for c in courses():
        e = (c.get("enrollments") or [{}])[0]
        score = e.get("computed_current_score")
        grade = e.get("computed_current_grade") or ""
        print(f"{c['id']:>8}  {c.get('course_code',''):<14} {c['name']}"
              + (f"  [{score}% {grade}]" if score is not None else ""))


def cmd_grades(_):
    for c in courses():
        e = (c.get("enrollments") or [{}])[0]
        s = e.get("computed_current_score")
        print(f"{c.get('course_code') or c['name']:<20} {'-' if s is None else f'{s}%':>7} {e.get('computed_current_grade') or ''}")


def cmd_upcoming(args):
    days = int(args[0]) if args else 14
    now = datetime.now(timezone.utc)
    items = get("planner/items", [("start_date", now.strftime("%Y-%m-%dT%H:%M:%SZ")),
                                  ("end_date", (now + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")),
                                  ("per_page", "100")])
    if not items:
        print(f"Nothing due in the next {days} days.")
    for it in sorted(items, key=lambda i: i.get("plannable_date") or ""):
        p = it.get("plannable") or {}
        sub = it.get("submissions") or {}
        status = "done" if isinstance(sub, dict) and (sub.get("submitted") or sub.get("graded")) else \
                 "MISSING" if isinstance(sub, dict) and sub.get("missing") else "to do"
        pts = p.get("points_possible")
        print(f"{when(it.get('plannable_date')):<20} {status:<8} {it.get('context_name','')[:22]:<22} "
              f"{it.get('plannable_type','')[:10]:<10} {p.get('title') or p.get('name')}"
              + (f" ({pts:g} pts)" if isinstance(pts, (int, float)) else ""))


def cmd_missing(_):
    ms = get("users/self/missing_submissions", [("include[]", "course"), ("filter[]", "submittable"), ("per_page", "100")])
    if not ms:
        print("No missing work.")
    for a in ms:
        print(f"{when(a.get('due_at')):<20} {(a.get('course') or {}).get('course_code',''):<14} {a.get('name')} "
              f"({a.get('points_possible') or 0:g} pts)")


def cmd_assignments(args):
    if not args:
        sys.exit("usage: assignments <course_id>  (ids from: courses)")
    for a in get(f"courses/{args[0]}/assignments", [("bucket", "upcoming"), ("include[]", "submission"),
                                                     ("order_by", "due_date"), ("per_page", "100")]):
        s = a.get("submission") or {}
        print(f"{when(a.get('due_at')):<20} {s.get('workflow_state','-'):<12} {a.get('name')} "
              f"({a.get('points_possible') or 0:g} pts)")


def cmd_json(args):
    """Everything the dashboard needs, as JSON (courses, grades, next N days, missing)."""
    days = int(args[0]) if args else 21
    now = datetime.now(timezone.utc)
    cs = []
    for c in courses():
        e = (c.get("enrollments") or [{}])[0]
        code = c.get("course_code") or ""
        if not re.match(r"^[A-Z]{2,5}\d{3}", code):   # skip non-class hubs (advising, career services...)
            continue
        short = code.split("_")[0]
        cs.append({"id": c["id"], "code": short, "name": re.sub(r"^\S+ \S+ ", "", c["name"]).split(" - ")[0],
                   "score": e.get("computed_current_score"), "grade": e.get("computed_current_grade")})
    names = {str(c["id"]): c["code"] for c in cs}
    items = get("planner/items", [("start_date", (now - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")),
                                  ("end_date", (now + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")),
                                  ("per_page", "100")])
    up = []
    for it in items:
        p = it.get("plannable") or {}
        sub = it.get("submissions") or {}
        done = isinstance(sub, dict) and bool(sub.get("submitted") or sub.get("graded"))
        up.append({"due": it.get("plannable_date"), "course": names.get(str(it.get("course_id")), it.get("context_name", "")),
                   "type": it.get("plannable_type"), "title": p.get("title") or p.get("name"),
                   "points": p.get("points_possible"), "done": done,
                   "missing": isinstance(sub, dict) and bool(sub.get("missing"))})
    ms = get("users/self/missing_submissions", [("include[]", "course"), ("filter[]", "submittable"), ("per_page", "100")])
    miss = [{"due": a.get("due_at"), "course": (a.get("course") or {}).get("course_code", "").split("_")[0],
             "title": a.get("name"), "points": a.get("points_possible")} for a in ms]
    print(json.dumps({"as_of": now.isoformat(timespec="seconds"), "courses": cs,
                      "upcoming": sorted(up, key=lambda u: u["due"] or ""), "missing": miss}, indent=1))


CMDS = {"json": cmd_json, "courses": cmd_courses, "grades": cmd_grades, "upcoming": cmd_upcoming,
        "missing": cmd_missing, "assignments": cmd_assignments}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        print(__doc__)
        sys.exit(0)
    CMDS[sys.argv[1]](sys.argv[2:])
