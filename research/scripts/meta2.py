exec(open("meta.py").read().split("def st(r):")[0])
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 12
    return eq.iloc[-1] ** (1 / y) - 1, (1 - eq / eq.cummax()).max(), r.mean() / r.std() * np.sqrt(12)
O = pd.read_csv("data/meta_returns.csv", index_col=0, parse_dates=True)
tb = pd.Series({y: v for y, v in {2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.2, 2006: 4.8, 2007: 4.4, 2008: 1.4, 2009: .15, 2010: .14, 2011: .05, 2012: .09, 2013: .06, 2014: .03, 2015: .05, 2016: .32, 2017: .93, 2018: 1.94, 2019: 2.06, 2020: .37, 2021: .05, 2022: 2.02, 2023: 5.07, 2024: 4.97, 2025: 4.2, 2026: 3.7}.items()})
cm = pd.Series([tb[d.year] / 1200 for d in O.index], index=O.index)
print("1) LEVERING 'RUN EVERYTHING' (borrow T-bill + 1.5%)")
ew = O["Equal-weight ALL strategies (always run everything)"]
for Lv in [1, 1.5, 2, 2.5]:
    r = Lv * ew - (Lv - 1) * (cm + 0.015 / 12); a = st(r); p = [st(r[x:y])[0] for x, y in [("2002", "2008"), ("2009", "2018"), ("2019", "2026")]]
    print(f"   {Lv}x: CAGR {a[0]:5.1%}  MaxDD {a[1]:4.0%}  Sharpe {a[2]:.2f}   periods {p[0]:5.1%} {p[1]:5.1%} {p[2]:5.1%}")
print("\n2) IS STRATEGY-MOMENTUM LUCK?  Random 70% subsets of the library, 150 trials each")
rng = np.random.default_rng(7); cols = list(M.columns); res = {"EW all": [], "top-3 by 3m": [], "top-5 by 3m": [], "top-5 by 12m": []}
Mfull = M.copy()
for t in range(150):
    sub = list(rng.choice(cols, int(len(cols) * 0.7), replace=False))
    M = Mfull[sub]
    res["EW all"].append(st(meta(ew_f := (lambda h, i: pd.Series(1.0, index=h.columns))))[0])
    res["top-3 by 3m"].append(st(meta(topk(3, 3)))[0]); res["top-5 by 3m"].append(st(meta(topk(3, 5)))[0]); res["top-5 by 12m"].append(st(meta(topk(12, 5)))[0])
M = Mfull
R_ = pd.DataFrame(res)
print(R_.describe(percentiles=[.1, .5, .9]).loc[["mean", "10%", "50%", "90%"]].map(lambda x: f"{x:.1%}").to_string())
print(f"   top-5 by 3m beat EW-all in {(R_['top-5 by 3m'] > R_['EW all']).mean():.0%} of subsets; top-3 by 3m in {(R_['top-3 by 3m'] > R_['EW all']).mean():.0%}")
print("\n3) STRATEGY MOMENTUM vs a 'shuffled' control: same picks but using the ranking from a random past month (luck baseline)")
def rand_rank(h, i):
    j = rng.integers(3, len(h) - 1); x = h.iloc[j - 3:j]; s = (1 + x).prod() - 1
    return pd.Series(1.0, index=s.dropna().nlargest(5).index)
ctrl = [st(meta(rand_rank))[0] for _ in range(40)]
print(f"   random-month ranking top-5: median CAGR {np.median(ctrl):.1%}, 90th pct {np.percentile(ctrl, 90):.1%}  vs real top-5 by 3m {st(O['Chase winners: top-5 by 3m return'])[0]:.1%}")
print("\n4) COMBINED META: 50% EW-all @2x + 50% top-5 by 3m")
c = 0.5 * (2 * ew - (cm + 0.015 / 12)) + 0.5 * O["Chase winners: top-5 by 3m return"]
a = st(c); p = [st(c[x:y])[0] for x, y in [("2002", "2008"), ("2009", "2018"), ("2019", "2026")]]
print(f"   CAGR {a[0]:5.1%}  MaxDD {a[1]:4.0%}  Sharpe {a[2]:.2f}   periods {p[0]:5.1%} {p[1]:5.1%} {p[2]:5.1%}")
yr = (1 + c).groupby(c.index.year).prod() - 1; print("   by year: " + " ".join(f"{y}:{v:+.0%}" for y, v in yr.items()))
c.to_csv("data/meta_combined.csv")
