"""Cross-sectional stock factors on ~360 stocks, monthly, 2008-2026. Signal at month-end t, hold month t+1.
Quintile long-short and long-only top quintile vs equal-weight universe. Cost 0.20%/side x turnover.
CAVEAT: universe = companies alive in 2022-26 (survivorship bias, worst pre-2019 = train)."""
import json, glob, numpy as np, pandas as pd
TR = "/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/"
rows = []
for f in glob.glob(TR + "mcp-agent-get_equity_historicals-17963119*.txt"):
    for r in json.load(open(f))["data"]["results"]:
        for b in r["bars"]:
            if b.get("interpolated"): continue
            rows.append((r["symbol"], b["begins_at"][:7], float(b["close_price"]), float(b["high_price"])))
P = pd.DataFrame(rows, columns=["s", "m", "c", "h"]).drop_duplicates(["s", "m"])
C = P.pivot(index="m", columns="s", values="c").sort_index(); H = P.pivot(index="m", columns="s", values="h").sort_index()
R = C.pct_change(fill_method=None); R = R.mask(R.abs() > 1.5)
print(f"{C.shape[1]} stocks, {C.index[0]}..{C.index[-1]}; avg stocks with data per month {R.notna().sum(1).mean():.0f}")
sig = {
  "Momentum 12-1": C.shift(1) / C.shift(12) - 1,
  "Momentum 6-1": C.shift(1) / C.shift(6) - 1,
  "Low volatility (12m)": -R.rolling(12, min_periods=10).std(),
  "Short-term reversal (1m)": -R,
  "Near 52-week high": C / H.rolling(12).max(),
  "Momentum 12-1 in low-vol stocks": None,
}
fwd = R.shift(-1); ew = fwd.mean(axis=1)
def run(s):
    out_ls, out_lo, prevw = [], [], None
    for t in s.index:
        x = s.loc[t]; y = fwd.loc[t]; ok = x.notna() & y.notna()
        if ok.sum() < 50: out_ls.append(np.nan); out_lo.append(np.nan); continue
        q = pd.qcut(x[ok].rank(method="first"), 5, labels=False)
        top, bot = q[q == 4].index, q[q == 0].index
        w = pd.Series(0.0, index=C.columns); w[top] = 1 / len(top)
        to = (w - prevw).abs().sum() if prevw is not None else 1; prevw = w
        out_lo.append(y[top].mean() - y[ok].mean() - to * 0.002)   # excess over equal-weight
        out_ls.append(y[top].mean() - y[bot].mean() - 2 * to * 0.002)
    return pd.Series(out_ls, index=s.index), pd.Series(out_lo, index=s.index)
lv = -R.rolling(12, min_periods=10).std(); mom = sig["Momentum 12-1"]
sig["Momentum 12-1 in low-vol stocks"] = mom.where(lv.rank(axis=1, pct=True) > 0.5)
def st(x):
    x = x.dropna(); return f"{x.mean()*1200:+6.1f}%/yr t={x.mean()/x.std()*np.sqrt(len(x)):+5.1f}"
print(f"\n{'':<34}{'LONG-SHORT train 09-18':<26}{'test 19-26':<26}|  {'LONG top20% minus EW train':<28}{'test'}")
for k, s in sig.items():
    ls, lo = run(s)
    a, b = slice("2009-01", "2018-12"), slice("2019-01", "2026-12")
    print(f"{k:<34}{st(ls[a]):<26}{st(ls[b]):<26}|  {st(lo[a]):<28}{st(lo[b])}")
x = ew.dropna()
print(f"\nEqual-weight universe itself: {x['2019':].mean()*1200:.1f}%/yr in test")
