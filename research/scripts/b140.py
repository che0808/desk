"""Batch 140 (new direction): financing-cost / rate-regime filter on the 200-day legs. When the annualised T-bill rate is above a
threshold, the legs drop one notch (C 3x->2x, B 2x->1x). Proxy 1929-2026 (b51 model, oil filter on).
Pre-registered: adopt only if, for B AND C at the 5% threshold, 1929-2026 CAGR improves, >=4 of 5 eras improve, worst drop is no deeper,
and the 4% and 6% thresholds agree in direction. Run from research/: python3 scripts/b140.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
rate=((1+rf)**252-1)
def leg(r, Lhi, Llo, thr):
    r=r.fillna(0); px=(1+r).cumprod(); on=(px>px.rolling(200).mean()).shift(1).fillna(False)
    hi=(rate.reindex(r.index).ffill().shift(1)>thr) if thr is not None else pd.Series(False,index=r.index)
    L=pd.Series(np.where(hi,Llo,Lhi),index=r.index).where(on,0.0)
    fee=np.where(L>2,0.0095,np.where(L>1,0.0090,0.0009))/252
    return L*r-(L-1).clip(lower=0)*(rf+0.004/252)+(1-L).clip(lower=0)*rf-fee*(L>0)-L.diff().abs().fillna(0)*0.001/3
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
hiday=(rate>0.05)
print("share of days with T-bills > 5%: "+", ".join(f"{a}-{b[2:]} {hiday[a:b].mean():.0%}" for a,b in E))
print(f"{'SIMPLE proxy (oil on)':30s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E)+"      1929-2026")
for vn,Lhi,Llo in [("B",2,1),("C",3,2)]:
    for thr in (None,0.04,0.05,0.06):
        s=leg(spx,Lhi,Llo,thr); q=leg(ndq,Lhi,Llo,thr).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
        r=run("simple"); out=[]
        for a,b in E+[("1929","2026")]:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        nm=f"{vn} {Lhi}x always" if thr is None else f"{vn} {Llo}x when T-bill>{thr:.0%}"
        print(f"{nm:30s}"+"".join(f"{c:>15s}" for c in out),flush=True)
