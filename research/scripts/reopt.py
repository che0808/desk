exec(open("./lt_engine.py").read())
exec(open("lt_sector_robust.py").read().split('levs = ')[0].split("SECT = ")[1].join(["SECT = ", ""]) if False else "")
SECT = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
def sector(k, lb, fma):
    w = pd.DataFrame(0.0, index=ME, columns=SECT + ["CASH"])
    for t in ME:
        h = C.loc[:t, SECT]
        if len(h.dropna()) <= lb: continue
        mom = h.iloc[-1] / h.iloc[-1 - lb] - 1; top = mom.nlargest(k).index
        on = 1.0 if (fma == 0 or C.loc[t, "SPY"] > C["SPY"].loc[:t].iloc[-fma:].mean()) else 0.0
        w.loc[t, top] = on / k; w.loc[t, "CASH"] = 1 - on
    return run(w)
V = {}
for lb in [63, 126, 189, 252]:
    for k in [2, 3, 4]:
        for fma in [0, 150, 200, 250]: V[f"sect lb{lb} k{k} f{fma}"] = sector(k, lb, fma)
wk = C.index.to_series().groupby(C.index.to_period("W")).transform("max") == C.index.to_series()
for n in [100, 150, 200, 250, 300]:
    for fq, mask in [("d", None), ("w", wk.values), ("m", month_end.values)]:
        sig = (C.SPY > C.SPY.rolling(n).mean()).astype(float)
        if mask is not None: sig = sig.where(mask).ffill()
        V[f"spy3x {fq}{n}"] = run(pd.DataFrame({"SPY3x": sig, "CASH": 1 - sig}))
V = pd.DataFrame(V)
def wf(cols, lookback_y, score):
    out = []
    for y in range(2003, 2027):
        tr = V.loc[f"{y-lookback_y}":f"{y-1}", cols]
        s = tr.mean() / tr.std() if score == "sharpe" else (1 + tr).prod()
        out.append(V.loc[str(y), s.idxmax()])
    return pd.concat(out)
def st(r):
    r = r.dropna(); eq = (1 + r).cumprod(); y = len(r) / 252
    return f"CAGR {eq.iloc[-1]**(1/y)-1:5.1%}  MaxDD {(1-eq/eq.cummax()).max():4.0%}"
for fam in ["sect", "spy3x"]:
    cols = [c for c in V if c.startswith(fam)]
    per = {c: (1 + V.loc["2003":, c]).prod() ** (252 / len(V.loc["2003":])) - 1 for c in cols}
    med = sorted(per.values())[len(per) // 2]; best = max(per, key=per.get)
    print(f"\n{fam.upper()} family ({len(cols)} variants), 2003-2026:")
    print(f"   median fixed variant CAGR {med:.1%};  best-in-hindsight {best} {per[best]:.1%} (unknowable in advance)")
    for lb in [3, 5, 10]:
        for sc in ["sharpe", "return"]:
            print(f"   re-optimize every Jan on last {lb:>2}y by {sc:<6}: {st(wf(cols, lb, sc))}")
