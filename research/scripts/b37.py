"""Batch 37: diversifier sleeves for a no-oil bear market, added at 10% / 20% to the real cores (monthly rebalance), plus a pre-2000 check.
Sleeves (pre-registered):
  MF  = managed-futures style: 9 ETFs (SPY QQQ IWM EFA EEM TLT IEF GLD DBC), long if 12m return > T-bills else SHORT, each sized to 10% vol (60d), total gross <= 3
  TLT = long TLT only when SPY is below its 200-day average, else T-bills
  MF-long-only = same as MF but flat (T-bills) instead of short"""
exec(open("scripts/lt_engine.py").read().split("def lev(")[0])   # C closes, R total returns (approx dividends), cash
import numpy as np, pandas as pd
cs=cash.reindex(C.index).fillna(0)
A=["SPY","QQQ","IWM","EFA","EEM","TLT","IEF","GLD","DBC"]
def mf(short=True):
    me=C.index.to_series().groupby(C.index.to_period("M")).transform("max")==C.index.to_series()
    W=pd.DataFrame(0.0,index=C.index,columns=A)
    for t in C.index[me.values]:
        i=C.index.get_loc(t)
        if i<260: continue
        h=C[A].iloc[:i+1]; m=h.iloc[-1]/h.iloc[-253]-1; tb=(1+cs.iloc[i-252:i]).prod()-1
        vol=R[A].iloc[i-60:i].std()*np.sqrt(252); s=np.where(m>tb,1.0,-1.0 if short else 0.0)
        w=pd.Series(s,index=A)*(0.10/vol)/len(A)*3; g=w.abs().sum()
        if g>3: w=w*3/g
        W.loc[t]=w.fillna(0)
    W=W.where(np.repeat(me.values[:,None],len(A),axis=1)).ffill().fillna(0)
    r=(W.shift(1)*R[A]).sum(axis=1)+(1-W.shift(1).sum(axis=1))*cs-(W.diff().abs().sum(axis=1)*0.0005)
    return r
spy=C["SPY"]; below=(spy<spy.rolling(200).mean()).shift(1).fillna(False)
SL={"MF (long/short)":mf(True),"MF long-only":mf(False),"TLT when SPY<200d":pd.Series(np.where(below,R["TLT"],cs),index=C.index)}
def met(r,a,b):
    x=r[a:b].dropna(); e=(1+x).cumprod(); y=len(x)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
for nm,s in SL.items():
    y=(1+s["2002":]).groupby(s["2002":].index.year).prod()-1
    print(f"sleeve alone {nm:20s} 02-13 {met(s,'2002','2013')[0]:5.1%}  14-26 {met(s,'2014','2026-11')[0]:5.1%}  2008 {y[2008]:+.0%}  2022 {y[2022]:+.0%}  corr w SPY {s['2002':].corr(R['SPY']['2002':]):+.2f}")
def mixm(c,s,w):
    c=c.reindex(C.index).fillna(0); a,b=1-w,w; out=[]
    me=C.index.to_series().groupby(C.index.to_period("M")).transform("max")==C.index.to_series()
    for i,t in enumerate(C.index):
        a*=1+c.iloc[i]; b*=1+s.iloc[i]; tot=a+b; out.append(tot)
        if me.iloc[i]: a,b=tot*(1-w),tot*w
    return pd.Series(out,index=C.index).pct_change().fillna(0)
for part in ["margin","simple"]:
    Rc=pd.read_pickle(f"ext/b35_{part}.pkl")
    for oil,key in [("oil","with oil filter"),("NO oil","NO oil filter")]:
        c=Rc[key]
        for nm,s in [("none",None)]+list(SL.items()):
            for w in ([0] if s is None else [0.1,0.2]):
                r=c.reindex(C.index).fillna(0) if s is None else mixm(c,s,w)
                y=(1+r["2002":]).groupby(r["2002":].index.year).prod()-1; a=met(r,"2002","2013"); b=met(r,"2014","2026-11")
                print(f"{part:6s} {oil:6s} + {nm:20s} {w:3.0%}  02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  2008 {y[2008]:+4.0%}  2022 {y[2022]:+4.0%}",flush=True)
