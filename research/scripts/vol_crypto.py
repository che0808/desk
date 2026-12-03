"""VIX / short-vol / crypto trend. Train 2008(or start)-2018, test 2019-2026. Signals at close t, earn t+1. Cost 0.05%/side."""
import json, glob, numpy as np, pandas as pd
TR = "/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/"
rows = []
for f in glob.glob(TR+"mcp-agent-get_index_historicals-17963115*.txt")+[TR+"mcp-agent-get_equity_historicals-1796311533027-jqv2h8.txt",TR+"mcp-agent-get_equity_historicals-1796311532845-0zb22o.txt"]:
    for r in json.load(open(f))["data"]["results"]:
        for b in r["bars"]:
            if b.get("interpolated"): continue
            rows.append((r["symbol"], b["begins_at"][:10], float(b.get("close_price") or b["close_value"])))
X = pd.DataFrame(rows, columns=["s","d","c"]).drop_duplicates(["s","d"]).pivot(index="d", columns="s", values="c")
day = pd.read_csv("data/day.csv"); day["d"] = day.t.str[:10]
C = day.pivot(index="d", columns="symbol", values="c").join(X, how="left"); C.index = pd.to_datetime(C.index)
R = C.pct_change(fill_method=None); S = "2019-01-01"
def m(r):
    r = r.dropna(); eq = (1+r).cumprod(); y = len(r)/252
    return f"CAGR {eq.iloc[-1]**(1/y)-1:6.1%} DD {(1-eq/eq.cummax()).max():5.1%} Sh {r.mean()/r.std()*np.sqrt(252) if r.std()>0 else 0:5.2f}"
def strat(sym, w, cost=0.0005):
    w = w.fillna(0); return w.shift(1)*R[sym] - w.diff().abs().fillna(0)*cost
def show(name, r, start=None):
    r = r[start:] if start else r
    print(f"  {name:<54} TRAIN {m(r[:S])}  | TEST {m(r[S:])}")
vix = C["VIX"]; spy = C["SPY"]
print("1) VIX LEVEL -> NEXT 20-DAY SPY RETURN (avg, non-overlapping-ish: sampled every 5 days)")
f20 = spy.shift(-20)/spy - 1
for lo, hi in [(0,13),(13,16),(16,20),(20,25),(25,30),(30,40),(40,99)]:
    mk = (vix>=lo)&(vix<hi)
    a = f20[mk & (C.index<S)].iloc[::5]; b = f20[mk & (C.index>=S)].iloc[::5]
    print(f"   VIX {lo:>2}-{hi:<2}: train {a.mean():+6.2%} (n={len(a):3}, win {(a>0).mean():.0%})   test {b.mean():+6.2%} (n={len(b):3}, win {(b>0).mean():.0%})")
spike = vix > 1.3*vix.rolling(20).mean()
for h in [5,20]:
    f = spy.shift(-h)/spy-1; base = f.mean()
    # first day of each spike episode
    first = spike & ~spike.shift(1, fill_value=False)
    a, b = f[first&(C.index<S)], f[first&(C.index>=S)]
    print(f"   VIX spike (>1.3x its 20d avg), first day, SPY next {h}d: train {a.mean():+.2%} n={len(a)} win {(a>0).mean():.0%} | test {b.mean():+.2%} n={len(b)} win {(b>0).mean():.0%}  (avg any day {base:+.2%})")
print("\n   Strategies on SPY:")
show("SPY buy & hold", R.SPY, "2009-01-01")
show("SPY only when VIX < 20d avg (calm/improving)", strat("SPY", (vix < vix.rolling(20).mean()).astype(float)), "2009-01-01")
show("SPY 1x, 1.5x when VIX>25 & falling (buy fear)", strat("SPY", pd.Series(np.where((vix>25)&(vix<vix.shift(5)),1.5,1.0), index=C.index)), "2009-01-01")
rv = R.SPY.rolling(10).std()*np.sqrt(252)*100
print("\n2) SHORT VOLATILITY (SVXY; note: -1x until Feb 2018, -0.5x after) — volatility risk premium filters")
show("SVXY buy & hold", R.SVXY)
show("SVXY when VIX < 20d avg", strat("SVXY", (vix < vix.rolling(20).mean()).astype(float)))
show("SVXY when VIX - 10d realized SPY vol > 3 (VRP rich)", strat("SVXY", (vix - rv > 3).astype(float)))
show("SVXY when VRP>3 AND VIX<20d avg", strat("SVXY", ((vix - rv > 3)&(vix < vix.rolling(20).mean())).astype(float)))
show("SVXY when VIX < 20", strat("SVXY", (vix < 20).astype(float)))
show("SVXY when SPY > 200MA & VRP>0", strat("SVXY", ((spy>spy.rolling(200).mean())&(vix-rv>0)).astype(float)))
show("VXX buy & hold (long vol)", R.VXX)
print("\n3) CRYPTO TREND FOLLOWING (cash when below MA). GBTC pre-2024 had premium/discount noise.")
for sym, st in [("GBTC","2017-06-19"),("MSTR","2020-09-01"),("COIN","2021-04-14"),("BITO","2021-10-19"),("IBIT","2024-01-11"),("ETHE","2022-03-29")]:
    c = C[sym]; r = R[sym][st:]
    line = f"  {sym:<5} buy&hold {m(r)}"
    print(line)
    for n in [20,50,100]:
        x = strat(sym, (c > c.rolling(n).mean()).astype(float), 0.001)[st:]
        print(f"        {n:>3}d MA trend {m(x)}   ({'train/test' if sym in ('GBTC','MSTR') else 'full'})" + (f"  train: {m(x[:'2021-12-31'])} | test 2022+: {m(x['2022':])}" if sym in ('GBTC','MSTR') else ""))
    if sym in ('GBTC','MSTR'): print(f"        buy&hold train: {m(r[:'2021-12-31'])} | test 2022+: {m(r['2022':])}")
