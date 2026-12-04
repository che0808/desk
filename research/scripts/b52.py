"""Batch 52: turn-of-month (TOM) trades with the idle dip reserve: hold a 2x/3x S&P fund from the close before the last trading day of the
month to the close of the 3rd trading day of the next month (4 trading days), when no dip trade is using the reserve.
Pre-2000 check on the S&P since 1928. Usage (scratchpad): python3 b52.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd
def tom_flag(ix):
    s=pd.Series(1,index=ix); per=ix.to_period("M")
    k_from_end=s.groupby(per).cumcount(ascending=False); k_from_start=s.groupby(per).cumcount()
    return ((k_from_end==0)|(k_from_start<=2))     # return days: last day of month + first 3 days
g=pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]; r=g.pct_change().dropna()
tf=tom_flag(r.index).astype(bool); up=(g>g.rolling(200).mean()).astype(float).shift(1).reindex(r.index).fillna(0).astype(bool)
print("S&P daily mean return, TOM days vs other days (bp); share of days TOM")
for a,b in [("1928","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]:
    x=r[a:b]; f=tf[a:b]; u=up[a:b]
    print(f"  {a}-{b}: TOM {x[f].mean()*1e4:+5.1f}  other {x[~f].mean()*1e4:+5.1f}  | TOM & above 200d {x[f&u].mean()*1e4:+5.1f}  TOM & below {x[f&~u].mean()*1e4:+5.1f}  ({f.mean():.0%} of days)")
# real reserve
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
def reserve(fund3=False):
    P=[];E=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0004); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1)
    return P.sum(axis=1)*sc, (e*sc).clip(upper=1)
spy=F["SPY"]["adj"]; spup=(spy>spy.rolling(200).mean()).astype(float).shift(1).reindex(idx).fillna(0).astype(bool)
tfi=tom_flag(idx).astype(bool)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    rows=[("current reserve",cash+ex)]
    for nm,flag in [("+ TOM trades",tfi),("+ TOM trades only above 200d",tfi&spup)]:
        pos=flag.astype(float)*(1-u)       # idle part of the reserve only
        rr=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
        rows.append((nm,rr))
    for nm,res in rows:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:30s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
