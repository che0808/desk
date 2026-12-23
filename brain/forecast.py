#!/usr/bin/env python3
"""The brain's scorecard: write predictions down before the answer is known, then find out how good they were.

  forecast.py add <area> "<claim>" <chance %> <check-by YYYY-MM-DD> [--market 55] [--why "..."]
  forecast.py close <id> <yes|no> [--closing 60]     record what happened (and the market's last price)
  forecast.py due                                    predictions whose date has passed
  forecast.py score [area]                           calibration, and whether it beat the market
  forecast.py odds -110 -110                         fair chances once the bookmaker's cut is removed
  forecast.py stake <chance %> <american odds> <bankroll>   expected value and a quarter-Kelly cap (paper sizing)

Works for every area: a grade, a sale, a launch, a game, a market. Paper only: it never places anything.
"""
import json
import math
import sys
from datetime import date
from pathlib import Path

FILE = Path(__file__).resolve().parent / "private" / "forecasts.json"


def load():
    return json.loads(FILE.read_text()) if FILE.exists() else []


def save(rows):
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps(rows, indent=1))


def pct(s):
    v = float(str(s).rstrip("%"))
    if not 0 < v < 100:
        raise ValueError("a chance must be between 0 and 100, never certain")
    return v / 100


def implied(american):
    a = float(american)
    if abs(a) < 100:
        raise ValueError("American odds are -100 or lower, or +100 or higher")
    return -a / (-a + 100) if a < 0 else 100 / (a + 100)


def fair(*odds):
    """Remove the bookmaker's cut with the power method, which does not flatter longshots."""
    p = [implied(o) for o in odds]
    lo, hi = 0.2, 5.0
    for _ in range(80):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if sum(x**k for x in p) > 1 else (lo, k)
    return [x**k for x in p], sum(p) - 1


def stake(p, american, bankroll, fraction=.25):
    win = 1 / implied(american) - 1
    ev = p * win - (1 - p)
    return ev, max(0.0, ev / win) * fraction * bankroll


def score(rows):
    done = [r for r in rows if r.get("result") is not None]
    if not done:
        return None
    brier = lambda key, rs: sum((r[key] - r["result"]) ** 2 for r in rs) / len(rs)
    out = dict(n=len(done), brier=brier("p", done), guess_50=.25, buckets=[])
    for lo in range(0, 100, 20):
        b = [r for r in done if lo <= r["p"] * 100 < lo + 20]
        if b:
            out["buckets"].append((f"{lo}-{lo + 20}%", len(b), sum(r["p"] for r in b) / len(b), sum(r["result"] for r in b) / len(b)))
    priced = [r for r in done if r.get("market")]
    if priced:
        d = [(r["market"] - r["result"]) ** 2 - (r["p"] - r["result"]) ** 2 for r in priced]
        m = sum(d) / len(d)
        sd = math.sqrt(sum((x - m) ** 2 for x in d) / max(len(d) - 1, 1))
        out["market"] = dict(n=len(d), better_by=m, t=m / (sd / math.sqrt(len(d))) if sd else 0.0)
    closing = [r for r in rows if r.get("market") and r.get("closing")]
    if closing:   # did the price move toward our number after we wrote it down?
        moves = [(r["closing"] - r["market"]) * (1 if r["p"] > r["market"] else -1) for r in closing]
        out["closing"] = dict(n=len(moves), avg=sum(moves) / len(moves), right=sum(x > 0 for x in moves) / len(moves))
    return out


def flag(args, name):
    return args[args.index(name) + 1] if name in args else None


def main(a):
    rows = load()
    try:
        if a[0] == "add":
            p, by = pct(a[3]), date.fromisoformat(a[4])
            m = flag(a, "--market")
            rows.append(dict(id=max([r["id"] for r in rows], default=0) + 1, made=str(date.today()), area=a[1], claim=a[2], p=p, by=str(by),
                             market=pct(m) if m else None, why=flag(a, "--why"), result=None))
            save(rows)
            print(f"#{rows[-1]['id']} saved: {p:.0%} that {a[2]} (check {by})")
        elif a[0] == "close":
            r = next(r for r in rows if r["id"] == int(a[1]))
            if r["result"] is not None:
                raise ValueError(f"#{a[1]} is already closed")
            r["result"], c = {"yes": 1, "no": 0}[a[2]], flag(a, "--closing")
            r["closing"] = pct(c) if c else None
            save(rows)
            print(f"#{r['id']} closed {a[2]}: said {r['p']:.0%}")
        elif a[0] == "due":
            due = [r for r in rows if r["result"] is None and r["by"] <= str(date.today())]
            print("\n".join(f"#{r['id']} [{r['area']}] {r['claim']} (said {r['p']:.0%}, due {r['by']})" for r in due) or "Nothing due.")
        elif a[0] == "score":
            s = score([r for r in rows if len(a) < 2 or r["area"] == a[1]])
            if not s:
                print("No finished predictions yet.")
                return 0
            print(f"{s['n']} finished. Average miss {s['brier']:.3f} (0 is perfect, always saying 50% gives 0.250)")
            for b, n, said, was in s["buckets"]:
                print(f"  said {b}: {n} times, average {said:.0%}, happened {was:.0%}")
            if "market" in s:
                k = s["market"]
                print(f"  against the market on {k['n']}: {'better' if k['better_by'] > 0 else 'worse'} by {abs(k['better_by']):.3f} (t {k['t']:.1f})"
                      + ("" if k["n"] >= 200 and k["t"] > 2 else ". Not proof: want 200+ and t above 2"))
            if "closing" in s:
                print(f"  price later moved our way {s['closing']['right']:.0%} of {s['closing']['n']} times, {s['closing']['avg'] * 100:+.1f} points on average")
        elif a[0] == "odds":
            f, cut = fair(*a[1:])
            print("fair: " + ", ".join(f"{o} -> {x:.1%}" for o, x in zip(a[1:], f)) + f"; bookmaker's cut {cut:.1%}")
        elif a[0] == "stake":
            ev, s = stake(pct(a[1]), a[2], float(a[3]))
            print(f"{ev * 100:+.1f} cents expected per $1. " + (f"Cap ${s:.2f} (quarter Kelly), on paper." if s else "No bet."))
        else:
            raise IndexError
    except (IndexError, StopIteration):
        print(__doc__)
        return 1
    except (ValueError, KeyError) as e:
        print(f"Not saved: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["help"]))
