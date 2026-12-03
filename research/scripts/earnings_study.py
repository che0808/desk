"""Earnings study on 400 randomly chosen US large-ish companies (market cap > $1B at report), Nov 2022 - Nov 2026.

Reaction day (day 0): report date if reported before the open ('am'), next trading day if after the close ('pm').
Signals known at day-0 CLOSE:  EPS surprise (actual vs estimate) and the day-0 price reaction.
Entry at day-0 close. Outcomes: next 1, 5, 20, 60 trading days, measured as EXCESS over SPY (market-adjusted).
Also tests the reaction day itself: from the day-0 open (after the gap), does the stock continue or reverse into the close?
Train: events 2022-11 .. 2024-12. Test: 2025-01 .. 2026-11.
Statistics are clustered by report week (one observation per week = average across that week's events), so a
single market move can't masquerade as many independent wins. Costs: 0.10% round trip (0.20% for the intraday test).
Also: Turnaround Tuesday re-tested on these 400 stocks (never used in its discovery).
"""
import json, glob, numpy as np, pandas as pd
BASE = "./"
uni = set(open(BASE + "data/earn_universe.txt").read().split())
rows = []
for f in glob.glob("/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/mcp-agent-get_equity_historicals-17963111*.txt"):
    d = json.load(open(f))
    for r in d["data"]["results"]:
        if r["interval"] != "day" or r["symbol"] not in uni: continue
        for b in r["bars"]:
            if b.get("interpolated"): continue
            rows.append((r["symbol"], b["begins_at"][:10], float(b["open_price"]), float(b["close_price"])))
px = pd.DataFrame(rows, columns=["sym", "date", "o", "c"]).drop_duplicates(["sym", "date"])
px.to_csv(BASE + "data/earn_prices.csv", index=False)
O = px.pivot(index="date", columns="sym", values="o").sort_index()
C = px.pivot(index="date", columns="sym", values="c").sort_index()
# guard against bad prints
bad = (C.pct_change().abs() > 0.9)
C = C.mask(bad); O = O.mask(bad)
spy = pd.read_csv(BASE + "data/day.csv"); spy = spy[spy.symbol == "SPY"].assign(date=lambda x: x.t.str[:10]).set_index("date")
SPYC = spy.c.reindex(C.index).ffill(); SPYO = spy.o.reindex(C.index).ffill()
dates = list(C.index); pos = {d: i for i, d in enumerate(dates)}
print(f"prices: {C.shape[1]} symbols, {dates[0]} .. {dates[-1]}")

E = pd.read_csv(BASE + "data/earnings.csv")
E = E[E.sym.isin(C.columns)].copy()
ev = []
for r in E.itertuples():
    i = pos.get(r.date)
    if i is None:  # report on a non-trading day -> next trading day
        nxt = [d for d in dates if d > r.date][:1]
        if not nxt: continue
        i = pos[nxt[0]]
    if r.timing == "pm": i += 1
    if i < 1 or i + 21 >= len(dates): continue
    s = r.sym; c = C[s].values; o = O[s].values
    if np.isnan(c[i - 1]) or np.isnan(c[i]) or np.isnan(o[i]): continue
    sp = SPYC.values; so = SPYO.values
    rec = dict(sym=s, day0=dates[i], surprise=(r.act - r.est) / max(abs(r.est), 0.05),
               beat=np.sign(r.act - r.est),
               react=(c[i] / c[i - 1] - 1) - (sp[i] / sp[i - 1] - 1),
               gap=(o[i] / c[i - 1] - 1) - (so[i] / sp[i - 1] - 1),
               intraday=(c[i] / o[i] - 1) - (sp[i] / so[i] - 1))
    for h in [1, 5, 20, 60]:
        if i + h < len(dates) and not np.isnan(c[i + h]):
            rec[f"f{h}"] = (c[i + h] / c[i] - 1) - (sp[i + h] / sp[i] - 1)
    ev.append(rec)
V = pd.DataFrame(ev).dropna(subset=["f1", "f5", "f20"])
V["week"] = pd.to_datetime(V.day0).dt.to_period("W").astype(str)
V["train"] = V.day0 < "2025-01-01"
print(f"events usable: {len(V):,}  (train {V.train.sum():,} / test {(~V.train).sum():,})\n")

def clustered(x, w):
    g = pd.Series(x.values).groupby(w.values).mean().dropna()
    return g.mean(), g.mean() / g.std() * np.sqrt(len(g)) if len(g) > 2 else np.nan, len(g)

def show(name, mask, col, side=1, cost=0.001):
    out = []
    for part in (True, False):
        m = mask & (V.train == part) & V[col].notna()
        if m.sum() < 20: out.append(f"{'n<20':>34}"); continue
        mu, t, nw = clustered(side * V.loc[m, col] - cost, V.loc[m, "week"])
        out.append(f"n={m.sum():>5} {mu*1e4:+7.0f}bps t={t:+5.1f}")
    print(f"   {name:<52}{out[0]:<34}{out[1]}")

print(f"{'':<55}{'TRAIN (2022-11..2024-12)':<34}TEST (2025-01..2026-11)")
for h in ["f5", "f20", "f60"]:
    print(f"\n-- Holding {h[1:]} days after the reaction-day close (excess vs SPY, after costs) --")
    q = V.groupby("train").surprise.transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False))
    qr = V.groupby("train").react.transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False))
    show("LONG biggest EPS beats (top 20% surprise)", q == 4, h)
    show("SHORT biggest EPS misses (bottom 20%)", q == 0, h, -1)
    show("LONG biggest positive price reactions (top 20%)", qr == 4, h)
    show("SHORT biggest negative price reactions (bottom 20%)", qr == 0, h, -1)
    show("LONG beat AND top-20% reaction (double confirm)", (V.beat > 0) & (qr == 4), h)
    show("SHORT miss AND bottom-20% reaction", (V.beat < 0) & (qr == 0), h, -1)
    show("FADE: LONG bottom-20% reaction despite a beat", (V.beat > 0) & (qr == 0), h)
    show("FADE: SHORT top-20% reaction despite a miss", (V.beat < 0) & (qr == 4), h, -1)

print("\n-- Earnings-day trading: from the day-0 OPEN (after the gap) to the day-0 CLOSE --")
gq = V.groupby("train").gap.transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False))
show("Gap-and-go LONG: biggest gap ups (top 20%)", gq == 4, "intraday", 1, 0.002)
show("Gap-and-go SHORT: biggest gap downs (bottom 20%)", gq == 0, "intraday", -1, 0.002)
show("Gap fade SHORT: biggest gap ups", gq == 4, "intraday", -1, 0.002)
show("Gap fade LONG: biggest gap downs", gq == 0, "intraday", 1, 0.002)
show("LONG gap down despite EPS beat", (gq <= 1) & (V.beat > 0), "intraday", 1, 0.002)
show("SHORT gap up despite EPS miss", (gq >= 3) & (V.beat < 0), "intraday", -1, 0.002)

# ---------- Turnaround Tuesday on 400 unseen stocks ----------
print("\n-- TURNAROUND TUESDAY on these 400 stocks (Monday close -> Tuesday close, excess vs avg stock that Tuesday? no: vs SPY) --")
R = C.pct_change()
spr = SPYC.pct_change()
idx = pd.to_datetime(C.index)
res = {"all Mondays": [], "SPY down >1% Monday": [], "SPY down >1.5% Monday": [], "SPY RSI2<10 on Monday": []}
d = SPYC.diff(); au = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); ad = (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
rsi2 = 100 - 100 / (1 + au / ad)
for i in range(1, len(C) - 1):
    if idx[i].dayofweek != 0 or idx[i + 1].dayofweek != 1: continue
    nxt = R.iloc[i + 1].mean() - 0.001  # equal-weight basket of the 400, cost 0.10%
    res["all Mondays"].append((C.index[i], nxt))
    if spr.iloc[i] < -0.01: res["SPY down >1% Monday"].append((C.index[i], nxt))
    if spr.iloc[i] < -0.015: res["SPY down >1.5% Monday"].append((C.index[i], nxt))
    if rsi2.iloc[i] < 10: res["SPY RSI2<10 on Monday"].append((C.index[i], nxt))
allday = R.mean(axis=1).mean()
for k, v in res.items():
    x = pd.Series([b for _, b in v])
    print(f"   {k:<26} n={len(x):>3}  avg next-day {x.mean()*1e4:+6.1f}bps (avg stock-day {allday*1e4:+.1f})  "
          f"win {(x > 0).mean():.0%}  t={x.mean()/x.std()*np.sqrt(len(x)):+.1f}")
V.to_csv(BASE + "earnings_events.csv", index=False)
