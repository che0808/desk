"""100-year tests (1926-2026), monthly decisions using only past data. Judged across four separate eras."""
import pandas as pd, numpy as np
E = "./ext/"
ff = pd.read_pickle(E + "F-F_Research_Data_Factors_daily.pkl"); mom = pd.read_pickle(E + "F-F_Momentum_Factor_daily.pkl")
rev = pd.read_pickle(E + "F-F_ST_Reversal_Factor_daily.pkl"); ind = pd.read_pickle(E + "49_Industry_Portfolios_daily.pkl")
p10 = pd.read_pickle(E + "10_Portfolios_Prior_12_2_Daily.pkl"); p25 = pd.read_pickle(E + "25_Portfolios_5x5_Daily.pkl")
f5 = pd.read_pickle(E + "F-F_Research_Data_5_Factors_2x3_daily.pkl")
mkt_d = ff["Mkt-RF"] + ff["RF"]; rf_d = ff["RF"]
mon = lambda r: (1 + r).resample("ME").prod() - 1
MKT, RF = mon(mkt_d), mon(rf_d)
ERAS = [("1927", "1949"), ("1950", "1974"), ("1975", "1999"), ("2000", "2026")]
def fred(s):
    x = pd.read_csv(E + f"fred_{s}.csv"); x.columns = ["d", "v"]; x["d"] = pd.to_datetime(x.d)
    return pd.to_numeric(x.set_index("d").v, errors="coerce").resample("ME").last()
UN, BAA, AAA, GS10, TB3 = fred("UNRATE"), fred("BAA"), fred("AAA"), fred("GS10"), fred("TB3MS")
def lag(sig, months=1): return sig.shift(months)   # economic data published with a delay: use last month's value
def st(r):
    r = r.dropna(); eq = (1 + r).cumprod(); y = len(r) / 12
    return eq.iloc[-1] ** (1 / y) - 1, (1 - eq / eq.cummax()).max()
rows = {}
def add(name, r, cost_turn=None):
    rows[name] = r
lvl = (1 + MKT).cumprod(); sma10 = lvl.rolling(10).mean()
add("Market buy & hold", MKT)
add("Treasury bills", RF)
tr = (lvl > sma10).shift(1)
add("Trend: market above 10-month avg, else T-bills", MKT.where(tr == True, RF) - tr.astype(float).diff().abs().fillna(0) * 0.001)
# growth-trend timing (UNRATE from 1948)
unr = lag(UN > UN.rolling(12).mean(), 2)  # 1 extra month publication lag
out = (lvl <= sma10).shift(1) & unr.reindex(MKT.index).fillna(False).astype(bool)
add("Growth-trend: exit only if trend down AND unemployment rising", MKT.where(~out, RF))
spr = lag(BAA - AAA, 1); wid = (spr > spr.rolling(12).mean()).reindex(MKT.index)
add("Credit: exit when BAA-AAA spread above its 12m avg", MKT.where(~wid.fillna(False).astype(bool), RF))
curve = lag(GS10 - TB3, 1).reindex(MKT.index)
add("Yield curve: exit when 10y < 3m (inverted)", MKT.where(~(curve < 0).fillna(False), RF))
# industry momentum: 49 industries, top 5 by 12-1 month return
I = mon(ind.where(ind > -0.99)); score = ((1 + I).rolling(11).apply(np.prod, raw=True) - 1).shift(2)
def topk(score, R, k):
    out = []
    for t in R.index:
        s = score.loc[t].dropna()
        out.append(R.loc[t, s.nlargest(k).index].mean() if len(s) >= k else np.nan)
    return pd.Series(out, index=R.index)
ind5 = topk(score, I, 5) - 0.002 * 0.6
add("Industry momentum: top 5 of 49 industries (12-1m)", ind5)
add("Industry momentum + market trend filter", ind5.where(tr == True, RF))
# momentum winners decile (long-only)
P = mon(p10); add("Momentum winners (top 10% of stocks by 12-1m)", P["Hi PRIOR"] - 0.004)
add("Momentum winners + market trend filter", (P["Hi PRIOR"] - 0.004).where(tr == True, RF))
add("Momentum losers (bottom 10%)", P["Lo PRIOR"])
Q = mon(p25); add("Small value stocks (smallest x cheapest 5x5)", Q["SMALL HiBM"]); add("Big growth stocks (biggest x most expensive)", Q["BIG LoBM"])
add("Large value stocks", Q["BIG HiBM"])
# factor premia (long-short, excess returns)
F = pd.DataFrame({"SMB size": mon(ff.SMB), "HML value": mon(ff.HML), "MOM momentum": mon(mom.Mom), "REV 1m reversal": mon(rev.ST_Rev),
                  "RMW profitability": mon(f5.RMW), "CMA investment": mon(f5.CMA)})
for c in F: add(f"Factor (long-short) {c}", F[c] + RF)
fm = F.where(((1 + F).rolling(12).apply(np.prod, raw=True) - 1).shift(1) > 0)
add("Factor momentum: hold factors up over last 12m", fm.mean(axis=1).fillna(0) + RF)
add("All factors equal-weight", F.mean(axis=1) + RF)
# calendar over 100y
add("Market Nov-Apr only (sell in May)", MKT.where(MKT.index.month.isin([11, 12, 1, 2, 3, 4]), RF))
smallq = mon(pd.read_pickle(E + "Portfolios_Formed_on_ME_daily.pkl")["Lo 10"]); add("Small caps (bottom 10%) January only", smallq.where(smallq.index.month == 1, RF))
# leverage on best ideas (financing RF+1%)
lev = lambda r, L: L * r - (L - 1) * (RF + 0.01 / 12)
add("2x market + 10-month trend", lev(MKT, 2).where(tr == True, RF))
add("3x market + 10-month trend", lev(MKT, 3).where(tr == True, RF))
add("2x industry momentum + trend", lev(ind5, 2).where(tr == True, RF))
add("2x momentum winners + trend", lev(P["Hi PRIOR"] - 0.004, 2).where(tr == True, RF))
print(f"{'':<62}{'FULL 1927-2026':>16}" + "".join(f"{a+'-'+b[2:]:>11}" for a, b in ERAS) + "  beats mkt in")
for k, r in rows.items():
    r = r["1927":]; a = st(r); eras = [st(r[x:y])[0] if r[x:y].notna().sum() > 24 else np.nan for x, y in ERAS]
    mk = [st(MKT[x:y])[0] for x, y in ERAS]
    beat = sum(1 for e, m in zip(eras, mk) if not np.isnan(e) and e > m); n = sum(1 for e in eras if not np.isnan(e))
    print(f"{k:<62}{a[0]:>8.1%} DD{a[1]:>4.0%}" + "".join(f"{e:>11.1%}" if not np.isnan(e) else f"{'-':>11}" for e in eras) + f"  {beat}/{n} eras")
pd.DataFrame(rows).to_pickle(E + "century_rows.pkl")
