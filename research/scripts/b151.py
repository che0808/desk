"""Batch 151 (built on batch 55): 3x only when the market has NOT been choppy. Choppiness = number of 200-day crossings in the last
2 years; CH4: 3x if <= 4 crossings, else 2x; CH8: <= 8. Pre-registered: a CH switch is adopted for C only if its median over the 14 foreign
markets beats plain 3x in full history AND 2010-26, and the US proxy 1929-2026 is within 0.2 pt of 3x with no deeper worst drop.
Original batch 55 text: 3x only when the trend is strong, else 2x (cash below the 200-day average). Pre-registered switches (no tuning):
 S1: 3x when the 200-day average is rising over the last 20 days; S2: 3x when the 12-month return is above +10%.
Tested on 14 international indices (b40 data) and the US SIMPLE proxy 1929-2026. Run from research/: python3 scripts/b55.py"""
import numpy as np, pandas as pd
def Lser(p,mode):
    ma=p.rolling(200).mean(); on=p>ma
    if mode=="2x": L=pd.Series(2.0,index=p.index)
    elif mode=="3x": L=pd.Series(3.0,index=p.index)
    elif mode=="S1": L=pd.Series(np.where(ma>ma.shift(20),3.0,2.0),index=p.index)
    elif mode=="S2": L=pd.Series(np.where(p/p.shift(252)-1>0.10,3.0,2.0),index=p.index)
    else:
        k=4 if mode=="CH4" else 8; x=on.astype(int).diff().abs().rolling(504).sum()
        L=pd.Series(np.where(x<=k,3.0,2.0),index=p.index)
    return L.where(on,0.0)
MODES=["2x","3x","CH4","CH8"]
rf=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")["RF"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
IDX={"N225":"Japan","FTSE":"UK","GDAXI":"Germany","HSI":"Hong Kong","GSPTSE":"Canada","FCHI":"France","SSMI":"Switzerland",
     "AEX":"Netherlands","STOXX50E":"Euro Stoxx 50","AXJO":"Australia","KS11":"Korea","TWII":"Taiwan","BVSP":"Brazil","MXX":"Mexico"}
res={m:{} for m in MODES}
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]
    r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]; c=rf.reindex(r.index).ffill().fillna(0.0001); r=r+0.025/252
    for m in MODES:
        L=Lser(p,m).reindex(r.index).shift(1).fillna(0)
        t=L*r-(L-1).clip(lower=0)*(c+0.004/252)+(L==0)*c-(L>0)*0.0095/252-L.diff().abs().fillna(0)*0.001/3
        res[m][nm]=t.iloc[252:]
for per,(a,b) in {"full history":(None,None),"1990-2009":("1990","2009"),"2010-26":("2010","2026")}.items():
    out=[]
    for m in MODES:
        v=[met(x[a:b] if a else x) for x in res[m].values() if len(x[a:b] if a else x)>500]
        out.append((np.median([q[0] for q in v]),np.median([q[1] for q in v])))
    w3=sum(met(res['CH4'][k][a:b] if a else res['CH4'][k])[0]>met(res['3x'][k][a:b] if a else res['3x'][k])[0] for k in res['CH4'] if len(res['CH4'][k][a:b] if a else res['CH4'][k])>500)
    print(f"intl {per:13s} median CAGR/DD: "+"  ".join(f"{m} {c:+.1%}/{d:.0%}" for m,(c,d) in zip(MODES,out)))
# US proxy
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
def legUS(r,m):
    r=r.fillna(0); px=(1+r).cumprod(); L=Lser(px,m).shift(1).fillna(0)
    fee=np.where(L>2,0.0095,np.where(L>1,0.0090,0.0009))/252
    return L*r-(L-1).clip(lower=0)*(rf+0.004/252)+(L==0)*rf-fee*(L>0)-L.diff().abs().fillna(0)*0.001/3
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1929","2026")]
print(f"\n{'US SIMPLE proxy (oil on)':26s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for m in MODES:
    s=legUS(spx,m); q=legUS(ndq,m).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    r=run("simple"); out=[]
    for a,b in E:
        e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
    print(f"{m:26s}"+"".join(f"{c:>15s}" for c in out),flush=True)
