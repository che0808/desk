exec(open("century.py").read().split("rows = {}")[0])
I = mon(ind.where(ind > -0.99))
def indmom(lb, k, skip=1, cost=0.005):
    score = ((1 + I).rolling(lb).apply(np.prod, raw=True) - 1).shift(1 + skip)
    picks, prev, out = None, set(), []
    for t in I.index:
        s = score.loc[t].dropna()
        if len(s) < k: out.append(np.nan); continue
        top = set(s.nlargest(k).index); turn = len(top - prev) / k; prev = top
        out.append(I.loc[t, list(top)].mean() - turn * cost)
    return pd.Series(out, index=I.index)
def eras(r): return [st(r[x:y])[0] for x, y in ERAS]
print("1) INDUSTRY MOMENTUM ROBUSTNESS (49 industries; cost 0.5% per side on turnover)  -> CAGR full / each era; market:", " ".join(f"{e:.1%}" for e in eras(MKT)))
grid = []
for lb in [3, 6, 9, 12]:
    for k in [3, 5, 10]:
        r = indmom(lb, k, skip=1 if lb >= 6 else 0); a = st(r["1927":])
        e = eras(r); grid.append((lb, k, a[0], a[1], *e, sum(x > m for x, m in zip(e, eras(MKT)))))
G = pd.DataFrame(grid, columns=["lookback_m", "top_k", "CAGR", "MaxDD", "27-49", "50-74", "75-99", "00-26", "eras_beat"])
print(G.to_string(index=False, float_format=lambda x: f"{x:.1%}"))
print(f"   {(G.eras_beat == 4).mean():.0%} of 12 variants beat the market in all 4 eras; median CAGR {G.CAGR.median():.1%}")
print("\n2) FACTOR MOMENTUM without the untradeable reversal factor, cost 0.2%/month")
F2 = pd.DataFrame({"SMB": mon(ff.SMB), "HML": mon(ff.HML), "MOM": mon(mom.Mom)})
fm = F2.where(((1 + F2).rolling(12).apply(np.prod, raw=True) - 1).shift(1) > 0).mean(axis=1).fillna(0) - 0.002
print("   factor momentum (SMB/HML/MOM) excess:", " ".join(f"{e:.1%}" for e in eras(fm)), "| full", f"{st(fm['1927':])[0]:.1%}")
print("   NOTE: long-short factors need shorting; returns here are excess over T-bills, before shorting fees")
print("\n3) COMBINATIONS (monthly rebalance), market trend filter = market above 10-month average")
SV = Q["SMALL HiBM"] - 0.001; LV = Q["BIG HiBM"]; IM = indmom(12, 5)
trf = lambda r: r.where(tr == True, RF)
lev = lambda r, L: L * r - (L - 1) * (RF + 0.015 / 12)
combos = {"Market": MKT, "Industry mom": IM, "Small value": SV,
          "50/50 industry mom + small value": 0.5 * IM + 0.5 * SV,
          "50/50 + trend filter": trf(0.5 * IM + 0.5 * SV),
          "50/50 + trend @1.5x": trf(lev(0.5 * IM + 0.5 * SV, 1.5)),
          "50/50 + trend @2x": trf(lev(0.5 * IM + 0.5 * SV, 2))}
print(f"   {'':<32}{'CAGR':>7}{'MaxDD':>7}" + "".join(f"{a+'-'+b[2:]:>10}" for a, b in ERAS) + f"{'worst yr':>9}{'$1 in 1927 ->':>16}")
for k, r in combos.items():
    r = r["1927":]; a = st(r); yr = (1 + r).groupby(r.index.year).prod() - 1
    print(f"   {k:<32}{a[0]:>7.1%}{a[1]:>7.0%}" + "".join(f"{e:>10.1%}" for e in eras(r)) + f"{yr.min():>9.0%}{(1+r).prod():>16,.0f}")
pd.DataFrame(combos).to_pickle(E + "century_combos.pkl")
