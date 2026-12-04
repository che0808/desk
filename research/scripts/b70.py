"""Batch 70: independent check of dip rule A (RSI(2)<10 & above 200-day, exit first close above 5-day avg) on 14 foreign indices,
average return per day in a trade vs all days, 1990-2009 and 2010-26 (price indices, close-to-close). Run from research/."""
import numpy as np, pandas as pd
IDX={"N225":"Japan","FTSE":"UK","GDAXI":"Germany","HSI":"Hong Kong","GSPTSE":"Canada","FCHI":"France","SSMI":"Switzerland",
     "AEX":"Netherlands","STOXX50E":"Euro Stoxx 50","AXJO":"Australia","KS11":"Korea","TWII":"Taiwan","BVSP":"Brazil","MXX":"Mexico"}
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100-100/(1+up/dn)
def rule(p):
    ent=((rsi2(p)<10)&(p>p.rolling(200).mean())).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and pv[i]>ma5[i]: inp=False
        elif not inp and ent[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index)
rows=[]
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]; r=p.pct_change(); r=r.where(r.abs()<0.25)
    pos=rule(p).shift(1).fillna(0)
    row={"market":nm}
    for per,(a,b) in {"90-09":("1990","2009"),"10-26":("2010","2026")}.items():
        x=r[a:b]; ps=pos[a:b]
        if x.notna().sum()<500: continue
        row[per+" edge bp"]=(x[ps>0].mean()-x.mean())*1e4; row[per+" trades"]=int((ps.diff()==1).sum())
    rows.append(row)
D=pd.DataFrame(rows).set_index("market"); print(D.round(1).to_string())
for per in ["90-09","10-26"]:
    e=D[per+" edge bp"].dropna(); print(f"{per}: edge positive in {(e>0).sum()}/{len(e)} markets, median {e.median():+.1f} bp per day in trade (US SPY 1990-2026: about +11.8 bp)")
