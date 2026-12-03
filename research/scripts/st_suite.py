exec(open("./lt_engine.py").read())
idx = C.index; SPLITD = "2013-01-01"
def rep(name, r, mask, cost=0.0):
    """r = daily returns series (already includes div approx); mask = days invested. Show avg/day in vs out and strategy CAGR."""
    out = []
    for a, b in [("1999-09", "2012-12"), ("2013", "2026")]:
        x = r[a:b]; m = mask[a:b].astype(bool)
        inn, outt = x[m], x[~m]
        t = (inn.mean() - outt.mean()) / np.sqrt(inn.var() / len(inn) + outt.var() / len(outt))
        trades = (m.astype(int).diff() == 1).sum(); strat = (x * m - (m.astype(int).diff().abs().fillna(0)) * cost / 2)
        eq = (1 + strat).prod() ** (252 / len(x)) - 1
        out.append(f"in {inn.mean()*252:+6.1%}/yr vs out {outt.mean()*252:+6.1%}/yr t={t:+.1f} | only-in CAGR {eq:5.1%} ({m.mean():.0%} of days)")
    print(f"  {name:<40} TRAIN {out[0]}\n  {'':<40} TEST  {out[1]}")
r = R["SPY"]
dom = idx.to_series().groupby(idx.to_period("M")).cumcount(); rdom = idx.to_series().groupby(idx.to_period("M")).cumcount(ascending=False)
print("CALENDAR EFFECTS on SPY (signal known in advance; 'in' = average return on those days, annualized)")
rep("Turn of month (last day + first 3)", r, (rdom == 0) | (dom <= 2), 0.0005)
rep("Halloween: hold Nov-Apr only", r, pd.Series(idx.month.isin([11, 12, 1, 2, 3, 4]), index=idx), 0.0005)
nxt = idx.to_series().shift(-1); gap = (nxt - idx.to_series()).dt.days
preh = ((gap > 1) & ~((idx.dayofweek == 4) & (gap == 3))) | ((idx.dayofweek == 4) & (gap > 3))
rep("Pre-holiday day", r, pd.Series(preh.shift(1, fill_value=False).values, index=idx) if False else pd.Series(preh.values, index=idx).shift(1, fill_value=False), 0.0005)
santa = ((idx.month == 12) & (idx.day >= 24)) | ((idx.month == 1) & (dom <= 1))
rep("Santa rally (late Dec - Jan 2nd day)", r, pd.Series(santa, index=idx), 0.0005)
rep("Election-cycle yr 3 (pre-election yr)", r, pd.Series(idx.year % 4 == 3, index=idx))
rep("QQQ turn of month", R["QQQ"], (rdom == 0) | (dom <= 2), 0.0005)
print("\nBUY THE BIG DIP: enter SPY when it closes X% below its 52-week high (first day), hold N months; vs avg N-month return")
hi = C.SPY.rolling(252).max(); dd = C.SPY / hi - 1
for X in [0.10, 0.15, 0.20, 0.30]:
    first = (dd <= -X) & (dd.shift(1) > -X)
    ev = idx[first.values]
    ev = [e for i, e in enumerate(ev) if i == 0 or (e - ev[i - 1]).days > 90]
    for N in [3, 6, 12]:
        h = N * 21; tr = (1 + R.SPY).cumprod()
        f = [(tr.iloc[idx.get_loc(e) + h] / tr.loc[e] - 1) for e in ev if idx.get_loc(e) + h < len(idx)]
        allf = (tr.shift(-h) / tr - 1).dropna()
        print(f"  -{X:.0%} from high, hold {N:>2}m: n={len(f):>2}  avg {np.mean(f):+6.1%}  win {np.mean(np.array(f)>0):.0%}  worst {min(f):+6.1%}   (any day: avg {allf.mean():+.1%}, win {(allf>0).mean():.0%})")
print("\nHOLD THROUGH vs TIMING: SPY best/worst days cluster (share of 10 best days that fell within 2 weeks of the 10 worst)")
b10 = R.SPY.nlargest(10).index; w10 = R.SPY.nsmallest(10).index
print(f"  {np.mean([min(abs((b - w).days) for w in w10) <= 14 for b in b10]):.0%} of the 10 best days were within 2 weeks of a 10-worst day; "
      f"{np.mean(dd.loc[b10] < -0.2):.0%} happened while SPY was >20% below its high")
