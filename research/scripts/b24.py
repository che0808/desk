"""Batch 24: CBOE PutWrite (PUT) / BuyWrite (BXM) vs S&P total return and T-bills; PUT as a sleeve."""
import pandas as pd, numpy as np
def ld(s):
    x = pd.read_csv(f"ext/cboe/{s}.csv"); x["DATE"] = pd.to_datetime(x["DATE"], format="%m/%d/%Y")
    return x.set_index("DATE").iloc[:, 0].astype(float).sort_index()
PUT, BXM = ld("PUT"), ld("BXM")
yrs = PUT.index.year.value_counts().sort_index(); print("PUT obs/yr first years:", yrs.head(8).to_dict())
F = pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf = F["RF"]
g = pd.read_pickle("ext/old/GSPC.pkl")["close"]
start = yrs[yrs > 200].index[0]; print("daily from", start)
P = PUT[str(start):]; idx = P.index
spx = (g.reindex(idx).ffill().pct_change() + 0.018 / 252).fillna(0)  # S&P price + ~1.8% div (approx since 1990s)
put = P.pct_change().fillna(0); bxm = BXM.reindex(idx).pct_change()
tb = rf.reindex(idx).ffill().fillna(0)
def stats(r):
    r = r.dropna(); e = (1 + r).cumprod(); y = len(r) / 252
    return e.iloc[-1] ** (1 / y) - 1, (1 - e / e.cummax()).max(), (r - tb.reindex(r.index)).mean() / r.std() * np.sqrt(252)
print(f"{'era':10s}{'S&P TR':>22s}{'PUT':>22s}{'BXM':>22s}{'T-bills':>10s}")
for a, b in [("2007", "2013"), ("2014", "2026"), ("2007", "2026")]:
    row = [stats(spx[a:b]), stats(put[a:b]), stats(bxm[a:b]) if bxm[a:b].notna().sum() > 100 else (np.nan,) * 3]
    print(f"{a}-{b[2:]:5s}" + "".join(f"{c:7.1%}/DD{d:3.0%}/Sh{s:4.2f}  " for c, d, s in row) + f"{stats(tb[a:b])[0]:7.1%}")
print("\nCrashes (total return over the window):")
for nm, a, b in [("2008 GFC", "2007-10-09", "2009-03-09"), ("2020 COVID", "2020-02-19", "2020-03-23"), ("2022 bear", "2022-01-03", "2022-10-12"), ("2018 Q4", "2018-09-20", "2018-12-24")]:
    f = lambda r: (1 + r[a:b]).prod() - 1
    print(f"  {nm:11s} S&P {f(spx):+.0%}  PUT {f(put):+.0%}  BXM {f(bxm.fillna(0)):+.0%}")
beta = np.cov(put, spx)[0, 1] / spx.var(); print(f"PUT beta to S&P {beta:.2f}; correlation {np.corrcoef(put, spx)[0,1]:.2f}")
# same-exposure benchmark: beta * S&P + (1-beta) * T-bills
bench = beta * spx + (1 - beta) * tb
for a, b in [("2007", "2013"), ("2014", "2026"), ("2007", "2026")]:
    x, y_ = stats(put[a:b]), stats(bench[a:b]); print(f"  {a}-{b}: PUT {x[0]:.1%}/DD{x[1]:.0%} vs same-beta S&P/T-bill mix {y_[0]:.1%}/DD{y_[1]:.0%}")
pd.to_pickle(dict(put=put, spx=spx, tb=tb), "ext/b24.pkl")
