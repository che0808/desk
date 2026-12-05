"""Daily dip-buy add-on check. Run at ~3:45-3:50pm ET on trading days: python3 scripts/dip_signals.py

Three rules (README "short-term dip signals"), each 0.5x of account, total add-on capped at 0.5x of account:
  A. SPY RSI(2) < 10 and SPY above its 200-day average -> buy SPY at the close; sell at the first close above the 5-day average.
  B. QQQ closes in the bottom 20% of its day's range (IBS < 0.2) -> buy QQQ at the close, sell at the next close.
  C. Monday and SPY is down on the day -> buy SPY at Monday's close, sell at Tuesday's close.
Uses the live price ~10 minutes before the close as the closing price (backtest: signal agreement ~90%).
Information only; it never places trades.
"""
import json, urllib.request, time
import numpy as np, pandas as pd

UA = {"User-Agent": "Mozilla/5.0"}


def bars(sym, rng, itv):
    d = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval={itv}", headers=UA), timeout=30))["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    ix = pd.to_datetime(d["timestamp"], unit="s", utc=True).tz_convert("America/New_York")
    return pd.DataFrame({k: q[k] for k in ["open", "high", "low", "close"]}, index=ix).dropna()


def daily_with_today(sym):
    dd = bars(sym, "5y", "1d"); dd.index = dd.index.normalize().tz_localize(None)
    intr = bars(sym, "1d", "5m")
    if len(intr):
        day = intr.index[-1].normalize().tz_localize(None)
        today = dict(open=intr.open.iloc[0], high=intr.high.max(), low=intr.low.min(), close=intr.close.iloc[-1])
        dd.loc[day] = pd.Series(today)
    return dd[~dd.index.duplicated(keep="last")].sort_index(), (intr.index[-1] if len(intr) else None)


def rsi2(p):
    d = p.diff(); up = d.clip(lower=0).ewm(alpha=1/2).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/2).mean()
    return 100 - 100 / (1 + up / dn)


spy, t_spy = daily_with_today("SPY")
qqq, _ = daily_with_today("QQQ")
p = spy.close; r = rsi2(p); ma200 = p.rolling(200).mean(); ma5 = p.rolling(5).mean()
inn = False
for t in p.index[-300:-1]:  # position state through yesterday
    if not inn and r[t] < 10 and p[t] > ma200[t]: inn = True
    elif inn and p[t] > ma5[t]: inn = False
d = p.index[-1]
print(f"Prices as of {t_spy} (treat as the close)")
if inn:
    a = "SELL SPY at the close (closed above 5-day avg)" if p[d] > ma5[d] else "HOLD SPY (not yet above 5-day avg)"
else:
    a = "BUY SPY at the close" if (r[d] < 10 and p[d] > ma200[d]) else "no trade"
print(f"A. SPY RSI(2) {r[d]:.0f} (buy <10), {'above' if p[d] > ma200[d] else 'BELOW'} 200-day avg -> {a}")
q = qqq.iloc[-1]; ibs = (q.close - q.low) / (q.high - q.low) if q.high > q.low else 0.5
qy = qqq.iloc[-2]; ibs_y = (qy.close - qy.low) / (qy.high - qy.low) if qy.high > qy.low else 0.5
b = ("BUY QQQ at the close" if ibs < 0.2 else "no new trade")
b += ("; SELL yesterday's QQQ at the close" if ibs_y < 0.2 and ibs >= 0.2 else ("; keep yesterday's QQQ (re-triggered)" if ibs_y < 0.2 else ""))
print(f"B. QQQ close-in-range {ibs:.2f} (buy <0.20) -> {b}")
mon = d.dayofweek == 0; down = p.iloc[-1] < p.iloc[-2]
c = "BUY SPY at the close, sell Tuesday's close" if (mon and down) else ("SELL Monday's SPY at the close" if d.dayofweek == 1 and p.index[-2].dayofweek == 0 and p.iloc[-2] < p.iloc[-3] else "no trade")
print(f"C. Monday-down rule: today {d.day_name()}, SPY {'down' if down else 'up'} -> {c}")
# Off-switch (README "before 2000"): trade a rule only while its trailing 3-year results are positive.
def offswitch(pos, c):
    r = c.pct_change(); held = pos.shift(1) > 0
    ex = (r - r.rolling(252).mean()).where(held, 0.0)
    return ex.rolling(756, min_periods=252).sum().iloc[-2]  # through yesterday
pA = pd.Series(0.0, index=p.index); state = False
for t in p.index:
    if not state and r[t] < 10 and p[t] > ma200[t]: state = True
    elif state and p[t] > ma5[t]: state = False
    pA[t] = float(state)
pB = ((qqq.close - qqq.low) / (qqq.high - qqq.low) < 0.2).astype(float)
pC = pd.Series(((p.index.dayofweek == 0) & (p.diff() < 0)).astype(float), index=p.index)
for nm, ps, cc in [("A", pA, p), ("B", pB, qqq.close), ("C", pC, p)]:
    v = offswitch(ps, cc)
    print(f"Off-switch {nm}: trailing 3-yr excess {v:+.1%} -> {'ON (trade it)' if v > 0 else 'OFF (skip this rule until it recovers)'}")
import os as _os, pandas as _pd
print("Size, Version A (margin): each rule 0.5x of account in exposure, total add-on at most 0.5x (if several fire, split it); use SSO/QLD at half that size.")
if _os.environ.get("BOOST") == "1":
    print("VERSION C (BOOST=1, batches 49, 114): when a rule fires, put the WHOLE dip reserve (20% of the account) into UPRO (rules A/C) or TQQQ (rule B); if two rules fire, split it equally.")
else:
    print("Version B (no margin): when a rule fires, put the WHOLE dip reserve (15% of the account) into SSO (rules A/C) or QLD (rule B); if two rules fire, split it equally.")
# Optional calendar trades with the idle dip reserve: UPRO in Version C, SSO in Version B (batches 52, 77, 86, 87).
_fund = 'UPRO' if _os.environ.get('BOOST') == '1' else 'SSO'
_hol = _pd.to_datetime(["2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
                        "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
                        "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"])
_t = _pd.Timestamp(d)
# batch 136: NYSE trading days (weekdays minus the holiday list), so a holiday on the month's last weekday or first days is handled
_bd = _pd.DatetimeIndex([x for x in _pd.bdate_range(_t - _pd.Timedelta(days=10), _t + _pd.Timedelta(days=60)) if x not in _hol])
_me = [x for i, x in enumerate(_bd[:-1]) if _bd[i + 1].month != x.month]
_nxt = min(x for x in _me if x >= _t); _i = _bd.get_loc(_nxt); _prev_bd = _bd[_i - 1]
_sell = _bd[_bd.to_period("M") == _bd[_i + 1].to_period("M")][2]
print(f"Optional turn-of-month trade (batches 52, 87): if no dip trade is open, buy {_fund} with the dip reserve at the close of {_prev_bd.date()} "
      f"and sell at the close of {_sell.date()} (3rd trading day of the month; NYSE holidays through 2027 accounted for).")
# batch 77: pre-holiday day (last session before an NYSE holiday). NYSE full-day closures; extend this list each year.
_up = [h for h in _hol if h > _t]
if _up:
    _h = _up[0]; _pre = _pd.bdate_range(_h - _pd.Timedelta(days=7), _h - _pd.Timedelta(days=1))
    _pre = [x for x in _pre if x not in _hol]; _pre_day = _pre[-1]; _buy = _pre[-2]
    print(f"Optional pre-holiday trade (batches 77, 87): next NYSE holiday {_h.date()}. If no dip trade is open, buy {_fund} with the dip reserve at the close of "
          f"{_buy.date()} and sell at the close of {_pre_day.date()} (if that overlaps the turn-of-month trade, just hold through both).")
print("Use market-on-close orders (QQQ/QLD by 3:50pm ET; SPY/SSO by 3:50pm to be safe). Edge breaks even at ~12bp cost per side.")
