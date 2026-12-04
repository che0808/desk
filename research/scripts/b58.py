"""Batch 58: short-volatility sleeve (SVXY) with the standard term-structure filter: hold SVXY only when VIX < VIX3M (contango) at
yesterday's close, else T-bills. SVXY was -1x VIX futures until 2018-02-27, -0.5x since. Usage (scratchpad): python3 b58.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd
V="/home/user/desk/research/ext/vol/"
sv=pd.read_pickle(V+"SVXY.pkl"); vix=pd.read_pickle(V+"VIX.pkl"); v3=pd.read_pickle(V+"VIX3M.pkl"); vix,v3=vix.align(v3,join="inner")
r=sv.pct_change().dropna(); c=cash.reindex(r.index).ffill().fillna(0.0001)
cont=(vix<v3).reindex(r.index).astype(float).shift(1).fillna(0)
cont2=((vix<v3)&(vix<20)).reindex(r.index).astype(float).shift(1).fillna(0)
S={"SVXY buy & hold":r,"SVXY when VIX<VIX3M":cont*r+(1-cont)*c-cont.diff().abs().fillna(0)*0.0005,
   "SVXY when VIX<VIX3M and VIX<20":cont2*r+(1-cont2)*c-cont2.diff().abs().fillna(0)*0.0005}
def met(x):
    e=(1+x).cumprod(); y=len(x)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
spy=F["SPY"]["adj"].pct_change().reindex(r.index).fillna(0)
for nm,x in S.items():
    a=met(x["2011-10":"2017"]); b=met(x["2018-03":"2026-11"]); w=(1+x).groupby(x.index.year).prod()-1
    print(f"{nm:34s} 2011-17 (-1x) {a[0]:+6.1%}/DD{a[1]:3.0%}  2018-03..26 (-0.5x) {b[0]:+6.1%}/DD{b[1]:3.0%}  worst day {x.min():+.0%}  worst yr {w.min():+.0%}  corr SPY {np.corrcoef(x,spy)[0,1]:.2f}")
print("2018-02-05:",{k:f"{v.loc['2018-02-05']:+.0%}" for k,v in S.items()}, " 2020-03:",{k:f"{(1+v['2020-02-20':'2020-03-31']).prod()-1:+.0%}" for k,v in S.items()})
vs=S["SVXY when VIX<VIX3M"].reindex(idx).fillna(0)
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
print(f"corr filtered SVXY vs core B {np.corrcoef(vs['2015':],cB['2015':])[0,1]:.2f}, vs BTC sleeve {np.corrcoef(vs['2015':],btc['2015':])[0,1]:.2f}")
for vn,core in [("B",cB),("C",cC)]:
    for nm,parts,ws in [("current 60/25/15",[core,btc,dip_res],[0.6,0.25,0.15]),
                        ("50/25/15 + 10% filtered SVXY",[core,btc,dip_res,vs],[0.5,0.25,0.15,0.10]),
                        ("60/15/15 + 10% filtered SVXY",[core,btc,dip_res,vs],[0.6,0.15,0.15,0.10])]:
        rr,_=mixr(parts,ws,"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:30s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
