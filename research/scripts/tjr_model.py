"""Mechanical version of the 'sweep -> break of structure -> fair value gap' model
(as commonly described for TJR / ICT-style trading), on 5-minute bars.

SHORT setup (long is the mirror image):
 1. Liquidity level: previous day high (PDH)  [variant: also the 9:30-9:45 opening range high]
 2. Sweep: during the kill zone (9:30-11:30 ET) a bar trades ABOVE the level.
 3. Break of structure: within `bos_bars` bars after the sweep, a bar CLOSES below the
    most recent swing low (lowest low of the 3 bars before the sweep bar).
 4. Fair value gap: in the move down (from sweep bar to BOS bar), a 3-bar gap where
    bar[k-2].low > bar[k].high. Zone = [bar[k].high, bar[k-2].low].
 5. Entry: limit order when price retraces up to the FVG's lower edge (bar[k].high),
    must fill by 12:00 ET. Stop: sweep extreme + 0.02% buffer. Target: R-multiple or
    opposite liquidity (PDL). Otherwise exit at the close.
Conservative fills: if a bar touches both stop and target, the stop counts. If the entry
bar also touches the stop, it's a loss. Costs: 2 bps per side.
"""
import numpy as np, pandas as pd, itertools

BASE = "./data/"
SYMS = ["SPY", "QQQ", "IWM", "NVDA", "TSLA", "AMD", "META"]
COST = 0.0004
SPLIT = "2026-08-01"

d = pd.read_csv(BASE + "5minute.csv", parse_dates=["t"])
d = d[d.symbol.isin(SYMS)].copy()
d["t"] = d["t"].dt.tz_convert("America/New_York")
d["date"] = d.t.dt.strftime("%Y-%m-%d"); d["hm"] = d.t.dt.strftime("%H:%M")
days = {}
for (s, dt), g in d.groupby(["symbol", "date"]):
    g = g.sort_values("t").reset_index(drop=True)
    if len(g) >= 70 and g.hm.iloc[0] == "09:30":
        days[(s, dt)] = g
prev = {}
for s in SYMS:
    ds = sorted(dt for (x, dt) in days if x == s)
    for a, b in zip(ds, ds[1:]):
        prev[(s, b)] = (days[(s, a)].h.max(), days[(s, a)].l.min())

def trade_day(g, pdh, pdl, target="2R", bos_bars=6, use_or=False, kz_end="11:30"):
    o, h, l, c, hm = g.o.values, g.h.values, g.l.values, g.c.values, g.hm.values
    n = len(g)
    levels_hi, levels_lo = [pdh], [pdl]
    start = 1
    if use_or:
        levels_hi.append(h[:3].max()); levels_lo.append(l[:3].min()); start = 3
    for i in range(max(start, 3), n):
        if hm[i] > kz_end:
            break
        for side in (-1, 1):  # -1 short after sweep of highs, +1 long after sweep of lows
            if side == -1:
                lv = [x for x in levels_hi if h[i] > x and h[:i].max() <= x]  # first sweep of level
            else:
                lv = [x for x in levels_lo if l[i] < x and l[:i].min() >= x]
            if not lv:
                continue
            swing = l[i - 3:i].min() if side == -1 else h[i - 3:i].max()
            ext = h[i] if side == -1 else l[i]
            # look for BOS
            for j in range(i + 1, min(i + 1 + bos_bars, n)):
                ext = max(ext, h[j]) if side == -1 else min(ext, l[j])
                if (side == -1 and c[j] < swing) or (side == 1 and c[j] > swing):
                    # find FVG in leg i..j (most recent)
                    fvg = None
                    for k in range(j, i + 1, -1):
                        if side == -1 and l[k - 2] > h[k]:
                            fvg = h[k]; break
                        if side == 1 and h[k - 2] < l[k]:
                            fvg = l[k]; break
                    if fvg is None:
                        return None
                    stop = ext * (1 + 0.0002) if side == -1 else ext * (1 - 0.0002)
                    risk = abs(stop - fvg)
                    if risk <= 0:
                        return None
                    if target == "liq":
                        tp = pdl if side == -1 else pdh
                        if (side == -1 and tp >= fvg) or (side == 1 and tp <= fvg):
                            tp = fvg + side * 2 * risk
                    else:
                        tp = fvg + side * float(target[:-1]) * risk
                    # wait for retrace fill
                    for e in range(j + 1, n):
                        if hm[e] > "12:00":
                            return None
                        filled = (side == -1 and h[e] >= fvg) or (side == 1 and l[e] <= fvg)
                        if not filled:
                            continue
                        if (side == -1 and h[e] >= stop) or (side == 1 and l[e] <= stop):
                            return (-risk / fvg) - COST, -1.0
                        for x in range(e + 1, n):
                            if (side == -1 and h[x] >= stop) or (side == 1 and l[x] <= stop):
                                return (-risk / fvg) - COST, -1.0
                            if (side == -1 and l[x] <= tp) or (side == 1 and h[x] >= tp):
                                gain = abs(tp - fvg)
                                return gain / fvg - COST, gain / risk
                        pnl = side * (c[-1] - fvg)
                        return pnl / fvg - COST, pnl / risk
                    return None
            # sweep without BOS -> keep scanning later bars
    return None

def run(**kw):
    rows = []
    for (s, dt), g in days.items():
        if (s, dt) not in prev:
            continue
        r = trade_day(g, *prev[(s, dt)], **kw)
        if r:
            rows.append((dt, s, r[0], r[1]))
    return pd.DataFrame(rows, columns=["date", "sym", "ret", "R"])

def summ(t):
    if len(t) < 5:
        return f"n={len(t)}"
    tstat = t.R.mean() / t.R.std() * np.sqrt(len(t))
    return (f"n={len(t):>3} win={(t.R > 0).mean():>4.0%} avgR={t.R.mean():+.2f} "
            f"avg={t.ret.mean() * 1e4:+6.1f}bps t={tstat:+.2f}")

print(f"{len(days)} symbol-days, {min(k[1] for k in days)} .. {max(k[1] for k in days)}\n")
print(f"{'Variant':<44}{'TRAIN (Feb-Jul)':<56}{'TEST (Aug-Dec)'}")
grid = dict(target=["1R", "2R", "3R", "liq"], bos_bars=[3, 6, 12], use_or=[False, True])
res = []
for combo in itertools.product(*grid.values()):
    kw = dict(zip(grid, combo))
    t = run(**kw)
    a, b = t[t.date < SPLIT], t[t.date >= SPLIT]
    name = f"tgt={kw['target']} bos<={kw['bos_bars']}bars levels={'PDH/PDL+OR' if kw['use_or'] else 'PDH/PDL'}"
    print(f"{name:<44}{summ(a):<56}{summ(b)}")
    res.append((kw, t, a.R.mean() if len(a) else -9))
best = max(res, key=lambda x: x[2])
print(f"\nBest on TRAIN: {best[0]}")
t = best[1]; te = t[t.date >= SPLIT]
print("TEST by symbol:")
for s in SYMS:
    x = te[te.sym == s]
    if len(x): print(f"  {s:<5}{summ(x)}")
allt = pd.concat([r[1] for r in res])
print(f"\nAcross ALL 24 variants pooled: {summ(allt)}")
print(f"Variants with positive TEST avgR: {sum(1 for _, t, _ in res if t[t.date >= SPLIT].R.mean() > 0)}/24")
