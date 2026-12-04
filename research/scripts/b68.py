"""Batch 68: faster re-entry after the circuit breaker: un-halt as soon as the index's 10-day realized vol is back below its 60-day
average (instead of waiting for month end). 14 foreign markets (b67-style) + US SIMPLE proxy 1929-2026. Run from research/."""
import numpy as np, pandas as pd
IDX={"N225":"Japan","FTSE":"UK","GDAXI":"Germany","HSI":"Hong Kong","GSPTSE":"Canada","FCHI":"France","SSMI":"Switzerland",
     "AEX":"Netherlands","STOXX50E":"Euro Stoxx 50","AXJO":"Australia","KS11":"Korea","TWII":"Taiwan","BVSP":"Brazil","MXX":"Mexico"}
rf=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")["RF"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
def calm_of(r): v10=r.rolling(10).std(); v60=r.rolling(60).std(); return (v10<v60).values
def sim(r,c,on,L,fast):
    rl=(L*r-(L-1)*(c+0.004/252)-0.0095/252).values; cv=c.values; onv=on.values; calm=calm_of(r)
    me=(r.index.to_series().dt.month!=r.index.to_series().shift(-1).dt.month).values
    out=np.zeros(len(r)); eq=1.0; hist=[1.0]; halted=False; prev=False
    for i in range(len(r)):
        inm=onv[i] and not halted; x=rl[i] if inm else cv[i]
        if inm!=prev: x-=0.001
        prev=inm; out[i]=x; eq*=1+x; hist.append(eq)
        if not halted and inm and eq/max(hist[-21:])-1<-0.25: halted=True; hist=[eq]
        elif halted and (me[i] or (fast and calm[i])): halted=False
    return pd.Series(out,index=r.index)
rows=[]
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]; r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]+0.025/252
    c=rf.reindex(r.index).ffill().fillna(0.0001); on=(p>p.rolling(200).mean()).reindex(r.index).shift(1).fillna(False).astype(bool)
    for L in (2,3):
        for f in (False,True):
            t=sim(r,c,on,L,f).iloc[252:]; m=met(t); rows.append(dict(mkt=nm,L=L,fast=f,cagr=m[0],dd=m[1]))
D=pd.DataFrame(rows)
for L in (2,3):
    a=D[(D.L==L)&(~D.fast)].set_index("mkt"); b=D[(D.L==L)&(D.fast)].set_index("mkt"); d=b.cagr-a.cagr
    print(f"intl {L}x full history: month-end re-entry {a.cagr.median():+.1%}/DD{a.dd.median():.0%}  fast re-entry {b.cagr.median():+.1%}/DD{b.dd.median():.0%}  fast better in {(d>1e-4).sum()}/{len(d)}, worse {(d<-1e-4).sum()}, same {(d.abs()<=1e-4).sum()}")
base=open("scripts/b22.py").read().split("S = run(")[0]
base=base.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
old="        if not halted and eq / max(hist[-21:]) - 1 < -0.25: halted = True"
assert old in base
base=base.replace(old,old+"\n        elif halted and FAST and CALM[i]: halted = False")
exec(base)
sr=spx.fillna(0); CALM=calm_of(sr)
def leg(r,L):
    r=r.fillna(0); px=(1+r).cumprod(); on=(px>px.rolling(200).mean()).shift(1).fillna(False)
    x=L*r-(L-1)*(rf+0.004/252)-0.0095/252
    return pd.Series(np.where(on,x,rf),index=r.index)-on.astype(int).diff().abs().fillna(0)*0.001
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1929","2026")]
print(f"\n{'US SIMPLE proxy':30s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for L in (2,3):
    s=leg(spx,L); q=leg(ndq,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    for FAST in (False,True):
        r=run("simple"); print(f"{f'{L}x legs, {'fast' if FAST else 'month-end'} re-entry':30s}"+"".join(f"{met(r[a:b])[0]:6.1%}/DD{met(r[a:b])[1]:3.0%}".rjust(15) for a,b in E),flush=True)
