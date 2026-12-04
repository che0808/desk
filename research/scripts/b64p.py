"""Batch 64 proxy: breaker window/threshold for the 3x-leg (Version C) and 2x-leg (B) SIMPLE proxy 1929-2026. Run from research/."""
import numpy as np, pandas as pd
base=open("scripts/b22.py").read().split("S = run(")[0]
base=base.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
base=base.replace("eq / max(hist[-21:]) - 1 < -0.25","eq / max(hist[-(BW+1):]) - 1 < -BX")
assert "BW+1" in base
exec(base)
def leg(r,L):
    r=r.fillna(0); px=(1+r).cumprod(); on=(px>px.rolling(200).mean()).shift(1).fillna(False)
    x=L*r-(L-1)*(rf+0.004/252)-0.0095/252
    return pd.Series(np.where(on,x,rf),index=r.index)-on.astype(int).diff().abs().fillna(0)*0.001
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1929","2026")]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
print(f"{'proxy':30s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for L in (2,3):
    s=leg(spx,L); q=leg(ndq,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    for BW,BX,nm in [(20,0.25,"-25%/20d (current)"),(10,0.25,"-25%/10d"),(20,0.30,"-30%/20d"),(20,9.9,"no breaker")]:
        r=run("simple"); print(f"{f'{L}x legs, {nm}':30s}"+"".join(f"{met(r[a:b])[0]:6.1%}/DD{met(r[a:b])[1]:3.0%}".rjust(15) for a,b in E),flush=True)
