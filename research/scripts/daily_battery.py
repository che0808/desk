"""Daily / swing strategy battery.

Data: dividend+split-adjusted daily bars 2008-01-02 .. 2026-12-02.
Convention: signal computed from day t's close, position taken at day t's close
(market-on-close order), earns day t+1 close-to-close return.
Costs: 5 bps per side (0.10% round trip) on every position change.
Discipline: TRAIN = 2008-2018 (pick parameters here), TEST = 2019-2026 (judge here).
"""
import numpy as np, pandas as pd, itertools, sys

BASE = "./data/"
COST = 0.0005
TRAIN_END = "2019-01-01"

df = pd.read_csv(BASE + "day.csv", parse_dates=["t"])
df["t"] = df["t"].dt.tz_localize(None).dt.normalize()
P = {k: df.pivot(index="t", columns="symbol", values=k) for k in "ohlc"}
C, O, H, L = P["c"], P["o"], P["h"], P["l"]

ETFS = ["SPY", "QQQ", "IWM", "DIA", "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
STOCKS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "JPM", "XOM", "TSLA", "AMD"]
SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]

def rsi(c, n):
    d = c.diff(); up = d.clip(lower=0); dn = -d.clip(upper=0)
    au = up.ewm(alpha=1 / n, adjust=False).mean(); ad = dn.ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + au / ad)

def metrics(r, pos=None):
    r = r.dropna()
    if len(r) < 50:
        return None
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    dd = (1 - eq / eq.cummax()).max()
    sh = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0
    out = dict(cagr=cagr, sharpe=sh, mdd=dd)
    if pos is not None:
        p = pos.reindex(r.index).fillna(0)
        out["expo"] = (p != 0).mean()
        out["trades"] = int(((p != 0) & (p.shift(1).fillna(0) == 0)).sum())
    return out

def strat_returns(pos, sym):
    """pos: series of desired position (0/1/-1) set at close t; returns daily net returns."""
    ret = C[sym].pct_change()
    pos = pos.fillna(0)
    gross = pos.shift(1) * ret
    cost = pos.diff().abs().fillna(0) * COST
    return (gross - cost).where(C[sym].notna())

# ---------------- strategy definitions: f(sym, **params) -> position series ----------------
def s_buyhold(sym):
    return pd.Series(1.0, index=C.index).where(C[sym].notna())

def s_trend(sym, n=200):
    return (C[sym] > C[sym].rolling(n).mean()).astype(float)

def s_rsi2(sym, th=10, filt=True):
    c = C[sym]; r = rsi(c, 2); ma200 = c.rolling(200).mean(); ma5 = c.rolling(5).mean()
    pos = np.zeros(len(c)); inpos = False
    cv, rv, m2, m5 = c.values, r.values, ma200.values, ma5.values
    for i in range(len(c)):
        if np.isnan(cv[i]) or np.isnan(m2[i]):
            continue
        if not inpos and rv[i] < th and (not filt or cv[i] > m2[i]):
            inpos = True
        elif inpos and cv[i] > m5[i]:
            inpos = False
        pos[i] = inpos
    return pd.Series(pos, index=c.index)

def s_ibs(sym, th=0.2, filt=True):
    c, h, l = C[sym], H[sym], L[sym]
    ibs = (c - l) / (h - l).replace(0, np.nan)
    cond = ibs < th
    if filt:
        cond &= c > c.rolling(200).mean()
    return cond.astype(float)

def s_downdays(sym, n=3, filt=True):
    c = C[sym]; dn = (c.diff() < 0).astype(int)
    streak = dn.groupby((dn == 0).cumsum()).cumsum()
    pos = np.zeros(len(c)); inpos = False
    sv, cv, m2 = streak.values, c.values, c.rolling(200).mean().values
    for i in range(1, len(c)):
        if np.isnan(m2[i]):
            continue
        if not inpos and sv[i] >= n and (not filt or cv[i] > m2[i]):
            inpos = True
        elif inpos and cv[i] > cv[i - 1]:
            inpos = False
        pos[i] = inpos
    return pd.Series(pos, index=c.index)

def s_donchian(sym, entry=20, exit=10):
    c, h, l = C[sym], H[sym], L[sym]
    hi = h.rolling(entry).max().shift(1); lo = l.rolling(exit).min().shift(1)
    pos = np.zeros(len(c)); inpos = False
    for i in range(len(c)):
        if np.isnan(hi.values[i]):
            continue
        if not inpos and c.values[i] > hi.values[i]:
            inpos = True
        elif inpos and c.values[i] < lo.values[i]:
            inpos = False
        pos[i] = inpos
    return pd.Series(pos, index=c.index)

def s_tom(sym, before=1, after=3):
    """Turn of month: hold from `before` days before month end to `after` days into new month."""
    idx = C[sym].dropna().index
    s = pd.Series(idx, index=idx)
    m = s.dt.to_period("M")
    rank_from_end = s.groupby(m).rank(ascending=False)  # 1 = last day
    rank_from_start = s.groupby(m).rank()               # 1 = first day
    # position set at close t earns t+1: hold if t+1 is in window
    inwin = (rank_from_end <= before) | (rank_from_start <= after)
    pos = inwin.shift(-1).fillna(False).astype(float)
    return pos.reindex(C.index).fillna(0)

STRATS = {
    "Trend filter (above N-day MA)": (s_trend, {"n": [50, 100, 200]}),
    "RSI(2) dip-buy + 200MA filter": (s_rsi2, {"th": [5, 10, 15, 25]}),
    "RSI(2) dip-buy, no filter": (s_rsi2, {"th": [5, 10, 15], "filt": [False]}),
    "IBS<x close-to-close + 200MA": (s_ibs, {"th": [0.1, 0.2, 0.3]}),
    "N down days dip-buy + 200MA": (s_downdays, {"n": [2, 3, 4]}),
    "Donchian breakout (turtle)": (s_donchian, {"entry": [20, 55], "exit": [10, 20]}),
    "Turn of month": (s_tom, {"before": [1, 2], "after": [2, 3, 4]}),
}

def evaluate(universe, label):
    print(f"\n=== {label}: {', '.join(universe)} ===")
    print(f"{'Strategy':<34}{'best params (train)':<26}"
          f"{'TRAIN Sharpe':>13}{'TEST Sharpe':>12}{'TEST CAGR':>10}{'TEST MaxDD':>11}{'Expo':>6}{'#sym beat B&H Sharpe':>22}")
    # buy & hold reference
    bh = {s: strat_returns(s_buyhold(s), s) for s in universe}
    def port(rets):  # equal-weight portfolio of sleeves (daily rebalanced)
        return pd.concat(rets, axis=1).mean(axis=1, skipna=True)
    bhp = port(list(bh.values()))
    tr, te = metrics(bhp[:TRAIN_END]), metrics(bhp[TRAIN_END:])
    print(f"{'Buy & hold (equal weight)':<34}{'-':<26}{tr['sharpe']:>13.2f}{te['sharpe']:>12.2f}"
          f"{te['cagr']:>10.1%}{te['mdd']:>11.1%}{'100%':>6}")
    summary = []
    for name, (fn, grid) in STRATS.items():
        keys = list(grid)
        best = None
        for combo in itertools.product(*grid.values()):
            kw = dict(zip(keys, combo))
            pos = {s: fn(s, **kw) for s in universe}
            rets = {s: strat_returns(pos[s], s) for s in universe}
            p = port(list(rets.values()))
            m = metrics(p[:TRAIN_END])
            if best is None or m["sharpe"] > best[0]["sharpe"]:
                best = (m, kw, pos, rets, p)
        m_tr, kw, pos, rets, p = best
        allpos = pd.concat(pos, axis=1).mean(axis=1)
        m_te = metrics(p[TRAIN_END:], allpos)
        beat = sum(1 for s in universe
                   if (mt := metrics(rets[s][TRAIN_END:])) and mt["sharpe"] > metrics(bh[s][TRAIN_END:])["sharpe"])
        kws = ", ".join(f"{k}={v}" for k, v in kw.items())
        print(f"{name:<34}{kws:<26}{m_tr['sharpe']:>13.2f}{m_te['sharpe']:>12.2f}"
              f"{m_te['cagr']:>10.1%}{m_te['mdd']:>11.1%}{m_te['expo']:>6.0%}{beat:>12}/{len(universe)}")
        summary.append((name, kw, m_tr, m_te))
    return summary

# ---------------- portfolio-level rotation strategies ----------------
def rotation():
    print("\n=== Rotation strategies (monthly rebalance) ===")
    print(f"{'Strategy':<46}{'TRAIN Sharpe':>13}{'TEST Sharpe':>12}{'TEST CAGR':>10}{'TEST MaxDD':>11}")
    def run(weights_fn, universe):
        c = C[universe]
        ret = c.pct_change()
        month_end = c.index.to_series().groupby(c.index.to_period("M")).transform("max") == c.index.to_series()
        w = pd.DataFrame(np.nan, index=c.index, columns=universe)
        for t in c.index[month_end.values]:
            w.loc[t] = weights_fn(t)
        w = w.ffill().fillna(0)
        gross = (w.shift(1) * ret).sum(axis=1)
        cost = w.diff().abs().sum(axis=1).fillna(0) * COST
        return gross - cost
    rows = []
    spy = strat_returns(s_buyhold("SPY"), "SPY"); rows.append(("SPY buy & hold", spy))
    eqw = run(lambda t: pd.Series(1 / len(SECTORS), index=SECTORS), SECTORS); rows.append(("Equal-weight 9 sectors", eqw))
    for lb in [63, 126, 252]:
        for k in [3]:
            def f(t, lb=lb, k=k):
                h = C[SECTORS].loc[:t]
                if len(h) <= lb:
                    return pd.Series(0.0, index=SECTORS)
                mom = h.iloc[-1] / h.iloc[-lb - 1] - 1
                top = mom.nlargest(k).index
                return pd.Series([1 / k if s in top else 0 for s in SECTORS], index=SECTORS)
            rows.append((f"Sector momentum top{k}, {lb}d lookback", run(f, SECTORS)))
    U = ["SPY", "TLT", "GLD"]
    def dual(t):
        h = C[U].loc[:t]
        if len(h) < 253:
            return pd.Series(0.0, index=U)
        m = h.iloc[-1] / h.iloc[-253] - 1
        best = m.idxmax()
        return pd.Series([1.0 if (s == best and m[best] > 0) else 0.0 for s in U], index=U)
    rows.append(("Dual momentum SPY/TLT/GLD (12m)", run(dual, U)))
    rows.append(("60/40 SPY/TLT", run(lambda t: pd.Series([0.6, 0.4, 0], index=U), U)))
    for name, r in rows:
        a, b = metrics(r[:TRAIN_END]), metrics(r[TRAIN_END:])
        print(f"{name:<46}{a['sharpe']:>13.2f}{b['sharpe']:>12.2f}{b['cagr']:>10.1%}{b['mdd']:>11.1%}")

if __name__ == "__main__":
    evaluate(ETFS, "ETF universe")
    evaluate(STOCKS, "Mega-cap stocks")
    rotation()
