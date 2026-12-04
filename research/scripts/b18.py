"""Batch 18: oil-filter audit since 1950 (monthly, 2-month publication lag, cash when WTI > 25% above a year earlier)."""
import pandas as pd, numpy as np
o = pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce")
o = o.resample("ME").last().ffill()
g = pd.read_pickle("ext/old/GSPC.pkl"); g = g["close"] if isinstance(g, pd.DataFrame) and "close" in g else (g.iloc[:, 0] if isinstance(g, pd.DataFrame) else g)
ff = pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf = ff["RF"] / 100
gm = g.resample("ME").last(); spx = gm.pct_change() + 0.035 / 12           # ~3.5%/yr dividends approx
tb = (1 + rf).resample("ME").prod() - 1
yoy = o / o.shift(12) - 1
spike = (yoy.shift(2) > 0.25)                 # known at end of month t (data for t-2) -> applies to month t+1
off = spike.shift(1).reindex(spx.index).fillna(False).astype(bool)   # month t+1 in cash
below = (gm < gm.rolling(10).mean()).shift(1).reindex(spx.index).fillna(False).astype(bool)
df = pd.DataFrame({"spx": spx, "tb": tb.reindex(spx.index).ffill(), "off": off, "below": below}).loc["1950":"2026-11"].dropna()
def strat(offcol):
    return np.where(df[offcol] if isinstance(offcol, str) else offcol, df.tb, df.spx)
def met(r):
    r = pd.Series(r); e = (1 + r).cumprod(); y = len(r) / 12; return e.iloc[-1] ** (1 / y) - 1, (1 - e / e.cummax()).max()
# spells
sp = (df.off != df.off.shift()).cumsum(); rows = []
for k, gdf in df[df.off].groupby(sp[df.off]):
    s = (1 + gdf.spx).prod() - 1; t = (1 + gdf.tb).prod() - 1
    rows.append(dict(start=gdf.index[0].strftime("%Y-%m"), end=gdf.index[-1].strftime("%Y-%m"), months=len(gdf), sp500=s, tbills=t, filter_gain=(1 + t) / (1 + s) - 1))
T = pd.DataFrame(rows); pd.set_option("display.width", 200)
print("=== every oil-filter spell (S&P total return while out vs T-bills) ===")
print(T.to_string(index=False, formatters={c: "{:+.1%}".format for c in ["sp500", "tbills", "filter_gain"]}))
print(f"\nspells: {len(T)}, helped {np.mean(T.filter_gain>0):.0%}, months out {df.off.mean():.0%} of all months")
print("\n=== by decade: S&P 1x vs S&P with oil filter (CAGR) ===")
df["filt"] = strat("off")
for d0 in range(1950, 2030, 10):
    x = df.loc[str(d0):str(d0 + 9)]
    if len(x) == 0: continue
    a = met(x.spx); b = met(x.filt); print(f"{d0}s  plain {a[0]:5.1%}/DD{a[1]:3.0%}   filtered {b[0]:5.1%}/DD{b[1]:3.0%}   out {x.off.mean():4.0%} of months")
a = met(df.spx); b = met(df.filt); print(f"ALL   plain {a[0]:5.1%}/DD{a[1]:3.0%}   filtered {b[0]:5.1%}/DD{b[1]:3.0%}")
print("\n=== leave-one-spell-out: filtered CAGR/DD if that spell had stayed invested ===")
for k, gdf in df[df.off].groupby(sp[df.off]):
    o2 = df.off.copy(); o2[gdf.index] = False; r = met(strat(o2))
    if len(gdf) >= 3 or abs((1 + gdf.tb).prod() / (1 + gdf.spx).prod() - 1) > 0.05:
        print(f"  without {gdf.index[0].strftime('%Y-%m')} ({len(gdf)} mo): {r[0]:5.1%}/DD{r[1]:3.0%}")
# shuffled-timing null: roll the off-series by random offsets, keep spell structure
rng = np.random.default_rng(1); real = met(df.filt); nr = []
for _ in range(500):
    o2 = np.roll(df.off.values, int(rng.integers(24, len(df) - 24))); nr.append(met(strat(o2)))
nr = np.array(nr); print(f"\nnull (same spells, random timing): CAGR median {np.median(nr[:,0]):.1%}, DD median {np.median(nr[:,1]):.0%}; real beats {np.mean(nr[:,0]<real[0]):.0%} on CAGR, {np.mean(nr[:,1]>real[1]):.0%} on DD")
# pre-registered alternative: oil spike AND S&P below its 10-month average
df["both"] = df.off & df.below; df["trend_only"] = df.below
for a_, b_ in [("1950", "1999"), ("2000", "2026-11")]:
    x = df.loc[a_:b_]
    print(f"{a_}-{b_[:4]}: plain {met(x.spx)[0]:5.1%}/DD{met(x.spx)[1]:3.0%} | oil {met(np.where(x.off,x.tb,x.spx))[0]:5.1%}/DD{met(np.where(x.off,x.tb,x.spx))[1]:3.0%} | oil AND below-trend {met(np.where(x.both,x.tb,x.spx))[0]:5.1%}/DD{met(np.where(x.both,x.tb,x.spx))[1]:3.0%} | trend only {met(np.where(x.trend_only,x.tb,x.spx))[0]:5.1%}/DD{met(np.where(x.trend_only,x.tb,x.spx))[1]:3.0%}")
print(f"\nCURRENT: latest WTI month {o.index[-1]:%Y-%m} y/y {yoy.iloc[-1]:+.0%}; filter decision uses {yoy.index[-3]:%Y-%m} {yoy.iloc[-3]:+.0%}; S&P vs 10-month avg {gm.iloc[-1]/gm.iloc[-10:].mean()-1:+.1%} ({gm.index[-1]:%Y-%m})")
