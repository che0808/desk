"""Batch 100: a time stop for dip rule A (RSI(2)<10 above the 200-day; exit on a close above the 5-day average OR after N days).
N = none (current), 3, 5, 10. Measure: excess return over T-bills per year at 1x while in a trade (and per day held).
US S&P 1950-2026 by era; 14 foreign indices 1990-2009 / 2010-26. Pre-registered: adopt only if better per year in every US era
and in most foreign markets in both periods. Usage (from research/): python3 scripts/b100.py"""
import numpy as np, pandas as pd
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100-100/(1+up/dn)
def ruleA(p,N=None):
    ent=((rsi2(p)<10)&(p>p.rolling(200).mean())).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False; k=0
    for i in range(len(p)):
        if inp:
            k+=1
            if pv[i]>ma5[i] or (N and k>=N): inp=False
        elif ent[i]: inp=True; k=0
        pos[i]=inp
    return pd.Series(pos,index=p.index).shift(1).fillna(0)
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=ff["RF"]
def score(p,a,b):
    r=p.pct_change().fillna(0); c=rf.reindex(p.index).ffill().fillna(0)
    out={}
    for N in (None,3,5,10):
        pos=ruleA(p,N)[a:b]; x=(r-c)[a:b]; yrs=len(x)/252
        out[N]=((pos*x).sum()/yrs, (pos*x).sum()/max(pos.sum(),1)*1e4, pos.mean())
    return out
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]; g=g[g.index.dayofweek<5]
print("S&P: excess return per year at 1x while in a rule-A trade (bp per day held, share of days)")
for a,b in [("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]:
    s=score(g,a,b); print(f"  {a}-{b}: "+"  ".join(f"N={str(N):4s} {v[0]:+6.2%} ({v[1]:+5.1f}bp, {v[2]:.0%})" for N,v in s.items()))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
res={N:{"1990":[],"2010":[]} for N in (3,5,10)}
for sname in IDX:
    p=pd.read_pickle(f"ext/intl/{sname}.pkl"); p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
    for a,b in [("1990","2009"),("2010","2026")]:
        if len(p[a:b])<1000: continue
        s=score(p,a,b)
        for N in res: res[N][a].append(s[N][0]-s[None][0])
print("Abroad: time stop minus current, excess return per year")
for N,d in res.items(): print(f"  N={N}: "+"  ".join(f"{a}+: better in {sum(v>0 for v in d[a])} of {len(d[a])}, median {np.median(d[a]):+.2%}" for a in d))
