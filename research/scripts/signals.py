"""Current target allocation for the machine + oil filter.

Run from research/ after update_prices.py, lt_suite.py, lib_build.py and ultimate.py:
    python3 scripts/signals.py
Prints stream weights (as % of the account), leverage, oil-filter status and recent performance.
Information only; it never places trades.
"""
import sys, io, contextlib
import numpy as np, pandas as pd

sys.path.insert(0, "scripts")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("scripts/ultimate.py").read().split("start=M.index.get_loc")[0])  # M, Mc, N
today = pd.Timestamp.today().normalize()
# use completed months only for decisions
Mf = M[M.index < today.to_period("M").to_timestamp()] if M.index[-1] >= today else M
t = Mf.index[-1]
live1 = [c for c in N if pd.notna(Mf[c].iloc[-1])]
live3 = [c for c in N if Mf[c].iloc[-3:].notna().all()]
mom3 = (1 + Mf[live3].iloc[-3:]).prod() - 1
top5 = mom3.nlargest(5)
w = pd.Series(0.0, index=N)
w[live1] += 0.5 / len(live1)
w[top5.index] += 0.5 / 5

# vol target: machine (0.5 EW + 0.5 top5) monthly returns over the last 12 completed months
R = pd.read_pickle("ext/ultimate_R.pkl")
m = (0.5 * R["EW all"] + 0.5 * R["top5 by 3m"]).dropna()
h = m[m.index <= t].iloc[-12:]
Lvt = min(2.0, 0.30 / (h.std() * 12 ** 0.5))

# oil filter: monthly WTI, 2-month publication lag, decision for next month (same as the backtest)
o = pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce")
o = o.resample("ME").last().ffill()
oil_m = t - pd.offsets.MonthEnd(2)
yoy = o[:oil_m].iloc[-1] / o[:oil_m].iloc[-13] - 1
latest_yoy = o.iloc[-1] / o.iloc[-13] - 1
try:
    od = pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
    d_yoy = od.iloc[-1] / od[: od.index[-1] - pd.DateOffset(years=1)].iloc[-1] - 1
    d_txt = f"{d_yoy:+.0%} (daily WTI {od.index[-1].date()})"
except Exception:
    d_txt = "n/a"
spike = yoy > 0.25
import os
LEV = float(os.environ.get('LEV', '1.5'))  # best return/drawdown setup (see README): 2x funds, total exposure cap 2.5x, breaker -25% in 20 days, 30% BTC trend sleeve
overlay = 0.0 if spike else LEV
final = w * Lvt * overlay
final = final[final > 0.0005].sort_values(ascending=False)

print(f"Decision as of {t.date()} for next month")
print(f"Oil filter: WTI {oil_m.strftime('%b %Y')} vs a year earlier {yoy:+.0%} -> {'SPIKE: hold CASH' if spike else f'calm: run system at {LEV}x'}")
if spike:
    print("  -> Oil exit applies to ALL tranches at once: sell the whole core now, don't wait for each tranche's turn.")
print("Circuit breaker: if the core drops more than 25% within 20 trading days, move the core to cash until its next rebalance.")
print(f"  early warning: latest monthly {o.index[-1].strftime('%b %Y')} {latest_yoy:+.0%}; latest daily {d_txt}")
print(f"Vol-target leverage {Lvt:.2f}x x overlay {overlay}x = total {Lvt*overlay:.2f}x of account")
print("Top-5 strategies by 3-month return:", ", ".join(f"{k} ({v:+.0%})" for k, v in top5.items()))
print("\nTarget allocation (% of account; >100% total = leverage):")
for k, v in final.items():
    print(f"  {v:7.1%}  {k}")
print(f"  {final.sum():7.1%}  TOTAL")
u = pd.read_pickle("ext/ult2.pkl")["vt30"]
print(f"\nMachine (vt30, before oil/1.5x) last months: " + " ".join(f"{i.strftime('%b')}:{x:+.1%}" for i, x in u.iloc[-4:].items()))

# Dip-buy add-on (README "day-trader edges"): 0.5x of account in SPY when RSI(2) < 10 and SPY > 200-day avg,
# bought at the close; sold at the first close above the 5-day avg. Needs a daily check near 3:50pm ET.
p = pd.read_csv("data/long_close_fixed.csv", index_col=0, parse_dates=True)["SPY"].dropna()
d = p.diff(); up = d.clip(lower=0).ewm(alpha=1/2).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/2).mean()
rsi = 100 - 100 / (1 + up / dn); ma200 = p.rolling(200).mean(); ma5 = p.rolling(5).mean()
inn = False
for t in p.index[-300:]:
    if not inn and rsi[t] < 10 and p[t] > ma200[t]: inn = True
    elif inn and p[t] > ma5[t]: inn = False
print(f"\nDip-buy add-on (SPY {p.index[-1].date()}): RSI2 {rsi.iloc[-1]:.0f}, price {'above' if p.iloc[-1] > ma200.iloc[-1] else 'BELOW'} 200-day avg, "
      f"5-day avg {ma5.iloc[-1]:.2f} -> {'HOLD 50% of account in SPY; sell at first close above the 5-day avg' if inn else 'no position (buy at the close if RSI2 < 10 while above the 200-day avg)'}")
