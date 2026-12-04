"""Batch 22: pre-2000 proxy of SIMPLE (top-5 + S&P/Nasdaq 2x trend legs) vs the full-pool equivalent, 1928-2026."""
import pandas as pd, numpy as np
X = "ext/"
F = pd.read_pickle(X + "F-F_Research_Data_Factors_daily.pkl"); rf = F["RF"]; mkt = F["Mkt-RF"] + rf
IND = pd.read_pickle(X + "10_Industry_Portfolios_daily.pkl")
P25 = pd.read_pickle(X + "25_Portfolios_5x5_Daily.pkl"); MOM = pd.read_pickle(X + "10_Portfolios_Prior_12_2_Daily.pkl")
g = pd.read_pickle(X + "old/GSPC.pkl")["close"]; nq = pd.read_pickle(X + "old/IXIC.pkl")["close"]
idx = mkt.index[mkt.index >= "1928-01-01"]
rf = rf.reindex(idx).fillna(0)
spx = (g.pct_change() + 0.035 / 252).reindex(idx)
ndq = (nq.pct_change() + 0.01 / 252).reindex(idx)
def x2(r): return 2 * r - (rf + 0.004 / 252) - 0.0095 / 252
def trend_stream(r, n=210):   # 2x fund with trend filter on its own price; cash (T-bills) when below
    px = (1 + r.fillna(0)).cumprod(); on = (px > px.rolling(n).mean()).shift(1).fillna(False) & r.notna()
    return pd.Series(np.where(on, x2(r.fillna(0)), rf), index=r.index).where(r.notna()) - on.astype(int).diff().abs().fillna(0) * 0.001
pool = {f"IND {c}": trend_stream(IND[c].reindex(idx)) for c in IND.columns}
for c in ["SMALL LoBM", "SMALL HiBM", "BIG LoBM", "BIG HiBM"]: pool[f"FF {c}"] = trend_stream(P25[c].reindex(idx))
pool["Mom top decile"] = trend_stream(MOM["Hi PRIOR"].reindex(idx)); pool["Mkt trend"] = trend_stream(mkt.reindex(idx))
pool["Mkt buy&hold 2x"] = x2(mkt.reindex(idx)); pool["S&P 200d trend"] = trend_stream(spx, 200)
pool["Nasdaq 200d trend"] = trend_stream(ndq, 200)
Pdf = pd.DataFrame(pool)
legS = trend_stream(spx, 200).fillna(rf); legQ = trend_stream(ndq, 200).fillna(legS)        # before 1971 the QQQ leg = S&P leg
o = pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").resample("ME").last().ffill().shift(2)
spm = (o / o.shift(12) - 1) > 0.25
spike = spm.reindex(idx, method="ffill").fillna(False).values
def run(kind):
    me = idx.to_series().groupby(idx.to_period("M")).transform("max") == idx.to_series()
    V = Pdf.values; n = len(idx); w = np.zeros(V.shape[1]); wl = (0.0, 0.0); out = np.zeros(n); eq = 1.0; hist = [1.0]; halted = False
    for i in range(1, n):
        r = np.nansum(w * np.nan_to_num(V[i])) + wl[0] * legS.iloc[i] + wl[1] * legQ.iloc[i] + (1 - w.sum() - sum(wl)) * rf.iloc[i]
        if halted or spike[i]: r = rf.iloc[i]
        out[i] = r; eq *= 1 + r; hist.append(eq)
        if not halted and eq / max(hist[-21:]) - 1 < -0.25: halted = True
        if me.iloc[i] and i > 260:
            halted = False
            live = [j for j in range(V.shape[1]) if not np.isnan(V[i - 63:i + 1, j]).any()]
            m = np.prod(1 + V[i - 62:i + 1, live], axis=0) - 1; top = [live[j] for j in np.argsort(-m)[:5]]
            new = np.zeros_like(w)
            if kind == "full": new[live] = 0.5 / len(live); new[top] += 0.1; nl = (0.0, 0.0)
            elif kind == "hybrid": new[top] = 0.1; new[live] += 0.25 / len(live); nl = (0.25, 0.0)
            else: new[top] = 0.1; nl = (0.25, 0.25)
            out[i] -= (np.abs(new - w).sum() + abs(nl[0] - wl[0]) + abs(nl[1] - wl[1])) * 0.001; w, wl = new, nl
    return pd.Series(out, index=idx)
def met(r):
    e = (1 + r).cumprod(); y = len(r) / 252; return e.iloc[-1] ** (1 / y) - 1, (1 - e / e.cummax()).max()
S = run("simple"); Fu = run("full"); Hy = run("hybrid")
print(f"{'era':11s}{'S&P buy&hold':>17s}{'FULL proxy':>17s}{'SIMPLE proxy':>17s}{'HYBRID proxy':>17s}")
for a, b in [("1929", "1949"), ("1950", "1974"), ("1975", "1999"), ("2000", "2013"), ("2014", "2026")]:
    row = [met(spx[a:b].fillna(0)), met(Fu[a:b]), met(S[a:b]), met(Hy[a:b])]
    print(f"{a}-{b[2:]:6s}" + "".join(f"{c:9.1%}/DD{d:3.0%}" + "  " for c, d in row))
