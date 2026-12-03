"""(A) Pairs trading / stat-arb on 25 daily symbols, 2008-2026.
   Spread = log(A) - beta*log(B), beta from trailing 120-day regression (no look-ahead).
   z = (spread - 20d mean)/20d std, using data through day t. Enter at t close when |z| > entry,
   long the cheap leg / short the rich leg (dollar neutral), exit when |z| < 0.5 or after 20 days.
   Pairs SELECTED on 2008-2018 (top 20 by train Sharpe among pairs with corr > 0.7), JUDGED on 2019-2026.
   Costs 0.10% per leg per round trip.
(B) A combined portfolio of the leads, with weights fixed in advance (not optimized):
   40% QQQ volatility-targeted (20% vol target, max 2x), 40% top-3 sector momentum (12m), 20% 3x QQQ + 200-day filter.
"""
import numpy as np, pandas as pd, itertools
BASE = "./"
df = pd.read_csv(BASE + "data/day.csv", parse_dates=["t"]); df["t"] = df.t.dt.tz_localize(None)
C = df.pivot(index="t", columns="symbol", values="c")
L = np.log(C); R = C.pct_change()
SPLIT = "2019-01-01"
def m(r):
    r = r.dropna(); r = r[r.index >= r.ne(0).idxmax()] if r.ne(0).any() else r
    eq = (1 + r).cumprod(); y = len(r) / 252
    return eq.iloc[-1] ** (1 / y) - 1, (1 - eq / eq.cummax()).max(), r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0

def pair_returns(a, b, entry=2.0):
    la, lb = L[a], L[b]
    cov = la.rolling(120).cov(lb); var = lb.rolling(120).var(); beta = (cov / var).clip(0.2, 5)
    spread = la - beta * lb
    z = (spread - spread.rolling(20).mean()) / spread.rolling(20).std()
    pos = np.zeros(len(z)); cur = 0; held = 0
    zv = z.values
    for i in range(len(zv)):
        if np.isnan(zv[i]): continue
        if cur == 0:
            if zv[i] > entry: cur = -1; held = 0
            elif zv[i] < -entry: cur = 1; held = 0
        else:
            held += 1
            if abs(zv[i]) < 0.5 or held >= 20: cur = 0
        pos[i] = cur
    pos = pd.Series(pos, index=z.index)
    w = 1 / (1 + beta)  # dollar split between legs
    r = pos.shift(1) * (w.shift(1) * R[a] - (1 - w.shift(1)) * R[b])
    trades = pos.diff().abs().fillna(0)
    return (r - trades * 0.001).fillna(0)

syms = [s for s in C.columns if C[s][:"2010-12-31"].notna().mean() > 0.9]
corr = R[:SPLIT].corr()
pairs = [(a, b) for a, b in itertools.combinations(syms, 2) if corr.loc[a, b] > 0.7]
print(f"(A) PAIRS TRADING: {len(pairs)} candidate pairs (daily-return correlation > 0.7 in train)")
res = []
for a, b in pairs:
    for ent in [1.5, 2.0, 2.5]:
        r = pair_returns(a, b, ent)
        res.append((a, b, ent, m(r[:SPLIT])[2], r))
best = {}
for a, b, ent, sh, r in res:
    if (a, b) not in best or sh > best[(a, b)][1]: best[(a, b)] = (ent, sh, r)
top = sorted(best.items(), key=lambda x: -x[1][1])[:20]
print(f"{'pair':<12}{'entry z':>8}{'TRAIN Sharpe':>14}{'TEST Sharpe':>13}{'TEST CAGR':>11}")
port = []
for (a, b), (ent, sh, r) in top:
    te = m(r[SPLIT:])
    print(f"{a+'/'+b:<12}{ent:>8}{sh:>14.2f}{te[2]:>13.2f}{te[0]:>11.1%}")
    port.append(r)
P = pd.concat(port, axis=1).mean(axis=1)
a1, b1 = m(P[:SPLIT]), m(P[SPLIT:])
print(f"Equal-weight portfolio of the 20 pairs: TRAIN Sharpe {a1[2]:.2f}, CAGR {a1[0]:.1%} | TEST Sharpe {b1[2]:.2f}, CAGR {b1[0]:.1%}, MaxDD {b1[1]:.1%}")
allp = pd.concat([x[4] for x in res if x[2] == 2.0], axis=1).mean(axis=1)
print(f"All {len(pairs)} pairs at z=2 (no selection): TEST Sharpe {m(allp[SPLIT:])[2]:.2f}, CAGR {m(allp[SPLIT:])[0]:.1%}")

# ---------------- (B) combined portfolio ----------------
print("\n(B) COMBINED PORTFOLIO OF THE LEADS (weights fixed in advance)")
FIN = 0.03 + 0.0095
def lev_ret(r, w):
    return w.shift(1) * r - (w.shift(1) - 1).clip(lower=0) * FIN / 252 - w.diff().abs().fillna(0) * 0.0005
q = C["QQQ"]; rq = R["QQQ"]; volq = rq.rolling(20).std() * np.sqrt(252)
sleeve1 = lev_ret(rq, (0.20 / volq).clip(upper=2.0).fillna(0))
SECT = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
me = C.index.to_series().groupby(C.index.to_period("M")).transform("max") == C.index.to_series()
W = pd.DataFrame(np.nan, index=C.index, columns=SECT)
for t in C.index[me.values]:
    h = C[SECT].loc[:t]
    if len(h) > 252:
        mom = h.iloc[-1] / h.iloc[-253] - 1; top3 = mom.nlargest(3).index
        W.loc[t] = [1 / 3 if s in top3 else 0 for s in SECT]
W = W.ffill().fillna(0)
sleeve2 = (W.shift(1) * R[SECT]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * 0.0005
up = (q > q.rolling(200).mean()).astype(float)
sleeve3 = up.shift(1) * (3 * rq - 2 * FIN / 252) - up.diff().abs().fillna(0) * 0.0005
combo = 0.4 * sleeve1 + 0.4 * sleeve2 + 0.2 * sleeve3
rows = [("SPY buy & hold", R["SPY"]), ("QQQ buy & hold", rq), ("Sleeve 1: QQQ vol-target 20%, max 2x", sleeve1),
        ("Sleeve 2: top-3 sector momentum", sleeve2), ("Sleeve 3: 3x QQQ + 200MA", sleeve3), ("COMBINED 40/40/20", combo)]
print(f"{'':<40}{'TRAIN CAGR':>11}{'MaxDD':>8}{'Sharpe':>8}  |{'TEST CAGR':>10}{'MaxDD':>8}{'Sharpe':>8}{'$10k->':>10}")
start = "2009-01-01"
for name, r in rows:
    r = r[start:]
    a, b = m(r[:SPLIT]), m(r[SPLIT:])
    print(f"{name:<40}{a[0]:>11.1%}{a[1]:>8.1%}{a[2]:>8.2f}  |{b[0]:>10.1%}{b[1]:>8.1%}{b[2]:>8.2f}{10000*(1+r[SPLIT:]).prod():>10,.0f}")
cr = combo[SPLIT:]; yr = (1 + cr).groupby(cr.index.year).prod() - 1
sr = R["SPY"][SPLIT:]; ys = (1 + sr).groupby(sr.index.year).prod() - 1
print("\nCombined vs SPY by year: " + ", ".join(f"{y}: {a:+.0%} vs {b:+.0%}" for (y, a), b in zip(yr.items(), ys.values)))
print("Correlation between sleeves (test): \n" + pd.concat([sleeve1, sleeve2, sleeve3], axis=1, keys=["voltgt", "sector", "3xTrend"])[SPLIT:].corr().round(2).to_string())
