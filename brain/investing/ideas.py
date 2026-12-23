"""Trading ideas for the lab. Each one starts from a person, not a chart: who has to trade, and why they keep doing it.

Write the reason and the numbers BEFORE running. Changing a rule after seeing its result is a new idea with a
new name; the ledger counts both. rule(P, cal, **params) gets closing prices up to today and returns today's target weights.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]


@dataclass
class Idea:
    name: str
    why: str
    rule: object
    params: dict
    market: dict                    # what plain holding would have earned; the edge is measured after removing it
    neighbours: list = field(default_factory=list)
    related: dict = field(default_factory=dict)
    known_ahead: bool = False       # True only when the rule needs nothing but the calendar
    warmup: int = 260


IDEAS = {}


def add(**k):
    IDEAS[k["name"]] = Idea(**k)


def blank(P, cols):
    return pd.DataFrame(0.0, index=P.index, columns=cols)


def hold_after(signal, days):
    """True on the signal day and the next days-1."""
    return signal.astype(float).rolling(days, min_periods=1).max() > 0


def on_schedule(W, when):
    """Keep weights fixed between rebalance days."""
    return W.where(when, axis=0).ffill().fillna(0.0)


def month_end_bonds(P, cal, asset="TLT", days=5):
    W = blank(P, [asset])
    # Decided the close before the window opens, so the last `days` sessions are the ones held.
    left = cal["left"].reindex(P.index)
    W[asset] = ((left <= days + 1) & (left > 1)).astype(float)
    return W


add(name="month-end-bonds", rule=month_end_bonds, params=dict(asset="TLT", days=5), market={"bond": "TLT"}, known_ahead=True, warmup=5,
    why="Bond index funds must buy longer bonds when the index resets at month end; pension money arrives then too. They buy on a date, not a price.",
    neighbours=[dict(asset="TLT", days=d) for d in (3, 4, 6, 7)],
    related={"IEF": dict(params=dict(asset="IEF"), market={"b": "IEF"}), "AGG": dict(params=dict(asset="AGG"), market={"b": "AGG"})})


def rebalancing_flow(P, cal, days=5, gap=0.0):
    left, W = cal["left"].reindex(P.index), blank(P, ["SPY", "TLT"])
    start = P[["SPY", "TLT"]].groupby(P.index.to_period("M")).transform("first")
    lead = (P["SPY"] / start["SPY"] - P["TLT"] / start["TLT"]).where(left == days + 2)
    lead = lead.groupby(P.index.to_period("M")).ffill()
    window = (left <= days + 2) & (left > 2)
    W["TLT"] = (window & (lead > gap)).astype(float)
    W["SPY"] = (window & (lead < -gap)).astype(float)
    return W


add(name="rebalancing-flow", rule=rebalancing_flow, params=dict(days=5, gap=0.0), market={"stocks": "SPY", "bonds": "TLT"}, warmup=25,
    why="Funds that must hold 60% stocks, 40% bonds sell whichever won the month and buy whichever lost, right before month end.",
    neighbours=[dict(days=d, gap=g) for d in (4, 5, 6) for g in (0.0, 0.02)])


def forced_selling(P, cal, corr_window=21, rank=0.9, fall=0.05, hold=21):
    r = P[SECTORS].pct_change(fill_method=None)
    z = (r - r.rolling(corr_window).mean()) / r.rolling(corr_window).std()
    # Average pairwise correlation from the variance of the average z-score.
    n = len(SECTORS)
    c = (z.mean(axis=1).rolling(corr_window).var() * n - 1) / (n - 1)
    everyone_out = (c > c.rolling(756, min_periods=500).quantile(rank)) & (P["SPY"] / P["SPY"].rolling(63).max() - 1 < -fall)
    W = blank(P, ["SPY"])
    W["SPY"] = hold_after(everyone_out, hold).astype(float)
    return W


add(name="forced-selling", rule=forced_selling, params=dict(corr_window=21, rank=.9, fall=.05, hold=21), market={"stocks": "SPY"}, warmup=800,
    why="When every sector falls together, people are dumping whole portfolios to raise cash, not judging companies. Buy from them.",
    neighbours=[dict(corr_window=21, rank=k, fall=f, hold=h) for k in (.8, .9) for f in (.05, .08) for h in (10, 21, 42)])


def sector_reversal(P, cal, look=5, pick=3):
    past = P[SECTORS] / P[SECTORS].shift(look) - 1
    W = (past.rank(axis=1) <= pick).astype(float).div(pick).where(past.notna().all(axis=1), 0.0)
    friday = pd.Series(P.index.dayofweek, index=P.index) == 3    # decided Thursday, traded Friday's close
    return on_schedule(W, friday)


add(name="sector-reversal", rule=sector_reversal, params=dict(look=5, pick=3), market={"sectors": SECTORS},
    why="Someone in a hurry to leave a sector pays for speed. Whoever takes the other side for a week gets paid for waiting.",
    neighbours=[dict(look=l, pick=k) for l in (3, 5, 10) for k in (2, 3, 4)])


RISKY = SECTORS + ["IWM", "EFA", "EEM", "VNQ"]


def tax_loss_rebound(P, cal, pick=3, start_left=6, end_dom=15):
    left, dom, m = cal["left"].reindex(P.index), cal["dom"].reindex(P.index), pd.Series(P.index.month, index=P.index)
    year = P[RISKY] / P[RISKY].shift(240) - 1
    worst = (year.rank(axis=1) <= pick).astype(float).div(pick).where((year.notna().sum(axis=1) > pick), 0.0)
    W = worst.where((m == 12) & (left == start_left))
    out = (m == 1) & (dom == end_dom)
    W[out] = 0.0
    return W.ffill().fillna(0.0)


add(name="tax-loss-rebound", rule=tax_loss_rebound, params=dict(pick=3, start_left=6, end_dom=15), market={"stocks": "SPY"},
    why="In December people sell their losers to cut taxes, whatever they are worth. That pressure stops on January 1.",
    neighbours=[dict(pick=k, start_left=s, end_dom=d) for k in (2, 3, 4) for s in (4, 6, 9) for d in (15,)])


def defensive_lead(P, cal, look=63):
    safe, bold = P[["XLU", "XLP"]].pct_change(look, fill_method=None).mean(axis=1), P[["XLY", "XLK"]].pct_change(look, fill_method=None).mean(axis=1)
    W = blank(P, ["SPY"])
    monday = pd.Series(P.index.dayofweek, index=P.index) == 3
    W["SPY"] = (bold > safe).astype(float)
    return on_schedule(W, monday)


add(name="defensive-lead", rule=defensive_lead, params=dict(look=63), market={"stocks": "SPY"},
    why="Big funds that must stay invested hide in utilities and groceries first. That shows up before the index falls.",
    neighbours=[dict(look=l) for l in (21, 42, 84, 126)])


def near_high(P, cal, look=252, pick=3):
    close = P[SECTORS] / P[SECTORS].rolling(look).max()
    W = (close.rank(axis=1, ascending=False, method="first") <= pick).astype(float).div(pick).where(close.notna().all(axis=1), 0.0)
    return on_schedule(W, cal["left"].reindex(P.index) == 2)


add(name="near-the-high", rule=near_high, params=dict(look=252, pick=3), market={"sectors": SECTORS},
    why="People hesitate to buy at a one-year high, so good news is priced in slowly there.",
    neighbours=[dict(look=l, pick=k) for l in (126, 252) for k in (2, 3, 4)])


def bonds_stop_helping(P, cal, look=63, low=0.0):
    r = P[["SPY", "TLT"]].pct_change(fill_method=None)
    W = blank(P, ["SPY"])
    c = r["SPY"].rolling(look).corr(r["TLT"])
    W["SPY"] = np.where(c > low, 0.5, 1.0)
    W.loc[c.isna(), "SPY"] = 0.0
    return on_schedule(W, pd.Series(P.index.dayofweek, index=P.index) == 3)


add(name="bonds-stop-helping", rule=bonds_stop_helping, params=dict(look=63, low=0.0), market={"stocks": "SPY"},
    why="When stocks and bonds fall together, funds that size by risk must sell both. Hold less until that ends.",
    neighbours=[dict(look=l, low=c) for l in (42, 63, 126) for c in (0.0, 0.2)])


def breadth_thrust(P, cal, avg=50, low=0.25, high=0.75, within=20, hold=126):
    up = (P[SECTORS] > P[SECTORS].rolling(avg).mean()).mean(axis=1).where(P[SECTORS].shift(avg).notna().all(axis=1))
    thrust = (up > high) & (up.rolling(within).min() < low)
    W = blank(P, ["SPY"])
    W["SPY"] = hold_after(thrust, hold).astype(float)
    return W


add(name="breadth-thrust", rule=breadth_thrust, params=dict(avg=50, low=.25, high=.75, within=20, hold=126), market={"stocks": "SPY"},
    why="When nearly everything goes from falling to rising within a month, large buyers are refilling and need months to finish.",
    neighbours=[dict(avg=a, low=.25, high=.75, within=w, hold=h) for a in (50,) for w in (10, 20, 30) for h in (63, 126, 189)])
