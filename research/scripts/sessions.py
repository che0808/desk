"""Overnight / session tests on 24-hour 5-minute data (SPY, QQQ, IWM; Feb 23 - Dec 2 2026). Times ET.
Sessions for trading day D:  POST = D-1 16:00-20:00, ASIA = D-1 20:00 - D 02:00, LONDON = D 02:00-05:00,
PRE = D 04:00-09:30 (pre-market), NY = D 09:30-16:00.
1) Which session carries the returns?  2) Does an earlier session predict the NY session?
3) TJR model with real session liquidity (Asia/London/pre-market/prior-day highs & lows).
4) Pre-market high/low breakout.   Train Feb-Jul, Test Aug-Dec. Costs 2 bps/side.
"""
import numpy as np, pandas as pd
BASE = "./data/"
d = pd.read_csv(BASE + "5min_24h.csv", parse_dates=["t"])
d["t"] = d.t.dt.tz_convert("America/New_York")
d["hm"] = d.t.dt.strftime("%H:%M")
# assign each bar to a trading day: bars at/after 16:00 belong to the NEXT weekday
nd = d.t.dt.normalize()
after = d.hm >= "16:00"
td = nd + pd.to_timedelta(np.where(after, 1, 0), unit="D")
td = td + pd.to_timedelta(np.where(td.dt.dayofweek == 5, 2, np.where(td.dt.dayofweek == 6, 1, 0)), unit="D")
d["day"] = td.dt.strftime("%Y-%m-%d")
def sess(hm, aft):
    if aft: return "POST" if hm < "20:00" else "ASIA"
    if hm < "02:00": return "ASIA"
    if hm < "04:00": return "LONDON"
    if hm < "05:00": return "LONDON_PRE"
    if hm < "09:30": return "PRE"
    return "NY"
d["sess"] = [sess(h, a) for h, a in zip(d.hm, after)]
SPLIT = "2026-08-01"; COST = 0.0004
days = {k: g.sort_values("t").reset_index(drop=True) for k, g in d.groupby(["symbol", "day"])}

# ---------- 1 & 2: session returns ----------
rec = []
for (s, day), g in days.items():
    ny = g[g.sess == "NY"]
    if len(ny) < 70: continue
    def span(mask):
        x = g[mask]
        return (x.c.iloc[-1] / x.o.iloc[0] - 1) if len(x) else np.nan
    rec.append(dict(sym=s, day=day,
        POST=span(g.sess == "POST"), ASIA=span(g.sess == "ASIA"),
        LONDON=span(g.sess.isin(["LONDON", "LONDON_PRE"])), PRE=span(g.sess.isin(["LONDON_PRE", "PRE"]) & (g.hm >= "05:00")),
        NY=span(g.sess == "NY"), OVERNIGHT=span(g.sess != "NY"),
        NY_first30=ny.c.iloc[5] / ny.o.iloc[0] - 1, NY_rest=ny.c.iloc[-1] / ny.c.iloc[5] - 1))
S = pd.DataFrame(rec)
def tt(x): x = x.dropna(); return x.mean() / x.std() * np.sqrt(len(x))
print("1) AVERAGE RETURN BY SESSION (bps per day, t-stat), pooled SPY/QQQ/IWM")
for col in ["POST", "ASIA", "LONDON", "PRE", "OVERNIGHT", "NY"]:
    a, b = S[S.day < SPLIT][col], S[S.day >= SPLIT][col]
    print(f"   {col:<10} train {a.mean()*1e4:+6.1f}bps (t={tt(a):+.1f})   test {b.mean()*1e4:+6.1f}bps (t={tt(b):+.1f})")
print("\n2) DOES AN EARLIER SESSION PREDICT THE NY SESSION?  (trade NY in that direction, net of costs)")
for col, tgt in [("OVERNIGHT", "NY"), ("ASIA", "NY"), ("LONDON", "NY"), ("PRE", "NY"), ("POST", "NY"), ("NY_first30", "NY_rest")]:
    for mode in ["follow", "fade"]:
        x = np.sign(S[col]) * S[tgt] * (1 if mode == "follow" else -1) - COST
        a, b = x[S.day < SPLIT], x[S.day >= SPLIT]
        print(f"   {mode:<6} {col:<11}-> {tgt:<8} train {a.mean()*1e4:+6.1f}bps (t={tt(a):+.1f})   test {b.mean()*1e4:+6.1f}bps (t={tt(b):+.1f})")

# ---------- 3: TJR with session liquidity ----------
def tjr(g, levels_hi, levels_lo, prior_hi, prior_lo, tgt_r=2.0, bos_bars=6, kz_end="11:30"):
    ny = g[g.sess == "NY"].reset_index(drop=True)
    o, h, l, c, hm = ny.o.values, ny.h.values, ny.l.values, ny.c.values, ny.hm.values
    n = len(ny)
    for i in range(3, n):
        if hm[i] > kz_end: return None
        for side in (-1, 1):
            lv = [x for x in (levels_hi if side == -1 else levels_lo) if np.isfinite(x) and
                  ((side == -1 and h[i] > x and h[:i].max() <= x) or (side == 1 and l[i] < x and l[:i].min() >= x))]
            if not lv: continue
            swing = l[i-3:i].min() if side == -1 else h[i-3:i].max()
            ext = h[i] if side == -1 else l[i]
            for j in range(i + 1, min(i + 1 + bos_bars, n)):
                ext = max(ext, h[j]) if side == -1 else min(ext, l[j])
                if (side == -1 and c[j] < swing) or (side == 1 and c[j] > swing):
                    fvg = None
                    for k in range(j, i + 1, -1):
                        if side == -1 and l[k-2] > h[k]: fvg = h[k]; break
                        if side == 1 and h[k-2] < l[k]: fvg = l[k]; break
                    if fvg is None: return None
                    stop = ext * (1 + 0.0002) if side == -1 else ext * (1 - 0.0002)
                    risk = abs(stop - fvg)
                    if risk <= 0: return None
                    tp = fvg + side * tgt_r * risk
                    for e in range(j + 1, n):
                        if hm[e] > "12:00": return None
                        if not ((side == -1 and h[e] >= fvg) or (side == 1 and l[e] <= fvg)): continue
                        if (side == -1 and h[e] >= stop) or (side == 1 and l[e] <= stop): return -1.0, -risk / fvg - COST
                        for x in range(e + 1, n):
                            if (side == -1 and h[x] >= stop) or (side == 1 and l[x] <= stop): return -1.0, -risk / fvg - COST
                            if (side == -1 and l[x] <= tp) or (side == 1 and h[x] >= tp): return tgt_r, tgt_r * risk / fvg - COST
                        p = side * (c[-1] - fvg); return p / risk, p / fvg - COST
                    return None
    return None

keys = sorted(days)
prevny = {}
for s in ["SPY", "QQQ", "IWM"]:
    ks = [k for k in keys if k[0] == s]
    for a, b in zip(ks, ks[1:]):
        x = days[a][days[a].sess == "NY"]
        if len(x): prevny[b] = (x.h.max(), x.l.min())
print("\n3) TJR MODEL WITH REAL SESSION LIQUIDITY (sweep -> break of structure -> FVG entry, 9:30-11:30)")
for lvset in [("PDH/PDL",), ("ASIA",), ("LONDON",), ("PRE",), ("PDH/PDL", "ASIA", "LONDON", "PRE")]:
    for tgt in [1.0, 2.0, 3.0]:
        res = []
        for k, g in days.items():
            if k not in prevny or (g.sess == "NY").sum() < 70: continue
            his, los = [], []
            for lv in lvset:
                if lv == "PDH/PDL": his.append(prevny[k][0]); los.append(prevny[k][1])
                else:
                    m = g.sess.isin({"ASIA": ["ASIA"], "LONDON": ["LONDON", "LONDON_PRE"], "PRE": ["LONDON_PRE", "PRE"]}[lv])
                    if m.any(): his.append(g[m].h.max()); los.append(g[m].l.min())
            r = tjr(g, his, los, *prevny[k], tgt_r=tgt)
            if r: res.append((k[1], r[0], r[1]))
        R = pd.DataFrame(res, columns=["day", "R", "ret"])
        a, b = R[R.day < SPLIT], R[R.day >= SPLIT]
        f = lambda x: f"n={len(x):>3} win={(x.R>0).mean():.0%} avg={x.R.mean():+.2f}R t={tt(x.R):+.1f}" if len(x) > 4 else f"n={len(x)}"
        print(f"   levels={'+'.join(lvset):<26} target {tgt:.0f}R   train {f(a):<36} test {f(b)}")

# ---------- 4: pre-market high/low breakout ----------
print("\n4) PRE-MARKET HIGH/LOW BREAKOUT (first NY 5-min close beyond pre-market range; stop = other side or mid; exit close)")
for stopmode in ["other side", "mid"]:
    res = []
    for k, g in days.items():
        pm = g[g.sess.isin(["LONDON_PRE", "PRE"])]; ny = g[g.sess == "NY"]
        if len(pm) < 20 or len(ny) < 70: continue
        ph, pl = pm.h.max(), pm.l.min()
        for i in range(len(ny) - 1):
            cc = ny.c.iloc[i]; side = 1 if cc > ph else -1 if cc < pl else 0
            if not side: continue
            st = (pl if side == 1 else ph) if stopmode == "other side" else (ph + pl) / 2
            out = None
            for j in range(i + 1, len(ny)):
                if (side == 1 and ny.l.iloc[j] <= st) or (side == -1 and ny.h.iloc[j] >= st): out = side * (st / cc - 1); break
            if out is None: out = side * (ny.c.iloc[-1] / cc - 1)
            res.append((k[1], out - COST)); break
    R = pd.DataFrame(res, columns=["day", "ret"])
    a, b = R[R.day < SPLIT].ret, R[R.day >= SPLIT].ret
    print(f"   stop={stopmode:<11} train n={len(a)} avg={a.mean()*1e4:+.1f}bps t={tt(a):+.1f}   test n={len(b)} avg={b.mean()*1e4:+.1f}bps t={tt(b):+.1f}")
