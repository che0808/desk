"""Batch 112: the dip rules' off-switch window. A rule trades only while its trailing N-year excess (held-day return minus the trailing
1-year average day, summed) is positive; N = 3 now. Variants: no switch, 1, 2, 3, 5 years. Rules A (RSI2<10 above 200d, exit >5d avg)
and C (Monday down -> Tuesday) on the S&P 1950-2026 and 14 foreign indices (close-only data, so rule B cannot be checked abroad).
Measure: edge per year (bp) after the switch = sum over held days of (return - average day of the period) / years.
Pre-registered: replace N=3 only if a window beats it for BOTH rules in S&P 1950-89 and 1990-2026, and in most foreign markets for both
rules in 1990-2009 and 2010-26. Usage: python3 b112.py"""
import numpy as np, pandas as pd
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100-100/(1+up/dn)
def ruleA(p):
    ent=((rsi2(p)<10)&(p>p.rolling(200).mean())).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and pv[i]>ma5[i]: inp=False
        elif not inp and ent[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index)
def ruleC(p):
    r=p.pct_change(); return ((p.index.dayofweek==0)&(r<0)).astype(float)
def gate(pos,p,yrs):
    if yrs is None: return pos
    r=p.pct_change(); ex=(r-r.rolling(252).mean()).where(pos.shift(1)>0,0.0)
    return pos.where(ex.rolling(int(252*yrs),min_periods=252).sum().shift(1)>0,0.0)
WS=[None,1,2,3,5]; lab=lambda w:"none" if w is None else f"{w}y"
def peryear(p,rule,a,b):
    r=p.pct_change(); r=r.where(r.abs()<0.25); raw=rule(p); out={}
    for w in WS:
        pos=gate(raw,p,w).shift(1).fillna(0)[a:b]; x=r[a:b]; yrs=x.notna().sum()/252
        out[w]=((x-x.mean())[pos>0]).sum()/yrs*1e4
    return out
g=pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]["1940":]; g=g[g.index.dayofweek<5]
for rn,rule in [("A (RSI2)",ruleA),("C (Monday)",ruleC)]:
    print(f"Rule {rn}, S&P edge per year bp:")
    for a,b in [("1950","1969"),("1970","1989"),("1950","1989"),("1990","2009"),("2010","2026"),("1990","2026")]:
        o=peryear(g,rule,a,b); print(f"  {a}-{b}: "+"  ".join(f"{lab(w)} {o[w]:+5.0f}" for w in WS))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
for rn,rule in [("A (RSI2)",ruleA),("C (Monday)",ruleC)]:
    R={}
    for s in IDX:
        p=pd.read_pickle(f"/home/user/desk/research/ext/intl/{s}.pkl")[:"2026-11"]; p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
        for a,b in [("1990","2009"),("2010","2026")]:
            if p[a:b].notna().sum()<1000: continue
            o=peryear(p,rule,a,b)
            for w in WS: R.setdefault((w,a),[]).append(o[w])
    print(f"Rule {rn} abroad: median bp/yr; markets beating 3y")
    for w in WS:
        print(f"  {lab(w):5s} "+"  ".join(f"{a}+: {np.median(R[(w,a)]):+5.0f} ({sum(x>y for x,y in zip(R[(w,a)],R[(3,a)]))}/{len(R[(w,a)])})" for a in ("1990","2010")))
