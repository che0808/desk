"""Build a library of daily strategy return streams 1999-2026 (no look-ahead in any of them)."""
exec(open("./lt_engine.py").read())
import json
S = pd.read_csv("data/lt_returns.csv", index_col=0, parse_dates=True)
L = {k: S[k] for k in ["SPY buy&hold", "QQQ buy&hold", "60/40 SPY/IEF (monthly rebal)", "SPY 1x + 200d trend", "QQQ 1x + 200d trend",
                       "SPY3x + 10-month trend (monthly check)", "QQQ3x + 10-month trend (monthly check)", "Dual Momentum GEM (Antonacci)",
                       "Faber GTAA5 (10-month trend)", "Sector momentum top-3", "Sector momentum top-3 + SPY 200d filter",
                       "HFEA 55/45 UPRO/TMF (sim, quarterly)", "QQQ vol-target 20% (max 2x)"]}
def W1(sym, s):
    s = s.astype(float); return pd.DataFrame({sym: s, "CASH": 1 - s})
mtrend = lambda s, n=210: (C[s] > C[s].rolling(n).mean()).astype(float).where(month_end.values).ffill()
for s in ["TLT", "GLD", "EFA", "EEM", "IWM", "VNQ", "XLK"]:
    L[f"{s} + 10-month trend"] = run(W1(s, mtrend(s)))
L["TLT buy&hold"] = run(W1("TLT", pd.Series(1.0, index=C.index)))
L["GLD buy&hold"] = run(W1("GLD", pd.Series(1.0, index=C.index)))
idx = C.index; dom = idx.to_series().groupby(idx.to_period("M")).cumcount(); rdom = idx.to_series().groupby(idx.to_period("M")).cumcount(ascending=False)
L["SPY turn-of-month only"] = run(W1("SPY", (rdom == 0) | (dom <= 2)), 0.001)
L["SPY Nov-Apr only"] = run(W1("SPY", pd.Series(idx.month.isin([11, 12, 1, 2, 3, 4]), index=idx)))
# short-term mean reversion: SPY RSI2<10 & above 200d, exit RSI2>70
d = C.SPY.diff(); au = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); ad = (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean(); rsi = 100 - 100 / (1 + au / ad)
pos = np.zeros(len(idx)); cur = 0
for i, (r_, up) in enumerate(zip(rsi.values, (C.SPY > C.SPY.rolling(200).mean()).values)):
    if cur == 0 and r_ < 10 and up: cur = 1
    elif cur == 1 and r_ > 70: cur = 0
    pos[i] = cur
L["SPY RSI2 dip-buy (Connors)"] = run(W1("SPY", pd.Series(pos, index=idx)), 0.001)
g = [(x["begins_at"][:10], float(x["close_price"])) for b in json.load(open("/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/mcp-agent-get_equity_historicals-1796311533027-jqv2h8.txt"))["data"]["results"] if b["symbol"] == "GBTC" for x in b["bars"] if not x.get("interpolated")]
gb = pd.Series(dict(g)); gb.index = pd.to_datetime(gb.index); gb = gb.reindex(C.index).ffill()
w = sum((gb > gb.rolling(n).mean()).astype(float) for n in (20, 50, 100)) / 3
cr = (w.shift(1) * gb.pct_change(fill_method=None) + (1 - w.shift(1)) * cash - w.diff().abs() * 0.001)
cr[gb.rolling(100).count() < 100] = np.nan
L["Bitcoin (GBTC) trend"] = cr
LIB = pd.DataFrame(L)["1999-09":"2026-11"]
LIB.to_csv("data/strategy_library.csv")
print(LIB.shape, "\n", LIB.apply(lambda s: s.first_valid_index()).dt.date.value_counts().sort_index().to_string())
