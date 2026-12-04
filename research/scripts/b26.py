"""Batch 26: BTC trend sleeve executed only at weekday US closes via a spot ETF, vs 24/7 baseline."""
import pandas as pd, numpy as np
exec(open("scripts/lt_engine.py").read())
V = pd.read_pickle("ext/btc_vehicles.pkl"); b = V["BTC-USD"]["close"]
c = cash.reindex(b.index).ffill().fillna(0.0001) * 252 / 365
def target(p, band=0.0):
    st = {n: 0.0 for n in (20, 50, 100)}; ma = {n: p.rolling(n).mean() for n in st}; W = []
    for i in range(len(p)):
        for n in st:
            m = ma[n].iloc[i]
            if np.isnan(m): continue
            x = p.iloc[i] / m
            st[n] = (1.0 if x > 1 + band else 0.0 if x < 1 - band else st[n]) if band else float(x > 1)
        W.append(sum(st.values()) / 3)
    return pd.Series(W, index=p.index)
def sleeve(band=0.0, weekday=False, cost=0.002, lag=1):
    w = target(b, band)
    if weekday:   # can only trade Mon-Fri, using the signal known at the previous daily close (~US afternoon execution)
        w = w.shift(1); w[w.index.dayofweek >= 5] = np.nan; w = w.ffill().fillna(0); lag = 1
    r = b.pct_change().fillna(0)
    ret = w.shift(lag) * r + (1 - w.shift(lag)) * c - w.diff().abs().fillna(0) * cost
    return ret, (w.diff().abs() > 0)
def st(x, a, bb):
    x = x[a:bb]; e = (1 + x).cumprod(); y = len(x) / 365; return e.iloc[-1] ** (1 / y) - 1, (1 - e / e.cummax()).max()
print(f"{'BTC sleeve variant':52s}{'2017-20':>16s}{'2021-26':>16s}{'switches/yr':>12s}")
for nm, kw in [("24/7 daily, 0.20% per switch (backtest baseline)", dict()),
               ("24/7 daily, 0.05% per switch (spot ETF realistic)", dict(cost=0.0005)),
               ("weekday-only execution, 0.05%", dict(weekday=True, cost=0.0005)),
               ("weekday-only + 2% band, 0.05%", dict(weekday=True, cost=0.0005, band=0.02)),
               ("weekday-only, 0.20%", dict(weekday=True)),
               ("24/7 daily, 1.0% (app crypto spread)", dict(cost=0.01))]:
    r, ch = sleeve(**kw); a = st(r, "2017", "2020"); z = st(r, "2021", "2026-11")
    print(f"{nm:52s}{a[0]:8.1%}/DD{a[1]:3.0%}{z[0]:8.1%}/DD{z[1]:3.0%}{ch['2017':].sum()/((ch.index[-1]-pd.Timestamp('2017-01-01')).days/365):10.0f}")
# real ETF check since 2024: signal from BTC-USD (prior day), executed at IBIT closes, 0.05% per switch
e = V["IBIT"]["adj"]; w = target(b).shift(1).reindex(e.index).ffill()
ce = cash.reindex(e.index).ffill().fillna(0.0001); re_ = e.pct_change().fillna(0)
etf = w.shift(1) * re_ + (1 - w.shift(1)) * ce - w.diff().abs().fillna(0) * 0.0005
base, _ = sleeve(); bb = base["2024-01-12":]; ee = etf["2024-01-12":]
f = lambda x, d: (1 + x).prod() ** (d / len(x)) - 1
print(f"\nSince IBIT launch (2024-01-12): 24/7 BTC-USD sleeve {f(bb,365):.1%}/yr vs IBIT weekday execution {f(ee,252):.1%}/yr; IBIT buy&hold {f(re_['2024-01-12':],252):.1%}/yr, BTC-USD buy&hold {f(b.pct_change()['2024-01-12':],365):.1%}/yr")
