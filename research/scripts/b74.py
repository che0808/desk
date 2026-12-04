"""Batch 74: Version A (margin) with dip trades in UPRO/TQQQ (same dollars) instead of SSO/QLD. Usage (scratchpad): python3 b74.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0]); exec("def mixA"+_b.split("def mixA")[1].split("scen={")[0])
_c=open("b28.py").read(); exec("def mix_dyn"+_c.split("def mix_dyn")[1].split("scen={")[0])
import numpy as np, pandas as pd
def trio_f(fund3,w=0.5,cap=0.5):
    parts=[];ex=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        g=pos.shift(1)*(rv-c)*0.5
        parts.append((g-pos.diff().abs()*0.0004/2)); ex.append(pos.shift(1))
    P=pd.concat(parts,axis=1).fillna(0)*w; E=pd.concat(ex,axis=1).fillna(0)*w
    e=E.sum(axis=1); sc=np.minimum(1,cap/e.replace(0,np.nan)).fillna(1)
    return (P.sum(axis=1)*sc).reindex(idx).fillna(0)
tg2=trio_f(False); tg3=trio_f(True)
print(f"check rebuilt 2x trio vs tg: corr {np.corrcoef(tg2['2015':],tg['2015':])[0,1]:.3f}")
cA=pd.read_pickle("ext/b33_margin.pkl")["12m equal (current)"].reindex(idx).fillna(0)
bf=btc.copy(); m=bf.index>="2021-01-01"; bf[m]=cash[m]-0.20/252
def yrs(r): y=(1+r["2015":"2026-11"]).groupby(r["2015":"2026-11"].index.year).prod()-1; return y.min()
for nm,t in [("A, dip in SSO/QLD (current)",tg2),("A, dip in UPRO/TQQQ",tg3)]:
    for bl,b in [("actual BTC",btc),("BTC fades 2021",bf)]:
        r=mixA(cA,b,True)[0]-tg+t
        x=m2(r,"2015","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11")
        print(f"{nm:28s} {bl:15s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}  worst yr {yrs(r):+.0%}",flush=True)
