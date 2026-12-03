"""Opening Range Breakout backtest on SPY 5-minute bars (regular hours).

Rules:
  - Opening range (OR) = high/low of the first N minutes (5, 15 or 30).
  - Entry: first 5-min bar that CLOSES above OR high (long) or below OR low (short);
    enter at that bar's close. One trade per day max.
  - Stop: opposite side of the OR (or OR midpoint, variant).
  - Exit: profit target at k * risk (R), or end of day (last bar close) if neither hit.
  - If a bar touches both stop and target, assume the STOP hit first (conservative).
  - Costs: $0.02/share round trip (spread + slippage), charged against every trade.
Sizing for the equity curve: risk 1% of equity per trade.
"""
import json, glob, sys
from collections import defaultdict, OrderedDict

DIR = "/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/"
COST = 0.02  # $/share round trip

bars = {}
for f in glob.glob(DIR + "mcp-agent-get_equity_historicals-*.txt"):
    d = json.load(open(f))
    for r in d["data"]["results"]:
        for b in r["bars"]:
            if b.get("interpolated"):
                continue
            bars[b["begins_at"]] = b
days = OrderedDict()
for t in sorted(bars):
    b = bars[t]
    days.setdefault(t[:10], []).append(
        (float(b["open_price"]), float(b["high_price"]), float(b["low_price"]), float(b["close_price"])))
days = OrderedDict((k, v) for k, v in days.items() if len(v) >= 40)  # drop broken days

def run(or_bars, target_r, stop_mode, direction="both", dates=None):
    trades = []
    for day, bs in days.items():
        if dates and not (dates[0] <= day < dates[1]):
            continue
        orh = max(b[1] for b in bs[:or_bars]); orl = min(b[2] for b in bs[:or_bars])
        pos = None
        for i in range(or_bars, len(bs)):
            o, h, l, c = bs[i]
            if pos is None:
                if i == len(bs) - 1:
                    break
                side = 0
                if c > orh and direction in ("both", "long"): side = 1
                elif c < orl and direction in ("both", "short"): side = -1
                if side:
                    entry = c
                    stop = (orl if side == 1 else orh) if stop_mode == "range" else (orh + orl) / 2
                    risk = abs(entry - stop)
                    if risk <= 0.05:
                        break
                    tgt = entry + side * target_r * risk if target_r else None
                    pos = (side, entry, stop, risk, tgt)
                continue
            side, entry, stop, risk, tgt = pos
            hit_stop = (l <= stop) if side == 1 else (h >= stop)
            hit_tgt = tgt is not None and ((h >= tgt) if side == 1 else (l <= tgt))
            exitp = None
            if hit_stop: exitp = stop
            elif hit_tgt: exitp = tgt
            elif i == len(bs) - 1: exitp = c
            if exitp is not None:
                pnl = side * (exitp - entry) - COST
                trades.append((day, pnl / risk))
                break
    return trades

def stats(trades):
    if not trades:
        return None
    rs = [r for _, r in trades]
    wins = [r for r in rs if r > 0]; losses = [r for r in rs if r <= 0]
    eq = 1.0; peak = 1.0; mdd = 0
    for r in rs:
        eq *= 1 + 0.01 * r; peak = max(peak, eq); mdd = max(mdd, 1 - eq / peak)
    return dict(n=len(rs), win=len(wins) / len(rs), avgw=sum(wins) / max(len(wins), 1),
                avgl=sum(losses) / max(len(losses), 1), exp=sum(rs) / len(rs),
                ret=eq - 1, mdd=mdd)

def fmt(name, s):
    return (f"{name:<34} n={s['n']:>3}  win={s['win']:.0%}  avgW={s['avgw']:+.2f}R  "
            f"avgL={s['avgl']:+.2f}R  exp={s['exp']:+.3f}R  ret@1%={s['ret']:+.1%}  maxDD={s['mdd']:.1%}")

dl = list(days)
print(f"Data: {dl[0]} to {dl[-1]}, {len(dl)} trading days\n")
first, last = days[dl[0]][0][0], days[dl[-1]][-1][3]
print(f"SPY buy & hold over period: {last / first - 1:+.1%}\n")

results = []
for orm, ob in [(5, 1), (15, 3), (30, 6)]:
    for tr in [1, 2, 3, None]:
        for sm in ["range", "mid"]:
            name = f"OR{orm}m tgt={'EOD' if tr is None else str(tr)+'R'} stop={sm}"
            s = stats(run(ob, tr, sm))
            results.append((name, s, (ob, tr, sm)))
for name, s, _ in results:
    print(fmt(name, s))

# Robustness: split the period in half and check the best variant in each half
mid = dl[len(dl) // 2]
best = max(results, key=lambda x: x[1]["exp"])
print(f"\nBest variant on full period: {best[0]}")
ob, tr, sm = best[2]
print(fmt("  first half  (" + dl[0] + "→)", stats(run(ob, tr, sm, dates=(dl[0], mid)))))
print(fmt("  second half (" + mid + "→)", stats(run(ob, tr, sm, dates=(mid, "9999")))))
print(fmt("  longs only", stats(run(ob, tr, sm, "long"))))
print(fmt("  shorts only", stats(run(ob, tr, sm, "short"))))

# Also: how many variants are positive at all?
pos = sum(1 for _, s, _ in results if s["exp"] > 0)
print(f"\n{pos}/{len(results)} variants had positive expectancy after costs.")

# Monthly breakdown for the classic 15m / 2R / range-stop
print("\nMonthly R for classic setup (OR15m, 2R target, stop at other side of range):")
m = defaultdict(float); mc = defaultdict(int)
for d, r in run(3, 2, "range"):
    m[d[:7]] += r; mc[d[:7]] += 1
print("  " + "  ".join(f"{k}:{v:+.1f}R({mc[k]})" for k, v in m.items()))
