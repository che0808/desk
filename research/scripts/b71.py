"""Batch 71: independent checks abroad of (1) dip rule C (Monday down -> hold Tuesday) and (2) the turn-of-month effect
(last trading day + first 3 days), 14 foreign indices, 1990-2009 and 2010-26. Run from research/."""
import numpy as np, pandas as pd
IDX={"N225":"Japan","FTSE":"UK","GDAXI":"Germany","HSI":"Hong Kong","GSPTSE":"Canada","FCHI":"France","SSMI":"Switzerland",
     "AEX":"Netherlands","STOXX50E":"Euro Stoxx 50","AXJO":"Australia","KS11":"Korea","TWII":"Taiwan","BVSP":"Brazil","MXX":"Mexico"}
res={"Monday rule":{},"turn-of-month":{}}
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]; r=p.pct_change(); r=r.where(r.abs()<0.25)
    mon=((p.index.dayofweek==0)&(p.diff()<0)); posM=pd.Series(mon.astype(float),index=p.index).shift(1).fillna(0)
    s=pd.Series(1,index=p.index); per=p.index.to_period("M")
    tom=((s.groupby(per).cumcount(ascending=False)==0)|(s.groupby(per).cumcount()<=2))
    for k,pos in [("Monday rule",posM>0),("turn-of-month",tom)]:
        for pr,(a,b) in {"90-09":("1990","2009"),"10-26":("2010","2026")}.items():
            x=r[a:b]; m=pos[a:b]
            if x.notna().sum()>500: res[k].setdefault(pr,[]).append((x[m].mean()-x.mean())*1e4)
for k,v in res.items():
    for pr,e in v.items():
        e=np.array(e); print(f"{k:14s} {pr}: edge positive in {(e>0).sum()}/{len(e)} markets, median {np.median(e):+.1f} bp per day held")
