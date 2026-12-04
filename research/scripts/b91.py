"""Batch 91: trend-leg variants vs the current daily 200-day switch to cash: (a) lookback 150 / 250 days, (b) month-end checks only,
(c) drop to 1x (not cash) when below the average. US total market 2x/3x 1950-2026 and 14 foreign indices at 2x.
Pre-registered: adopt only if better in every US era and in most foreign markets in both 1990-2009 and 2010-26.
Usage (from research/): python3 scripts/b91.py"""
import numpy as np, pandas as pd
exec(open("scripts/b90.py").read().split("g=pd.read_pickle")[0].split('"""',2)[2])
def sigN(p,n): return (p>p.rolling(n).mean()).astype(float).where(p.rolling(n).mean().notna(),0).shift(1).fillna(0)
def sigM(p,n=200):
    s=(p>p.rolling(n).mean()).astype(float); me=pd.Series(p.index.month,index=p.index); me=me!=me.shift(-1)
    return s.where(me).ffill().fillna(0).shift(1).fillna(0)
def run1x(r,c,pos,L,fee=0.0095,cost=0.001):
    f=L*r-(L-1)*(c+0.004/252)-fee/252
    return pos*f+(1-pos)*r-pos.diff().abs().fillna(0)*cost
V={"current (200d daily, cash)":lambda p,r,c,L:run(r,c,sigN(p,200),L),
   "150-day":lambda p,r,c,L:run(r,c,sigN(p,150),L),
   "250-day":lambda p,r,c,L:run(r,c,sigN(p,250),L),
   "200d, month-end checks":lambda p,r,c,L:run(r,c,sigM(p),L),
   "200d, 1x when below":lambda p,r,c,L:run1x(r,c,sigN(p,200),L)}
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]["1945":]; g=g[g.index.dayofweek<5]
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=(ff["Mkt-RF"]+ff["RF"]).reindex(g.index).fillna(0); rf=ff["RF"].reindex(g.index).ffill().fillna(0)
eras=[("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]
for L in (2,3):
    print(f"US total market {L}x:")
    for nm,f in V.items():
        x=f(g,mk,rf,L); print(f"  {nm:28s} "+"  ".join(f"{a}-{z} {met(x[a:z])[0]:5.1%}/DD{met(x[a:z])[1]:3.0%}" for a,z in eras))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
res={nm:{"1990":[],"2010":[]} for nm in list(V)[1:]}
for s in IDX:
    p=pd.read_pickle(f"ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]; r=p.pct_change(); r=r.where(r.abs()<0.25,0).fillna(0)+0.025/252
    c=ff["RF"].reindex(p.index).ffill().fillna(0.0001); base=V["current (200d daily, cash)"](p,r,c,2)
    for nm in res:
        x=V[nm](p,r,c,2)
        for a,z in [("1990","2009"),("2010","2026")]:
            if len(base[a:z])<1000: continue
            res[nm][a].append((met(x[a:z])[0]-met(base[a:z])[0], met(base[a:z])[1]-met(x[a:z])[1]))
print("Abroad (2x): variant minus current, CAGR points (and drawdown improvement)")
for nm,d in res.items():
    print(f"  {nm:26s} "+"  ".join(f"{a}+: better in {sum(v[0]>0 for v in d[a])} of {len(d[a])}, median {np.median([v[0] for v in d[a]])*100:+.1f} (DD {np.median([v[1] for v in d[a]])*100:+.1f})" for a in d))
