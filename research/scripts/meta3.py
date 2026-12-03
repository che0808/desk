exec(open("meta.py").read().split("def st(r):")[0].replace("range(36, len(M) - 1)", "range(WARM, len(M) - 1)").replace("hist.iloc[-12:].notna().all()", "hist.iloc[-3:].notna().all()"))
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 12
    return eq.iloc[-1] ** (1 / y) - 1, (1 - eq / eq.cummax()).max(), r.mean() / r.std() * np.sqrt(12)
WARM = 4
tbm = {1999: 4.7, 2000: 5.8, 2001: 3.4, 2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.2, 2006: 4.8, 2007: 4.4, 2008: 1.4, 2009: .15, 2010: .14, 2011: .05, 2012: .09, 2013: .06, 2014: .03, 2015: .05, 2016: .32, 2017: .93, 2018: 1.94, 2019: 2.06, 2020: .37, 2021: .05, 2022: 2.02, 2023: 5.07, 2024: 4.97, 2025: 4.2, 2026: 3.7}
ew = meta(lambda h, i: pd.Series(1.0, index=h.columns)); t5 = meta(topk(3, 5)); t3 = meta(topk(3, 3))
cm = pd.Series([tbm[d.year] / 1200 for d in ew.index], index=ew.index)
comb = 0.5 * (2 * ew - (cm + 0.015 / 12)) + 0.5 * t5
spy = M["SPY buy&hold"].loc[ew.index]
print("FROM 2000-01 (includes the dot-com crash):")
for k, r in [("SPY buy&hold", spy), ("EW all @1x", ew), ("Top-5 by 3m", t5), ("Top-3 by 3m", t3), ("COMBINED 50% EW@2x + 50% top-5", comb)]:
    a = st(r); p = [st(r[x:y])[0] for x, y in [("2000", "2008"), ("2009", "2018"), ("2019", "2026")]]
    print(f"   {k:<34} CAGR {a[0]:5.1%}  MaxDD {a[1]:4.0%}  Sharpe {a[2]:.2f}   2000-08 {p[0]:5.1%}  09-18 {p[1]:5.1%}  19-26 {p[2]:5.1%}")
yr = (1 + comb).groupby(comb.index.year).prod() - 1
print("   combined by year: " + " ".join(f"{y}:{v:+.0%}" for y, v in yr.items()))
print(f"   losing years: {(yr<0).sum()} of {len(yr)}; worst {yr.min():+.0%}; $10k -> ${10000*(1+comb).prod():,.0f} (SPY ${10000*(1+spy).prod():,.0f})")
comb.to_csv("data/meta_combined_2000.csv")
# what does it hold right now?
h = M.iloc[:len(M)]; x = h.iloc[-3:]; s = ((1 + x).prod() - 1).dropna().sort_values(ascending=False)
print("\nCURRENT top-5 by last 3 months (as of Nov 2026 close):\n" + s.head(8).map(lambda v: f"{v:+.1%}").to_string())
