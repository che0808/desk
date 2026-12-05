"""Batch 109: should the calendar trades (turn-of-month -1..+3, pre-holiday) be skipped when the entry day was a big up day (> +1%)
or taken only after a down entry day? Measured on the S&P since 1928 and 14 foreign markets (TOM only abroad, holiday calendars differ).
Edge = mean return on the trade's days given the entry-day condition minus the mean of all days (bp/day).
Pre-registered: a filter is adopted only if trades after a >+1% entry day have a NEGATIVE edge in at least 4 of 5 S&P eras and in most
foreign markets in both 1990-2009 and 2010-26 (otherwise skipping them throws away return). Usage: python3 b109.py"""
import numpy as np, pandas as pd
def flags(ix):
    s=pd.Series(1,index=ix); per=ix.to_period("M"); fe=s.groupby(per).cumcount(ascending=False); fs=s.groupby(per).cumcount()+1
    tom=(fe==0)|(fs<=3)
    d=ix.values.astype("datetime64[D]"); nx=np.r_[d[1:],d[-1]]; ph=pd.Series(np.busday_count(d,nx)>1,index=ix)
    # entry day = the day before the first return day of each window
    st=tom&~tom.shift(1,fill_value=False); grp=st.cumsum().where(tom)
    return tom,ph,grp
def cond_edges(p):
    r=p.pct_change().dropna(); tom,ph,grp=flags(r.index); prev=r.shift(1); mu=r.mean()
    entry=pd.Series(np.nan,index=r.index)
    first=tom&~tom.shift(1,fill_value=False); entry[first]=prev[first]; entry=entry.where(tom).groupby(grp).transform("first")
    out={}
    for nm,c in [("all",entry.notna()),("entry >+1%",entry>0.01),("entry up 0..1%",(entry>0)&(entry<=0.01)),("entry down",entry<=0)]:
        m=tom&c.fillna(False); out["TOM "+nm]=((r[m].mean()-mu)*1e4,m.sum()/4)
    pe=prev
    for nm,c in [("all",pe.notna()),("entry >+1%",pe>0.01),("entry down",pe<=0)]:
        m=ph&c; out["pre-hol "+nm]=((r[m].mean()-mu)*1e4,m.sum())
    return out
g=pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]; g=g[g.index.dayofweek<5]
print("S&P: edge bp/day (trades)")
for a,b in [("1928","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]:
    o=cond_edges(g[a:b]); print(f"  {a}-{b}: "+"  ".join(f"{k} {v[0]:+5.1f} ({v[1]:.0f})" for k,v in o.items()))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
R={}
for s in IDX:
    p=pd.read_pickle(f"/home/user/desk/research/ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
    for a,b in [("1990","2009"),("2010","2026")]:
        if len(p[a:b])<1000: continue
        for k,v in cond_edges(p[a:b]).items():
            if k.startswith("TOM"): R.setdefault((k,a),[]).append(v[0])
print("Abroad TOM: median edge, markets positive")
for k in ["TOM all","TOM entry >+1%","TOM entry up 0..1%","TOM entry down"]:
    print(f"  {k:20s} "+"  ".join(f"{a}+: {np.nanmedian(R[(k,a)]):+5.1f} ({sum(v>0 for v in R[(k,a)])}/{len(R[(k,a)])})" for a in ("1990","2010")))
