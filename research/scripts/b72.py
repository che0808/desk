"""Batch 72: idle dip reserve trades dip rules A (RSI2) and C (Monday) on US-listed foreign ETFs when no US dip trade is open (1x).
Usage (scratchpad): python3 b72.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd, json, urllib.request, os
def yb(sym):
    f=f"/home/user/desk/research/ext/intl/etf_{sym}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=0&period2=1796000000&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    s=pd.Series(d["indicators"]["adjclose"][0]["adjclose"],index=pd.to_datetime(d["timestamp"],unit="s").normalize()).dropna(); s=s[~s.index.duplicated(keep="last")]
    pd.to_pickle(s,f); return s
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100-100/(1+up/dn)
def ruleA(p):
    ent=((rsi2(p)<10)&(p>p.rolling(200).mean())).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and pv[i]>ma5[i]: inp=False
        elif not inp and ent[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index)
def ruleC(p): return pd.Series(((p.index.dayofweek==0)&(p.diff()<0)).astype(float),index=p.index)
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
def us_reserve(fund3):
    P=[];E=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0004); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1); return P.sum(axis=1)*sc,(e*sc).clip(upper=1)
FX={}
for sym in ["EFA","EWJ","EWG","EWU","EWC","EWZ"]:
    try: FX[sym]=yb(sym)[:"2026-11"]
    except Exception as ex: print(sym,"failed",ex)
pos_list=[];ret_list=[]
for sym,p in FX.items():
    r=p.pct_change(); c=cash.reindex(p.index).ffill().fillna(0)
    for rn,f in [("A",ruleA),("C",ruleC)]:
        pos=gate(f(p),p)                                 # same 3-year off-switch as the US rules
        pos_list.append(pos.shift(1).reindex(idx).fillna(0).rename(sym+rn))
        ret_list.append(((r-c)*pos.shift(1)-pos.diff().abs()*0.001).reindex(idx).fillna(0).rename(sym+rn))
FP=pd.concat(pos_list,axis=1); FR=pd.concat(ret_list,axis=1)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=us_reserve(f3)
    n=FP.sum(axis=1); room=(1-u).clip(lower=0)
    fx=(FR.sum(axis=1)/n.replace(0,np.nan)).fillna(0)*np.minimum(room,(n>0).astype(float))   # foreign trades share the idle part
    print(f"{vn}: foreign trades active on {(n['2015':]>0).mean():.0%} of days; reserve busy US {(u['2015':]>0).mean():.0%}")
    for nm,res in [("current",cash+ex),("+ foreign dip trades in idle reserve",cash+ex+fx)]:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:38s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
    per=(fx["2008":]).groupby(fx["2008":].index.year).sum()
    print(f"   foreign add-on, reserve-level return per year 2008-26: median {per.median():+.1%}, worst {per.min():+.1%}, best {per.max():+.1%}")
