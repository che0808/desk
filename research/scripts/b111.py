"""Batch 111: dip rule A's uptrend filter. Entry RSI(2)<10 when price > N-day average (N = 200 now); exit at the first close above the
5-day average. Variants: no filter, 100-day, 200-day (current), 300-day. Measure: edge per year = sum over held days of (return - average
day), bp/yr, plus days held per year. S&P 1950-2026 by era and 14 foreign indices (b70 method).
Pre-registered: a variant replaces the 200-day only if its per-year edge beats it in S&P 1990-2009 AND 2010-26, is not worse in
1950-89 combined, and beats it in most foreign markets in both 1990-2009 and 2010-26. Usage: python3 b111.py"""
import numpy as np, pandas as pd
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100-100/(1+up/dn)
def rule(p,N):
    f=(p>p.rolling(N).mean()) if N else pd.Series(True,index=p.index)
    ent=((rsi2(p)<10)&f).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and pv[i]>ma5[i]: inp=False
        elif not inp and ent[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index).shift(1).fillna(0)
NS=[0,100,200,300]; lab={0:"none",100:"100d",200:"200d (cur)",300:"300d"}
def peryear(p,a,b):
    r=p.pct_change(); r=r.where(r.abs()<0.25); out={}
    for N in NS:
        pos=rule(p,N)[a:b]; x=r[a:b]; yrs=x.notna().sum()/252
        out[N]=(((x-x.mean())[pos>0]).sum()/yrs*1e4, (pos>0).sum()/yrs)
    return out
g=pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]["1945":]; g=g[g.index.dayofweek<5]
print("S&P: edge per year bp (days held/yr)")
for a,b in [("1950","1969"),("1970","1989"),("1950","1989"),("1990","2009"),("2010","2026")]:
    o=peryear(g,a,b); print(f"  {a}-{b}: "+"  ".join(f"{lab[N]} {o[N][0]:+5.0f} ({o[N][1]:.0f}d)" for N in NS))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
R={}
for s in IDX:
    p=pd.read_pickle(f"/home/user/desk/research/ext/intl/{s}.pkl")[:"2026-11"]; p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
    for a,b in [("1990","2009"),("2010","2026")]:
        if p[a:b].notna().sum()<1000: continue
        o=peryear(p,a,b)
        for N in NS: R.setdefault((N,a),[]).append(o[N][0])
print("Abroad: median edge per year bp, markets positive, markets beating 200d")
for N in NS:
    print(f"  {lab[N]:11s} "+"  ".join(f"{a}+: {np.median(R[(N,a)]):+5.0f} ({sum(v>0 for v in R[(N,a)])}/{len(R[(N,a)])} pos, {sum(x>y for x,y in zip(R[(N,a)],R[(200,a)]))} beat 200d)" for a in ("1990","2010")))
