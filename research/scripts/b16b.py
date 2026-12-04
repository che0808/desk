"""Batch 16 part 2: century test of a long-only momentum-decile sleeve (Fama-French) as a BTC-sleeve replacement."""
import pandas as pd, numpy as np
P = pd.read_pickle("ext/10_Portfolios_Prior_12_2_Daily.pkl"); F = pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
sc = lambda x: x / 100 if float(x.abs().max().max()) > 1 else x
P = sc(P); F = sc(F); print("cols", list(P.columns)[-3:], P.index[0].date(), P.index[-1].date())
hi = P.iloc[:, -1]; mkt = F["Mkt-RF"] + F["RF"]; rf = F["RF"]
def trend(r, n=210):
    px = (1 + r).cumprod(); me = px.index.to_series().groupby(px.index.to_period("M")).transform("max") == px.index.to_series()
    on = (px > px.rolling(n).mean()).where(me.values).ffill().shift(1).fillna(False).astype(bool)
    ch = on.astype(int).diff().abs().fillna(0)
    return r.where(on, rf) - ch * 0.001
def lev2(r): return 2 * r - (rf + 0.004 / 252) - 0.0095 / 252
def met(r):
    e = (1 + r).cumprod(); y = len(r) / 252; return e.iloc[-1] ** (1 / y) - 1, (1 - e / e.cummax()).max()
mom = trend(hi - 0.003 / 252)          # 0.3%/yr fee drag; decile turnover cost NOT included (see note)
core = trend(lev2(mkt))                # proxy core: 2x market with 10-month trend
def mixm(a, b, w):
    out = (1 - w) * a + w * b          # daily-rebalanced approximation
    return out
eras = [("1927", "1949"), ("1950", "1974"), ("1975", "1999"), ("2000", "2013"), ("2014", "2026")]
print(f"{'era':11s}{'mkt+trend':>16s}{'momentum+trend':>18s}{'2x core proxy':>16s}{'75 core/25 cash':>18s}{'75 core/25 mom':>18s}")
for a, b in eras:
    row = [met(trend(mkt)[a:b]), met(mom[a:b]), met(core[a:b]), met(mixm(core, rf, 0.25)[a:b]), met(mixm(core, mom, 0.25)[a:b])]
    print(f"{a}-{b[2:]:5s}" + "".join(f"{c:9.1%}/DD{d:3.0%} " for c, d in row))
# shuffled-timing null for the momentum sleeve's trend filter (whole sample): random block shift of the on/off series
