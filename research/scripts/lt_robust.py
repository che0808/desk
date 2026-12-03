exec(open("./lt_engine.py").read())
S = pd.read_csv("data/lt_returns.csv", index_col=0, parse_dates=True)
def W1(sym, s):
    s = s.astype(float); return pd.DataFrame({sym: s, "CASH": 1 - s})
print("1) ROBUSTNESS: 3x trend, every MA length x check frequency (FULL 1999-2026 CAGR / MaxDD)")
wk = C.index.to_series().groupby(C.index.to_period("W")).transform("max") == C.index.to_series()
for base in ["SPY", "QQQ"]:
    for freq, mask in [("daily", None), ("weekly", wk.values), ("monthly", month_end.values)]:
        line = f"  {base}3x {freq:<8}"
        for n in [100, 150, 200, 250, 300]:
            sig = C[base] > C[base].rolling(n).mean()
            if mask is not None: sig = sig.astype(float).where(mask).ffill()
            m = mstats(run(W1(base + "3x", sig)), "1999-09"); line += f"  {n}d {m['CAGR']:5.1%}/{m['MaxDD']:3.0%}"
        print(line)
print("\n2) LEVERING THE STEADY STRATEGIES (return stream x L, borrowing at T-bill+0.5%+0.5% fee)")
def levs(r, L): return L * r - (L - 1) * (cash + 0.01 / 252)
base = {"Sector mom + 200d filter": S["Sector momentum top-3 + SPY 200d filter"], "GEM dual momentum": S["Dual Momentum GEM (Antonacci)"],
        "60/40": S["60/40 SPY/IEF (monthly rebal)"], "SPY 1x + 200d": S["SPY 1x + 200d trend"]}
base["Blend: 1/2 sector+filter, 1/2 GEM"] = 0.5 * base["Sector mom + 200d filter"] + 0.5 * base["GEM dual momentum"]
for k, r in base.items():
    for L in [1, 1.5, 2, 2.5]:
        rr = levs(r, L); a = mstats(rr, "1999-09"); p = [mstats(rr, x, y)["CAGR"] for x, y in [("1999-09", "2008-12"), ("2009", "2018"), ("2019", "2026")]]
        print(f"  {k:<36} {L}x  CAGR {a['CAGR']:5.1%}  MaxDD {a['MaxDD']:4.0%}  Sharpe {a['Sharpe']:.2f}  worst yr {a['Worst_yr']:5.0%}   by period {p[0]:5.1%} {p[1]:5.1%} {p[2]:5.1%}")
print("\n3) CORRELATIONS of monthly returns")
M = S.resample("ME").apply(lambda x: (1 + x).prod() - 1)["2003":]
cols = ["SPY buy&hold", "SPY3x + 10-month trend (monthly check)", "Dual Momentum GEM (Antonacci)", "Sector momentum top-3 + SPY 200d filter", "HFEA 55/45 UPRO/TMF (sim, quarterly)"]
print(M[cols].corr().round(2).to_string())
