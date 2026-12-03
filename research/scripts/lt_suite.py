exec(open("scripts/lt_engine.py").read())
S = {}
def W1(sym, sig=None):
    w = pd.DataFrame(0.0, index=C.index, columns=[sym, "CASH"])
    s = pd.Series(1.0, index=C.index) if sig is None else sig.astype(float)
    w[sym] = s; w["CASH"] = 1 - s; return w
sma = lambda s, n: C[s] > C[s].rolling(n).mean()
# --- benchmarks
S["SPY buy&hold"] = run(W1("SPY")); S["QQQ buy&hold"] = run(W1("QQQ"))
S["60/40 SPY/IEF (monthly rebal)"] = run(pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=ME))
# --- trend / leverage (Faber 200d, Gayed-Bilello)
for base in ["SPY", "QQQ"]:
    for L in ["", "2x", "3x"]:
        S[f"{base}{L or ' 1x'} + 200d trend"] = run(W1(base + L, sma(base, 200)))
    S[f"{base}3x buy&hold"] = run(W1(base + "3x"))
# trend with a 2% band to cut whipsaw, decided only at month-end (Faber 10-month)
for base in ["SPY", "QQQ"]:
    m10 = (C[base] > C[base].rolling(210).mean()).where(month_end.values).ffill()
    S[f"{base}3x + 10-month trend (monthly check)"] = run(W1(base + "3x", m10))
# --- Antonacci Global Equities Momentum (SPY vs EFA vs bonds, 12m)
w = pd.DataFrame(0.0, index=ME, columns=["SPY", "EFA", "AGG"])
for t in ME:
    h = C.loc[:t]
    if h["AGG"].notna().sum() < 253 or h["EFA"].notna().sum() < 253: continue
    m = h.iloc[-1] / h.iloc[-253] - 1
    tb = (1 + cash.loc[:t].iloc[-252:]).prod() - 1
    if m["SPY"] > tb: w.loc[t, "SPY" if m["SPY"] >= m["EFA"] else "EFA"] = 1
    else: w.loc[t, "AGG"] = 1
S["Dual Momentum GEM (Antonacci)"] = run(w)
# --- Faber GTAA5: SPY EFA IEF VNQ DBC, each 20% if above 10m SMA else cash
assets = ["SPY", "EFA", "IEF", "VNQ", "DBC"]; w = pd.DataFrame(0.0, index=ME, columns=assets + ["CASH"])
for t in ME:
    h = C.loc[:t, assets]
    if h.notna().sum().min() < 210: continue
    up = h.iloc[-1] > h.iloc[-210:].mean()
    w.loc[t, assets] = up.astype(float) * 0.2; w.loc[t, "CASH"] = 1 - w.loc[t, assets].sum()
S["Faber GTAA5 (10-month trend)"] = run(w)
# --- Sector momentum top 3 (12m) + top 3 with 200d market filter
SECT = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
def sector(filt=False, k=3, lb=252):
    w = pd.DataFrame(0.0, index=ME, columns=SECT + ["CASH"])
    for t in ME:
        h = C.loc[:t, SECT]
        if len(h.dropna()) <= lb: continue
        mom = h.iloc[-1] / h.iloc[-1 - lb] - 1; top = mom.nlargest(k).index
        on = 1.0 if (not filt or C.loc[t, "SPY"] > C["SPY"].loc[:t].iloc[-200:].mean()) else 0.0
        w.loc[t, top] = on / k; w.loc[t, "CASH"] = 1 - on
    return run(w)
S["Sector momentum top-3"] = sector(); S["Sector momentum top-3 + SPY 200d filter"] = sector(True)
# --- HFEA: 55% 3x SPY / 45% 3x TLT, quarterly rebalance
qe = [t for t in ME if t.month in (3, 6, 9, 12)]
S["HFEA 55/45 UPRO/TMF (sim, quarterly)"] = run(pd.DataFrame({"SPY3x": 0.55, "TLT3x": 0.45}, index=qe).loc["2002-09":])
# --- vol targeting QQQ
vol = R["QQQ"].rolling(20).std() * np.sqrt(252)
w = pd.DataFrame({"QQQ": (0.20 / vol).clip(upper=1), "QQQ2x": ((0.20 / vol).clip(1, 2) - 1)}); w["QQQ"] = w["QQQ"] - w["QQQ2x"]
w["QQQ2x"] = ((0.20 / vol).clip(upper=2) - 1).clip(lower=0); w["QQQ"] = (0.20 / vol).clip(upper=1) - w["QQQ2x"]; w["CASH"] = 1 - w.QQQ - w.QQQ2x
S["QQQ vol-target 20% (max 2x)"] = run(w)
# --- mixed: 50% QQQ3x-trend + 50% GEM style? keep: risk parity of trend sleeves
S["50% QQQ3x+200d  /  50% Sector-mom+filter"] = 0.5 * S["QQQ3x + 200d trend"] + 0.5 * S["Sector momentum top-3 + SPY 200d filter"]
S["Previous combo 40/40/20"] = 0.4 * S["QQQ vol-target 20% (max 2x)"] + 0.4 * S["Sector momentum top-3"] + 0.2 * S["QQQ3x + 200d trend"]
periods = [("1999-09", "2026-11", "FULL 1999-2026"), ("1999-09", "2008-12", "1999-2008 (2 crashes)"), ("2009-01", "2018-12", "2009-2018"), ("2019-01", "2026-11", "2019-2026")]
print(f"{'Strategy':<44}" + "".join(f"{p[2]:>28}" for p in periods) + f"{'worst yr':>9}{'5y>SPY':>8}")
print(f"{'':<44}" + "".join(f"{'CAGR  MaxDD  Sh':>28}" for p in periods))
spy5 = (1 + S["SPY buy&hold"]).rolling(1260).apply(np.prod, raw=True)
for k, r in S.items():
    line = f"{k:<44}"
    for a, b, _ in periods:
        m = mstats(r, a, b); line += f"{m['CAGR']:>12.1%}{m['MaxDD']:>8.0%}{m['Sharpe']:>7.2f} "
    full = mstats(r, "1999-09")
    r5 = (1 + r.fillna(0)).rolling(1260).apply(np.prod, raw=True)
    beat = (r5 > spy5)[r.index >= "2004-09"].mean()
    print(line + f"{full['Worst_yr']:>9.0%}{beat:>8.0%}")
pd.DataFrame(S).to_csv("data/lt_returns.csv")
