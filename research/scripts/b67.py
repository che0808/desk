"""Batch 67: independent check of the batch-64 breaker on 14 foreign indices: 3x (and 2x) 200-day trend legs with a breaker
(-25% within 20 vs 10 trading days -> cash until the next month-end), vs none. Run from research/: python3 scripts/b67.py"""
import numpy as np, pandas as pd
IDX={"N225":"Japan","FTSE":"UK","GDAXI":"Germany","HSI":"Hong Kong","GSPTSE":"Canada","FCHI":"France","SSMI":"Switzerland",
     "AEX":"Netherlands","STOXX50E":"Euro Stoxx 50","AXJO":"Australia","KS11":"Korea","TWII":"Taiwan","BVSP":"Brazil","MXX":"Mexico"}
rf=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")["RF"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
def sim(r,c,on,L,brk):
    rl=(L*r-(L-1)*(c+0.004/252)-0.0095/252).values; cv=c.values; onv=on.values; me=(r.index.to_series().dt.month!=r.index.to_series().shift(-1).dt.month).values
    out=np.zeros(len(r)); eq=1.0; hist=[1.0]; halted=False; prev=False
    for i in range(len(r)):
        inm=onv[i] and not halted
        x=rl[i] if inm else cv[i]
        if inm!=prev: x-=0.001
        prev=inm; out[i]=x; eq*=1+x; hist.append(eq)
        if brk and not halted and inm and eq/max(hist[-brk[0]-1:])-1<-brk[1]: halted=True
        if me[i]: halted=False
    return pd.Series(out,index=r.index)
rows=[]
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]; r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]+0.025/252
    c=rf.reindex(r.index).ffill().fillna(0.0001); on=(p>p.rolling(200).mean()).reindex(r.index).shift(1).fillna(False).astype(bool)
    for L in (2,3):
        for bn,b in [("20d",(20,0.25)),("10d",(10,0.25)),("none",None)]:
            t=sim(r,c,on,L,b).iloc[252:]
            for per,(a,z) in {"full":(None,None),"90-09":("1990","2009"),"10-26":("2010","2026")}.items():
                x=t[a:z] if a else t
                if len(x)>500: m=met(x); rows.append(dict(mkt=nm,L=L,brk=bn,per=per,cagr=m[0],dd=m[1]))
D=pd.DataFrame(rows)
for L in (2,3):
    for per in ["full","90-09","10-26"]:
        d=D[(D.L==L)&(D.per==per)].pivot(index="mkt",columns="brk",values="cagr"); dd=D[(D.L==L)&(D.per==per)].pivot(index="mkt",columns="brk",values="dd")
        print(f"{L}x {per:6s}: median CAGR 20d {d['20d'].median():+.1%} 10d {d['10d'].median():+.1%} none {d['none'].median():+.1%} | median DD 20d {dd['20d'].median():.0%} 10d {dd['10d'].median():.0%} none {dd['none'].median():.0%} | 10d beats 20d in {(d['10d']>d['20d']+1e-4).sum()}/{len(d)}, ties {((d['10d']-d['20d']).abs()<=1e-4).sum()}")
