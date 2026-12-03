import pandas as pd, numpy as np
base=pd.read_pickle("ext/base_2x_tranche.pkl")
Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True)
import sys; sys.path.insert(0,".")
from lt_engine import cash as cs
def met(s,a,b):
    x=s[a:b]; c=(1+x).cumprod(); return c.iloc[-1]**(252/len(x))-1,(1-c/c.cummax()).max()
btc=Y["BTC-USD"].dropna(); br=btc.pct_change()
csb=cs.reindex(btc.index).ffill().fillna(0.0001)
def trend_r(p,r,wins=(20,50,100)):
    w=sum((p>p.rolling(k).mean()).astype(float) for k in wins)/3
    return (w.shift(1)*r+(1-w.shift(1))*csb-w.diff().abs()*0.002)
bt=trend_r(btc,br)
# business-day alignment: combine on base's dates, compounding BTC calendar-day returns between them
bt_b=(1+bt).cumprod().reindex(base.index,method="ffill").pct_change().fillna(0)
bh_b=btc.reindex(base.index,method="ffill").pct_change().fillna(0)
def mix(w,s,rebal="ME"):   # monthly rebalanced sleeve
    out=[];a,b=1-w,w
    for t in base["2015":].index:
        a*=1+base[t]; b*=1+s[t]; tot=a+b; out.append((t,tot))
        if t.is_month_end or (t+pd.offsets.BDay(1)).month!=t.month: a,b=tot*(1-w),tot*w
    e=pd.Series(dict(out)); return e.pct_change().fillna(0)
print("Periods: 2015-17 (early boom) | 2018-21 | 2022-26 (post-boom)")
for nm,s in [("BTC trend",bt_b),("BTC buy&hold",bh_b)]:
    for w in [0.05,0.10,0.15,0.20]:
        m=mix(w,s); rr=[met(m,a,b) for a,b in [("2015","2017"),("2018","2021"),("2022","2026-11")]]
        b0=[met(mix(0,s),a,b) for a,b in [("2015","2017"),("2018","2021"),("2022","2026-11")]]
        print(f"  {w:.0%} {nm:12s}: "+" | ".join(f"{x[0]:5.1%}/DD{x[1]:3.0%} (base {y[0]:5.1%}/DD{y[1]:3.0%})" for x,y in zip(rr,b0)))
# haircut: assume future BTC trend earns only X%/yr (scale down excess return), keep volatility/correlation
print("\nStress: cut BTC trend's return so it averages only 10%/yr or 0%/yr (same swings), 2015-26:")
mu=np.log1p(bt_b["2015":]).mean()*252
for target in [0.10,0.0]:
    adj=np.expm1(np.log1p(bt_b)-(mu-np.log1p(target))/252)
    for w in [0.10,0.20]:
        m=mix(w,adj); x=met(m,"2015","2026-11"); b0=met(mix(0,adj),"2015","2026-11")
        print(f"  BTC trend at {target:.0%}/yr, sleeve {w:.0%}: {x[0]:5.1%}/DD{x[1]:3.0%} vs no sleeve {b0[0]:5.1%}/DD{b0[1]:3.0%}")
print("corr(machine, BTC trend) daily 2015-26:",round(base["2015":].corr(bt_b["2015":]),2))
