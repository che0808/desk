"""Batch 118: breaker window for the 3x trend legs: -25% within 15 / 20 (current) / 30 trading days -> cash until month end.
14 foreign indices (b67 method) and the US total market at 3x on the S&P 200-day signal (Fama-French, 1950-2026 by era).
Pre-registered: replace 20 days only if a window beats it in most foreign markets in each of full history, 1990-2009 and 2010-26, AND
in at least 3 of 4 US eras. Run from research/: python3 scripts/b118.py"""
import numpy as np, pandas as pd
exec(open("scripts/b67.py").read().split("rows=[]")[0])
W={"15d":(15,0.25),"20d":(20,0.25),"30d":(30,0.25),"none":None}
rows=[]
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]; r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]+0.025/252
    c=rf.reindex(r.index).ffill().fillna(0.0001); on=(p>p.rolling(200).mean()).reindex(r.index).shift(1).fillna(False).astype(bool)
    for bn,b in W.items():
        t=sim(r,c,on,3,b).iloc[252:]
        for per,(a,z) in {"full":(None,None),"90-09":("1990","2009"),"10-26":("2010","2026")}.items():
            x=t[a:z] if a else t
            if len(x)>500: m=met(x); rows.append(dict(mkt=nm,brk=bn,per=per,cagr=m[0],dd=m[1]))
D=pd.DataFrame(rows)
for per in ["full","90-09","10-26"]:
    d=D[D.per==per].pivot(index="mkt",columns="brk",values="cagr"); dd=D[D.per==per].pivot(index="mkt",columns="brk",values="dd")
    print(f"abroad 3x {per:6s}: median CAGR "+"  ".join(f"{k} {d[k].median():+.1%}" for k in W)+" | median DD "+"  ".join(f"{k} {dd[k].median():.0%}" for k in W)
          +f" | beat 20d: 15d {(d['15d']>d['20d']+1e-4).sum()}/{len(d)}, 30d {(d['30d']>d['20d']+1e-4).sum()}/{len(d)}")
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]["1945":]; g=g[g.index.dayofweek<5]
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=(ff["Mkt-RF"]+ff["RF"]).reindex(g.index).fillna(0); c=ff["RF"].reindex(g.index).ffill().fillna(0)
on=(g>g.rolling(200).mean()).shift(1).fillna(False).astype(bool)
print("US total market 3x on the S&P 200-day signal, CAGR/worst drop:")
T={k:sim(mk,c,on,3,b) for k,b in W.items()}
for a,z in [("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]:
    print(f"  {a}-{z}: "+"  ".join(f"{k} {met(T[k][a:z])[0]:5.1%}/DD{met(T[k][a:z])[1]:3.0%}" for k in W))
