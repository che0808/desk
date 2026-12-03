import pandas as pd, numpy as np
px = pd.read_csv("data/earn_prices.csv"); C = px.pivot(index="date", columns="sym", values="c").sort_index()
C = C.mask(C.pct_change(fill_method=None).abs() > 0.9)
spy = pd.read_csv("data/day.csv"); spy = spy[spy.symbol == "SPY"].assign(date=lambda x: x.t.str[:10]).set_index("date").c.reindex(C.index).ffill()
V = pd.read_csv("earnings_events.csv"); pos = {d: i for i, d in enumerate(C.index)}
rows = []
for e in V.itertuples():
    i = pos[e.day0]; c = C[e.sym].values; s = spy.values
    for L in [3, 5, 10]:
        a, b = i - 1 - L, i - 1
        if a < 0 or np.isnan(c[a]) or np.isnan(c[b]): continue
        rows.append(dict(L=L, week=e.week, train=e.train, x=(c[b] / c[a] - 1) - (s[b] / s[a] - 1) - 0.001))
X = pd.DataFrame(rows)
print("PRE-EARNINGS RUN-UP: buy L days before the report, sell at the last close before it (excess vs SPY, after 0.10% cost)")
for L in [3, 5, 10]:
    for tr in [True, False]:
        x = X[(X.L == L) & (X.train == tr)]; g = x.groupby("week").x.mean()
        print(f"  L={L:>2} {'train 22-24' if tr else 'test 25-26 '}: n={len(x):>5}  avg {x.x.mean()*1e4:+5.0f}bps  win {(x.x>0).mean():.0%}  week-clustered t={g.mean()/g.std()*np.sqrt(len(g)):+.1f}")
