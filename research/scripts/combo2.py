import json, numpy as np, pandas as pd
BASE = "./"
df = pd.read_csv(BASE + "data/day.csv", parse_dates=["t"]); df["t"] = df.t.dt.tz_localize(None)
C = df.pivot(index="t", columns="symbol", values="c"); R = C.pct_change(fill_method=None); SPLIT = "2019-01-01"
exec(open(BASE + "_combo_body.py").read().replace('print(', '(lambda *a, **k: None)('))
g = []
for b in json.load(open("/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/mcp-agent-get_equity_historicals-1796311533027-jqv2h8.txt"))["data"]["results"]:
    if b["symbol"] == "GBTC": g = [(x["begins_at"][:10], float(x["close_price"])) for x in b["bars"] if not x.get("interpolated")]
gb = pd.Series(dict(g)); gb.index = pd.to_datetime(gb.index); gb = gb.reindex(C.index).ffill()
rg = gb.pct_change(fill_method=None).fillna(0)
w = sum((gb > gb.rolling(n).mean()).astype(float) for n in (20, 50, 100)) / 3   # ensemble, not the best MA
crypto = (w.shift(1) * rg - w.diff().abs().fillna(0) * 0.001).fillna(0)
def m(r):
    r = r.dropna(); eq = (1 + r).cumprod(); y = len(r) / 252
    return f"CAGR {eq.iloc[-1]**(1/y)-1:6.1%}  MaxDD {(1-eq/eq.cummax()).max():5.1%}  Sharpe {r.mean()/r.std()*np.sqrt(252):.2f}"
st = "2019-01-01"
print("2019-01 .. 2026-12 (test period)")
print("  SPY                                 ", m(R.SPY[st:]))
print("  Crypto trend sleeve (GBTC, 3-MA avg)", m(crypto[st:]))
print("  Old combo 40/40/20                  ", m(combo[st:]))
for wc in (0.05, 0.10, 0.15):
    print(f"  Combo with {wc:.0%} crypto trend         ", m(((1 - wc) * combo + wc * crypto)[st:]))
print("  corr(crypto sleeve, combo):", round(crypto[st:].corr(combo[st:]), 2))
print("  2022+ only (after GBTC chosen):  combo", m(combo["2022":]), "| +10% crypto", m((0.9*combo+0.1*crypto)["2022":]))
