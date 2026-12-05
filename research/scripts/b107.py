"""Batch 107: wider turn-of-month window. Current trade: hold from the close before the last trading day of the month to the close of the 3rd
trading day (return days -1..+3). Candidates: add day -2; extend to +5; extend to +8 (Ariel's 'first half of the month').
Pre-registered: an extension is adopted only if its EXTRA days beat the average day in every S&P era (1928-49, 1950-74, 1975-99, 2000-13,
2014-26), are positive in >=9 of 14 foreign markets in 2010-26, and the real 2015-26 whole account (C and B) improves in both halves.
Usage (scratchpad): python3 b107.py"""
import numpy as np, pandas as pd
def kpos(ix):
    s=pd.Series(1,index=ix); per=ix.to_period("M")
    return -s.groupby(per).cumcount(ascending=False)-1+1, s.groupby(per).cumcount()+1   # from end: 0=last day; from start: 1=first day
def win(ix,lo,hi):
    e,b=kpos(ix); e=-e   # e: 0 last day, -1 second-to-last...
    fe=s_from_end(ix)
    return ((fe<=(-lo-1)) )|(b<=hi)
def s_from_end(ix):
    s=pd.Series(1,index=ix); return s.groupby(ix.to_period("M")).cumcount(ascending=False)
def flag(ix,ndays_end,hi):           # ndays_end: number of last-month days held as return days (1 = last day only)
    s=pd.Series(1,index=ix); per=ix.to_period("M")
    fe=s.groupby(per).cumcount(ascending=False); fs=s.groupby(per).cumcount()+1
    return (fe<ndays_end)|(fs<=hi)
EXTRA={"day -2":(2,3,1,3),"days +4..+5":(1,5,1,3),"days +4..+8":(1,8,1,3)}   # (end,hi) candidate vs (end,hi) current
g=pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]; g=g[g.index.dayofweek<5]; r=g.pct_change().dropna()
def extra_edge(r,c):
    a=flag(r.index,c[0],c[1]); b=flag(r.index,c[2],c[3]); x=a&~b
    return (r[x].mean()-r.mean())*1e4, (r[b].mean()-r.mean())*1e4, x.sum()/(len(r)/252)
print("S&P: edge of the extra days vs the average day (bp/day); current window edge for reference")
for a_,b_ in [("1928","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]:
    rr=r[a_:b_]; out=[]
    for k,c in EXTRA.items():
        e,cur,n=extra_edge(rr,c); out.append(f"{k} {e:+5.1f} ({n:.0f}/yr)")
    print(f"  {a_}-{b_}: current -1..+3 {cur:+5.1f} | "+"  ".join(out))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
R={}
for s in IDX:
    p=pd.read_pickle(f"/home/user/desk/research/ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
    for a_,b_ in [("1990","2009"),("2010","2026")]:
        rr=p[a_:b_].pct_change().dropna()
        if len(rr)<1000: continue
        for k,c in EXTRA.items(): R.setdefault((k,a_),[]).append(extra_edge(rr,c)[0])
        R.setdefault(("current",a_),[]).append(extra_edge(rr,EXTRA["day -2"])[1])
print("Abroad: median edge (bp/day), markets positive")
for k in ["current"]+list(EXTRA):
    print(f"  {k:12s} "+"  ".join(f"{a_}+: {np.median(R[(k,a_)]):+5.1f} ({sum(v>0 for v in R[(k,a_)])}/{len(R[(k,a_)])})" for a_ in ("1990","2010")))
