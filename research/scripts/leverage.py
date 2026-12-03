"""Leverage tests. Simulated daily-rebalanced leveraged exposure (like SSO/UPRO, QLD/TQQQ):
daily return = L*r - expense(0.95%/yr) - financing on (L-1) at 3%/yr. Cash earns 0 (conservative).
Trend filter: hold only when close > 200-day MA (decided at close, effective next day), 0.05%/side cost.
Train 2008-2018, Test 2019-2026."""
import numpy as np, pandas as pd
df=pd.read_csv("data/day.csv",parse_dates=["t"]); df["t"]=df.t.dt.tz_localize(None)
C=df.pivot(index="t",columns="symbol",values="c")
def m(r):
    r=r.dropna(); eq=(1+r).cumprod(); y=len(r)/252
    return eq.iloc[-1]**(1/y)-1, (1-eq/eq.cummax()).max(), r.mean()/r.std()*np.sqrt(252), eq.iloc[-1]
def lev(r,L):
    return L*r - (0.0095/252 if L>1 else 0) - (L-1)*0.03/252
def run(sym,L,filt,ma=200):
    c=C[sym]; r=c.pct_change()
    lr=lev(r,L)
    if not filt: return lr
    pos=(c>c.rolling(ma).mean()).astype(float)
    return pos.shift(1)*lr - pos.diff().abs().fillna(0)*0.0005
print(f"{'':<30}{'--- 2008-2018 (train) ---':^34}{'--- 2019-2026 (test) ---':^40}")
print(f"{'':<30}{'CAGR':>9}{'MaxDD':>9}{'Sharpe':>8}{'':>8}{'CAGR':>9}{'MaxDD':>9}{'Sharpe':>8}{'$10k->':>12}")
for sym in ["SPY","QQQ"]:
    for filt in [False,True]:
        for L in [1,2,3]:
            r=run(sym,L,filt)
            a=m(r[:"2018-12-31"]); b=m(r["2019-01-01":])
            name=f"{sym} {L}x {'+ 200MA filter' if filt else 'buy & hold'}"
            print(f"{name:<30}{a[0]:>9.1%}{a[1]:>9.1%}{a[2]:>8.2f}{'':>8}{b[0]:>9.1%}{b[1]:>9.1%}{b[2]:>8.2f}{10000*b[3]:>12,.0f}")
    print()
# worst single-day and worst-year for 3x QQQ filtered vs unfiltered in test
for filt in [False,True]:
    r=run("QQQ",3,filt)["2019-01-01":]
    yr=(1+r).groupby(r.index.year).prod()-1
    print(f"QQQ 3x {'filtered' if filt else 'unfiltered'}: worst day {r.min():.1%}, yearly: "+", ".join(f"{y}:{v:+.0%}" for y,v in yr.items()))
# whipsaw: number of filter switches per year
c=C["QQQ"]; pos=(c>c.rolling(200).mean()).astype(int); print("\nQQQ 200MA filter switches/yr (test):", round(pos["2019":].diff().abs().sum()/8,1))
