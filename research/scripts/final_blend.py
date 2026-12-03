exec(open("./lt_engine.py").read())
import json
S = pd.read_csv("data/lt_returns.csv", index_col=0, parse_dates=True)
levs = lambda r, L, sp=0.015: L * r - (L - 1) * (cash + sp / 252)
lev3 = S["SPY3x + 10-month trend (monthly check)"]; sect2 = levs(S["Sector momentum top-3 + SPY 200d filter"], 2)
g = [(x["begins_at"][:10], float(x["close_price"])) for b in json.load(open("/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/mcp-agent-get_equity_historicals-1796311533027-jqv2h8.txt"))["data"]["results"] if b["symbol"] == "GBTC" for x in b["bars"] if not x.get("interpolated")]
gb = pd.Series(dict(g)); gb.index = pd.to_datetime(gb.index); gb = gb.reindex(C.index).ffill()
w = sum((gb > gb.rolling(n).mean()).astype(float) for n in (20, 50, 100)) / 3
crypto = (w.shift(1) * gb.pct_change(fill_method=None) + (1 - w.shift(1)) * cash - w.diff().abs() * 0.001).fillna(cash)
P = {"SPY buy&hold": S["SPY buy&hold"], "QQQ buy&hold": S["QQQ buy&hold"],
     "A) 100% SPY3x + 10-month trend": lev3,
     "B) 100% sector-mom+filter @2x": sect2,
     "C) 50% A + 50% B": 0.5 * lev3 + 0.5 * sect2,
     "D) 45% A + 45% B + 10% crypto trend": 0.45 * lev3 + 0.45 * sect2 + 0.10 * crypto,
     "E) 50% SPY + 50% A (half-aggressive)": 0.5 * S["SPY buy&hold"] + 0.5 * lev3}
print(f"{'':<40}{'CAGR':>7}{'MaxDD':>7}{'Sharpe':>7}{'Worst yr':>9}  {'$10k (27y)':>12}")
for k, r in P.items():
    m = mstats(r, "1999-09"); print(f"{k:<40}{m['CAGR']:>7.1%}{m['MaxDD']:>7.0%}{m['Sharpe']:>7.2f}{m['Worst_yr']:>9.0%}  {10000*m['eq'].iloc[-1]:>12,.0f}")
Y = pd.DataFrame({k: (1 + r["1999-09":]).groupby(r["1999-09":].index.year).prod() - 1 for k, r in P.items()})
print("\nYEAR BY YEAR"); print((Y * 100).round(0).astype(int).to_string())
Y.to_csv("data/final_years.csv"); pd.DataFrame({k: mstats(r, "1999-09")["eq"] for k, r in P.items()}).to_csv("data/final_equity.csv")
