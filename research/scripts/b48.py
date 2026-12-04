"""Batch 48: volatility-managed leverage on the S&P / Nasdaq trend legs (aiming above 20%/yr).
Leg exposure = min(Lmax, target_vol / 20-day realized vol), only while the index is above its 200-day average; held via 3x funds + T-bills,
re-sized weekly (and immediately when the trend turns). Compared with the current fixed 2x leg and a fixed 3x leg, 1929-2026,
then dropped into the SIMPLE proxy (top-5 + legs). Run from research/: python3 scripts/b48.py"""
import pandas as pd, numpy as np
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
def leg(r, mode, tv=0.25, Lmax=3.0):
    r=r.fillna(0); px=(1+r).cumprod(); on=(px>px.rolling(200).mean()).shift(1).fillna(False)
    if mode=="2x": L=pd.Series(2.0,index=r.index)
    elif mode=="3x": L=pd.Series(3.0,index=r.index)
    else:
        rv=r.rolling(20).std()*np.sqrt(252)
        Lw=(tv/rv).clip(0,Lmax).shift(1)
        wk=pd.Series(r.index.to_period("W"),index=r.index); first=wk!=wk.shift(1)
        L=Lw.where(first).ffill().fillna(1.0)          # re-size weekly
    L=L.where(on,0.0)
    fee=np.where(L>2,0.0095,np.where(L>1,0.0090,0.0009))/252
    ret=L*r-(L-1).clip(lower=0)*(rf+0.004/252)+(1-L).clip(lower=0)*rf-fee*(L>0)-L.diff().abs().fillna(0)*0.001/3*np.where(L>0,1,1)
    return ret
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
def row(r): 
    out=[]
    for a,b in E:
        e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
    return "".join(f"{c:>15s}" for c in out)
print(f"{'S&P leg alone':34s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
modes=[("fixed 2x (current)","2x",None,None),("fixed 3x","3x",None,None),("vol-managed 20%, max 3x","vm",0.20,3.0),
       ("vol-managed 25%, max 3x","vm",0.25,3.0),("vol-managed 30%, max 3x","vm",0.30,3.0),("vol-managed 25%, max 2x","vm",0.25,2.0)]
LEG={}
for nm,m,tv,lm in modes:
    s=leg(spx,m,tv or 0.25,lm or 3.0); q=leg(ndq,m,tv or 0.25,lm or 3.0); LEG[nm]=(s,q.where(ndq.notna()).fillna(s))
    print(f"{nm:34s}"+row(s),flush=True)
crash=pd.Timestamp("1987-10-19")
for nm,(s,q) in LEG.items(): print(f"  1987-10-19 one-day loss, {nm:28s} {s.loc[crash]:+.1%}")
print(f"\n{'SIMPLE proxy (oil on)':34s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for nm,(s,q) in LEG.items():
    legS=s.fillna(rf); legQ=q.fillna(legS)
    r=run("simple"); print(f"{nm:34s}"+row(r),flush=True)
    x=r["1929":"2026"]; e=(1+x).cumprod(); y=len(x)/252
    roll=((e.shift(-1260)/e)**(1/5)-1).dropna()
    print(f"{'':34s} 1929-2026 {e.iloc[-1]**(1/y)-1:5.1%}/DD{(1-e/e.cummax()).max():3.0%}   5y windows >=20%/yr: {(roll>=0.2).mean():.0%}  median 5y {roll.median():.1%}")
