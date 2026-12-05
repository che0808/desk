"""Batch 144 (implementation): index futures (e.g. Micro E-mini MES/MNQ) instead of leveraged funds for the 200-day legs.
Funds: fee 0.90-0.95%/yr + financing T-bill+0.4% (model; real 3x funds lag the model a further 0.6-1.0%/yr, batch 65).
Futures: ~0.03%/yr commissions/roll + financing T-bill+0.25% (typical recent implied financing). Proxy 1929-2026, oil filter on.
Run from research/: python3 scripts/b144.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
def leg(r, L, fee, spr):
    r=r.fillna(0); px=(1+r).cumprod(); f=(px>px.rolling(200).mean()).astype(float).shift(1).fillna(0.0)
    return f*(L*r-(L-1)*(rf+spr/252)-fee/252)+(1-f)*rf-f.diff().abs().fillna(0)*0.001
E=[("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1950","2026")]
print(f"{'':34s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for vn,L,fee in [("B",2,0.0090),("C",3,0.0095)]:
    for nm,fe,sp in [("leveraged funds (model)",fee,0.004),("funds, real-fund drag",fee+(0.003 if L==2 else 0.008),0.004),("futures",0.0003,0.0025)]:
        s=leg(spx,L,fe,sp); q=leg(ndq,L,fe,sp).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
        r=run("simple"); out=[]
        for a,b in E:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{vn+' core, '+nm:34s}"+"".join(f"{c:>15s}" for c in out),flush=True)
