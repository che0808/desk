"""Meta-strategies over the strategy library. Decisions at each month-end use only past months. Switching cost 0.2% of turnover."""
import pandas as pd, numpy as np
D = pd.read_csv("data/strategy_library.csv", index_col=0, parse_dates=True)
for c in D: D.loc[:D[c].ne(0).idxmax() - pd.Timedelta(days=1), c] = np.nan   # not live before its data starts
M = D.resample("ME").apply(lambda x: (1 + x).prod() - 1 if x.notna().any() else np.nan)
spy = pd.read_csv("data/long_close_fixed.csv", index_col=0, parse_dates=True).SPY.resample("ME").last()
up = (spy > spy.rolling(10).mean()); vol = M["SPY buy&hold"].rolling(3).std(); hv = vol > vol.rolling(36, min_periods=12).median()
regime = up.map({True: "UP", False: "DN"}) + "/" + hv.map({True: "HV", False: "LV"})
def meta(pick):
    rets, prev = [], pd.Series(dtype=float)
    for i in range(36, len(M) - 1):
        hist = M.iloc[:i + 1]; avail = M.columns[M.iloc[i + 1].notna() & hist.iloc[-12:].notna().all()]
        w = pick(hist[avail], i)
        w = w / w.sum() if w.sum() > 0 else w
        to = w.sub(prev, fill_value=0).abs().sum(); prev = w
        rets.append((M.index[i + 1], (M.iloc[i + 1][w.index] * w).sum() - to * 0.002))
    return pd.Series(dict(rets))
def topk(n, k, score="ret"):
    def f(h, i):
        x = h.iloc[-n:]; s = (1 + x).prod() - 1 if score == "ret" else x.mean() / x.std()
        return pd.Series(1.0, index=s.nlargest(k).index)
    return f
def ew(h, i): return pd.Series(1.0, index=h.columns)
def invvol(h, i): v = h.iloc[-12:].std(); return 1 / v
def ew_drop_losers(h, i): s = (1 + h.iloc[-12:]).prod() - 1; return pd.Series(1.0, index=s[s > 0].index) if (s > 0).any() else pd.Series(1.0, index=h.columns)
def regime_pick(k):
    def f(h, i):
        rg = regime.reindex(h.index); now = rg.iloc[-1]
        past = h[(rg == now).values][:-1]
        if len(past) < 12: return pd.Series(1.0, index=h.columns)
        s = past.mean() / past.std(); return pd.Series(1.0, index=s.nlargest(k).index)
    return f
methods = {"Equal-weight ALL strategies (always run everything)": ew, "Risk-parity ALL (inverse volatility)": invvol,
           "Equal-weight, drop 12m losers": ew_drop_losers,
           **{f"Chase winners: top-{k} by {n}m return": topk(n, k) for n in (1, 3, 6, 12) for k in (1, 3, 5)},
           **{f"Chase winners: top-{k} by {n}m Sharpe": topk(n, k, "sh") for n in (6, 12, 36) for k in (3, 5)},
           **{f"Condition-based: top-{k} for current regime": regime_pick(k) for k in (1, 3, 5)}}
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 12
    return eq.iloc[-1] ** (1 / y) - 1, (1 - eq / eq.cummax()).max(), r.mean() / r.std() * np.sqrt(12)
out = {}
bench = {"SPY buy&hold": M["SPY buy&hold"], "Blend D (fixed, from playbook)": None}
print(f"{'Method (2002-09 .. 2026-11)':<54}{'CAGR':>7}{'MaxDD':>7}{'Sharpe':>7}   {'2002-08':>8}{'2009-18':>8}{'2019-26':>8}")
for k, f in methods.items():
    r = meta(f); out[k] = r
for k, r in list(out.items()) + [("SPY buy&hold", M["SPY buy&hold"].loc[out[next(iter(out))].index])]:
    a = st(r); p = [st(r[x:y])[0] for x, y in [("2002", "2008"), ("2009", "2018"), ("2019", "2026")]]
    print(f"{k:<54}{a[0]:>7.1%}{a[1]:>7.0%}{a[2]:>7.2f}   {p[0]:>8.1%}{p[1]:>8.1%}{p[2]:>8.1%}")
pd.DataFrame(out).to_csv("data/meta_returns.csv")
