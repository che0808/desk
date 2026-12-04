"""Batch 62: multi-speed trend on the stock legs: exposure = 2x (or 3x) x fraction of [price > 50/100/200-day MA] (0, 1/3, 2/3, 1),
vs the current single 200-day switch. US SIMPLE proxy 1929-2026 + 14 international indices (b40 data). Pre-registered (no tuning).
Run from research/: python3 scripts/b62.py"""
import numpy as np, pandas as pd
def score(px,mode):
    if mode=="200d": return (px>px.rolling(200).mean()).astype(float)
    return sum((px>px.rolling(n).mean()).astype(float) for n in (50,100,200))/3
def legret(r,c,L,mode):
    r=r.fillna(0); px=(1+r).cumprod(); e=(score(px,mode)*L).shift(1).fillna(0)
    return e*r-(e-1).clip(lower=0)*(c+0.004/252)+(1-e).clip(lower=0)*c-(e>0)*0.0095/252*(L>1)-e.diff().abs().fillna(0)*0.001/L
rf=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")["RF"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
IDX={"N225":"Japan","FTSE":"UK","GDAXI":"Germany","HSI":"Hong Kong","GSPTSE":"Canada","FCHI":"France","SSMI":"Switzerland",
     "AEX":"Netherlands","STOXX50E":"Euro Stoxx 50","AXJO":"Australia","KS11":"Korea","TWII":"Taiwan","BVSP":"Brazil","MXX":"Mexico"}
R={}
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]; r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]+0.025/252
    c=rf.reindex(r.index).ffill().fillna(0.0001)
    R[nm]={m:legret(r,c,2,m).iloc[252:] for m in ("200d","multi")}
for per,(a,b) in {"full":(None,None),"1990-2009":("1990","2009"),"2010-26":("2010","2026")}.items():
    res={m:[met(R[k][m][a:b] if a else R[k][m]) for k in R if len(R[k][m][a:b] if a else R[k][m])>500] for m in ("200d","multi")}
    wins=sum(x[0]>y[0] for x,y in zip(res["multi"],res["200d"])); rat=sum(x[0]/x[1]>y[0]/y[1] for x,y in zip(res["multi"],res["200d"]))
    print(f"intl 2x {per:10s}: median 200d {np.median([x[0] for x in res['200d']]):+.1%}/DD{np.median([x[1] for x in res['200d']]):.0%}  multi {np.median([x[0] for x in res['multi']]):+.1%}/DD{np.median([x[1] for x in res['multi']]):.0%}  multi higher return in {wins}/{len(res['multi'])}, better return/DD in {rat}/{len(res['multi'])}")
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1929","2026")]
print(f"\n{'US SIMPLE proxy (oil on)':28s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for L in (2,3):
    for m in ("200d","multi"):
        s=legret(spx,rf,L,m); q=legret(ndq,rf,L,m).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
        r=run("simple"); print(f"{f'{L}x legs, {m}':28s}"+"".join(f"{met(r[a:b])[0]:6.1%}/DD{met(r[a:b])[1]:3.0%}".rjust(15) for a,b in E),flush=True)
