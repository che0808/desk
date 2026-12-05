"""Batch 104: robustness of dip rule C (Monday down -> hold Tuesday). Edge = mean next-day return after the signal minus the mean of
all days (bp). Variants: Monday down (current), Monday down >0.5%, Monday down >1%, ANY weekday down (generic reversal), Tuesday down
-> Wednesday, Friday down -> Monday. US S&P by era and 14 foreign indices. Usage (from research/): python3 scripts/b104.py"""
import numpy as np, pandas as pd
def edges(p):
    r=p.pct_change().dropna(); nx=r.shift(-1); dw=r.index.dayofweek
    V={"Mon down (current)":(dw==0)&(r<0),"Mon down >0.5%":(dw==0)&(r<-0.005),"Mon down >1%":(dw==0)&(r<-0.01),
       "any day down":(r<0),"Tue down -> Wed":(dw==1)&(r<0),"Fri down -> Mon":(dw==4)&(r<0)}
    return {k:(nx[v].mean()-nx.mean())*1e4 for k,v in V.items()}, r
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]; g=g[g.index.dayofweek<5]
print("S&P: next-day edge after the signal, bp")
for a,b in [("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]:
    e,_=edges(g[a:b]); print(f"  {a}-{b}: "+"  ".join(f"{k} {v:+5.1f}" for k,v in e.items()))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
R={}
for s in IDX:
    p=pd.read_pickle(f"ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
    for a,b in [("1990","2009"),("2010","2026")]:
        if len(p[a:b])<1000: continue
        e,_=edges(p[a:b])
        for k,v in e.items(): R.setdefault((k,a),[]).append(v)
print("Abroad: median edge, markets positive")
for k in ["Mon down (current)","Mon down >0.5%","Mon down >1%","any day down","Tue down -> Wed","Fri down -> Mon"]:
    print(f"  {k:20s} "+"  ".join(f"{a}+: {np.median(R[(k,a)]):+5.1f} ({sum(v>0 for v in R[(k,a)])}/{len(R[(k,a)])})" for a in ("1990","2010")))
# per-year contribution (edge x trades per year), pre-registered follow-up: ">0.5%" must beat current per year in US 1990-2009, 2010-26
# and in most foreign markets in both periods
def peryear(p,a,b,th):
    r=p[a:b].pct_change().dropna(); nx=r.shift(-1); dw=r.index.dayofweek; sig=(dw==0)&(r<-th)
    return (nx[sig]-nx.mean()).sum()/(len(r)/252)*1e4, sig.sum()/(len(r)/252)
print("Per-year edge (bp/yr) and trades per year")
for a,b in [("1990","2009"),("2010","2026")]:
    print(f"  S&P {a}-{b}: "+"  ".join(f">{th:.1%}: {peryear(g,a,b,th)[0]:+5.0f} bp/yr ({peryear(g,a,b,th)[1]:.0f}/yr)" for th in (0,0.005,0.01)))
W={}
for s in IDX:
    p=pd.read_pickle(f"ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
    for a,b in [("1990","2009"),("2010","2026")]:
        if len(p[a:b])<1000: continue
        W.setdefault(a,[]).append(peryear(p,a,b,0.005)[0]-peryear(p,a,b,0)[0])
for a,v in W.items(): print(f"  abroad {a}+: '>0.5%' minus current per year: better in {sum(x>0 for x in v)} of {len(v)}, median {np.median(v):+.0f} bp/yr")
