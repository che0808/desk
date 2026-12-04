"""Batch 16 part 1: bad-decade stress + rolling-window odds of >=20%/yr for the no-margin mix."""
import pandas as pd, numpy as np
exec(open("scripts/lt_engine.py").read())
R15 = pd.read_pickle("ext/b15_core.pkl")
cs = cash
# 2000-01 splice: S&P 2x + 200d trend proxy (the core starts 2002)
up = (C.SPY > C.SPY.rolling(200).mean()).shift(1).fillna(False)
proxy = lev("SPY", 2).where(up, cs)
def mixm(parts, ws):
    idx = parts[0].index; vals = list(ws); out = []
    for i, t in enumerate(idx):
        vals = [v * (1 + p.iloc[i]) for v, p in zip(vals, parts)]; tot = sum(vals); out.append(tot)
        if i + 1 < len(idx) and idx[i + 1].month != t.month: vals = [tot * w for w in ws]
    return pd.Series(out, index=idx).pct_change().fillna(0)
def met(r):
    e = (1 + r).cumprod(); y = len(r) / 252; return e.iloc[-1] ** (1 / y) - 1, (1 - e / e.cummax()).max()
for nm, key in [("normal", "A. baseline: liquid 2x (batch 14)"), ("BOOST", "B. SPY/QQQ streams 3x + 3x streams kept 3x, cap 2.5")]:
    core = pd.concat([proxy["2000":"2001"], R15[key]["2002":"2026-11"]])
    c_ = cs.reindex(core.index).fillna(0)
    m = mixm([core, c_, c_], [0.6, 0.25, 0.15])           # BTC sleeve and dip reserve earn only T-bills
    a = met(m["2000":"2013"]); b = met(m["2000":"2026-11"])
    print(f"{nm:7s} no-BTC-edge mix: bad decade 2000-13 {a[0]:5.1%}/DD{a[1]:3.0%} | 2000-26 {b[0]:5.1%}/DD{b[1]:3.0%}")
    for yrs in (3, 5, 10):
        n = 252 * yrs; e = (1 + m).cumprod(); roll = (e / e.shift(n)) ** (1 / yrs) - 1; roll = roll.dropna()
        ec = (1 + core).cumprod(); rc = ((ec / ec.shift(n)) ** (1 / yrs) - 1).dropna()
        print(f"   rolling {yrs:2d}y: mix median {roll.median():5.1%}, >=20%/yr {np.mean(roll>=0.2):4.0%}, worst {roll.min():6.1%} | core alone median {rc.median():5.1%}, >=20% {np.mean(rc>=0.2):4.0%}")
