exec(open("./lt_engine.py").read())
SECT = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
def sector(k=3, lb=252, fma=200, fsym="SPY", skip=0):
    w = pd.DataFrame(0.0, index=ME, columns=SECT + ["CASH"])
    for t in ME:
        h = C.loc[:t, SECT]
        if len(h.dropna()) <= lb + skip: continue
        mom = h.iloc[-1 - skip] / h.iloc[-1 - lb] - 1; top = mom.nlargest(k).index
        on = 1.0 if (fma == 0 or C.loc[t, fsym] > C[fsym].loc[:t].iloc[-fma:].mean()) else 0.0
        w.loc[t, top] = on / k; w.loc[t, "CASH"] = 1 - on
    return run(w)
levs = lambda r, L, sp: L * r - (L - 1) * (cash + sp / 252)
print("Grid: lookback x top-k x filter MA  -> FULL 1999-2026 at 1x and 2x (2x uses borrow T-bill+1%)")
res = []
for lb in [63, 126, 189, 252]:
    for k in [2, 3, 4]:
        for fma in [0, 150, 200, 250]:
            r = sector(k, lb, fma); a = mstats(r, "1999-09"); b = mstats(levs(r, 2, 0.01), "1999-09")
            per = [mstats(levs(r, 2, .01), x, y)["CAGR"] for x, y in [("1999-09", "2008-12"), ("2009", "2018"), ("2019", "2026")]]
            res.append((lb, k, fma, a["CAGR"], a["MaxDD"], b["CAGR"], b["MaxDD"], *per))
D = pd.DataFrame(res, columns=["lookback", "top_k", "filterMA", "1x_CAGR", "1x_DD", "2x_CAGR", "2x_DD", "2x_99-08", "2x_09-18", "2x_19-26"])
pd.set_option("display.width", 200)
print(D.to_string(index=False, float_format=lambda x: f"{x:.1%}" if abs(x) < 5 else f"{x:.0f}"))
f = D[D.filterMA > 0]
print(f"\nWith a filter: median 2x CAGR {f['2x_CAGR'].median():.1%}, median 2x DD {f['2x_DD'].median():.0%}; "
      f"share of variants with every period > 8%: {((f[['2x_99-08','2x_09-18','2x_19-26']] > 0.08).all(1)).mean():.0%}")
print(f"No filter:   median 2x CAGR {D[D.filterMA==0]['2x_CAGR'].median():.1%}, median DD {D[D.filterMA==0]['2x_DD'].median():.0%}")
r = sector()
print("\nBorrow-cost sensitivity, default (12m, top3, 200d) at 2x / 2.5x:")
for sp in [0.01, 0.02, 0.03, 0.05]:
    print(f"  borrow T-bill+{sp:.0%}:  2x CAGR {mstats(levs(r,2,sp),'1999-09')['CAGR']:.1%}   2.5x CAGR {mstats(levs(r,2.5,sp),'1999-09')['CAGR']:.1%}")
