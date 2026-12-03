"""Shared engine: total-return approximations (price + assumed dividend yield), T-bill cash, leveraged sim."""
import pandas as pd, numpy as np
C = pd.read_csv("./data/long_close_fixed.csv", index_col=0, parse_dates=True)
C = C[C.index <= "2026-11-30"]
DIV = dict(SPY=1.8, DIA=2.0, IWM=1.3, QQQ=0.7, XLK=1.0, XLF=2.0, XLE=3.0, XLV=1.6, XLY=1.3, XLP=2.6, XLI=1.9, XLU=3.3, XLB=2.0,
           EFA=2.8, EEM=2.2, TLT=3.0, IEF=2.3, AGG=2.8, SHY=1.6, GLD=0, VNQ=4.0, DBC=0.5)
TB = {1999: 4.7, 2000: 5.8, 2001: 3.4, 2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.2, 2006: 4.8, 2007: 4.4, 2008: 1.4, 2009: 0.15, 2010: 0.14,
      2011: 0.05, 2012: 0.09, 2013: 0.06, 2014: 0.03, 2015: 0.05, 2016: 0.32, 2017: 0.93, 2018: 1.94, 2019: 2.06, 2020: 0.37, 2021: 0.05,
      2022: 2.02, 2023: 5.07, 2024: 4.97, 2025: 4.2, 2026: 3.7}
cash = pd.Series([TB[d.year] / 100 / 252 for d in C.index], index=C.index)
R = C.pct_change(fill_method=None)
for s, y in DIV.items():
    if s in R: R[s] = R[s] + y / 100 / 252
R["CASH"] = cash
def lev(sym, L, fee=0.0095, spread=0.004):
    """Daily-rebalanced L-x fund: L*r - (L-1)*(tbill+spread) - fee."""
    return L * R[sym] - (L - 1) * (cash + spread / 252) - fee / 252
for s in ["SPY", "QQQ", "TLT"]:
    R[s + "2x"] = lev(s, 2); R[s + "3x"] = lev(s, 3)
def run(W, cost=0.001):
    """W: target weights (rows dates, cols assets) decided at close t, earn t+1."""
    W = W.reindex(R.index).ffill().fillna(0)
    Rr = R[W.columns].fillna(0)
    return (W.shift(1) * Rr).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * cost / 2
def mstats(r, start=None, end=None):
    r = r[start:end].dropna(); r = r[r.ne(0).idxmax():] if r.ne(0).any() else r
    eq = (1 + r).cumprod(); y = len(r) / 252
    yr = (1 + r).groupby(r.index.year).prod() - 1
    return dict(CAGR=eq.iloc[-1] ** (1 / y) - 1, MaxDD=(1 - eq / eq.cummax()).max(),
                Sharpe=(r - cash.reindex(r.index)).mean() / r.std() * np.sqrt(252), Worst_yr=yr.min(), eq=eq)
month_end = C.index.to_series().groupby(C.index.to_period("M")).transform("max") == C.index.to_series()
ME = C.index[month_end.values]
