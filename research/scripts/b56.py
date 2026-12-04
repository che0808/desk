"""Batch 56: crypto sleeve = BTC trend only (current) vs BTC+ETH trend (50/50 and 70/30), same 20/50/100-day rule, 0.1% per unit switched.
ETH spot ETFs (ETHA) exist since mid-2024. Periods 2018-21 / 2022-26 (ETH data from 2017-11). Usage (scratchpad): python3 b56.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd
cd=(cash.reindex(pd.date_range(idx[0],idx[-1])).ffill()*252/365)
def sleeve(p):
    r=p.pct_change().fillna(0); w=sum((p>p.rolling(n).mean()).astype(float) for n in (20,50,100))/3
    e=w.shift(1).fillna(0); c=cd.reindex(p.index).ffill().fillna(0.0001)
    return e*r+(1-e)*c-e.diff().abs().fillna(0)*0.001
def to_idx(s):
    eq=(1+s).cumprod().reindex(idx,method="ffill"); return eq.pct_change().fillna(0)
bp=F["BTC-USD"]["adj"].dropna()[:"2026-11"]; ep=F["ETH-USD"]["adj"].dropna()[:"2026-11"]
sb=to_idx(sleeve(bp)); se=to_idx(sleeve(ep)); adj=btc-sb
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
start=se[se!=0].index[0]+pd.Timedelta(days=150); print("ETH sleeve usable from",start.date())
print(f"corr of daily sleeve returns BTC vs ETH (2018-26): {np.corrcoef(sb['2018':],se['2018':])[0,1]:.2f}")
for nm,wb in [("BTC only (current)",1.0),("70% BTC / 30% ETH",0.7),("50% BTC / 50% ETH",0.5)]:
    s=(wb*sb+(1-wb)*se)+adj
    a=m2(s,"2018","2021"); b=m2(s,"2022","2026-11"); c=m2(s,"2018","2026-11")
    print(f"sleeve {nm:20s} 2018-21 {a[0]:6.1%}/DD{a[1]:3.0%}  2022-26 {b[0]:6.1%}/DD{b[1]:3.0%}  2018-26 {c[0]:6.1%}/DD{c[1]:3.0%}")
    for vn,core in [("B",cB),("C",cC)]:
        r,_=mixr([core,s,dip_res],[0.6,0.25,0.15],"band5")
        a=m2(r,"2018","2021"); b=m2(r,"2022","2026-11"); c=m2(r,"2018","2026-11")
        print(f"    account {vn}: 2018-21 {a[0]:5.1%}/DD{a[1]:3.0%}  2022-26 {b[0]:5.1%}/DD{b[1]:3.0%}  2018-26 {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
