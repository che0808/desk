"""Batch 143 (new direction): trend ENSEMBLE on the S&P/Nasdaq legs. Leg exposure = L x (share of 3 moving averages the price is above),
instead of all-in/all-out at the 200-day. Proxy 1929-2026 (b51 model, oil filter on). Pre-registered: adopt only if B AND C improve
1929-2026 and in >=4 of 5 eras with no deeper worst drop; then international check (14 foreign indices) and real 2002-26 cores.
Run from research/: python3 scripts/b143.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
def leg(r, L, mas=(200,)):
    r=r.fillna(0); px=(1+r).cumprod()
    f=sum((px>px.rolling(n).mean()).astype(float) for n in mas)/len(mas); f=f.shift(1).fillna(0.0)
    fee=(0.0095 if L>2 else 0.0090)/252
    return f*(L*r-(L-1)*(rf+0.004/252)-fee)+(1-f)*rf-f.diff().abs().fillna(0)*0.001
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
print(f"{'':28s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E)+"      1929-2026")
for vn,L in [("B",2),("C",3)]:
    for mas in [(200,),(150,200,250),(100,200,300),(50,100,200)]:
        s=leg(spx,L,mas); q=leg(ndq,L,mas).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
        r=run("simple"); out=[]
        for a,b in E+[("1929","2026")]:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{vn+' '+'/'.join(map(str,mas)):28s}"+"".join(f"{c:>15s}" for c in out),flush=True)
