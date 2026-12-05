"""Batch 146 proxy: top-5 by 12-month return / 12-month volatility vs raw 12-month return, 1929-2026 (b22/b51 model, oil on)."""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
src=src.replace("m = np.prod(1 + V[i - 251:i + 1, live], axis=0) - 1; top","m = np.prod(1 + V[i - 251:i + 1, live], axis=0) - 1\n            if RISKADJ: m = m / (np.std(V[i - 251:i + 1, live], axis=0) * np.sqrt(252) + 1e-6)\n            top")
exec(src)
def leg(r, L):
    r=r.fillna(0); px=(1+r).cumprod(); f=(px>px.rolling(200).mean()).astype(float).shift(1).fillna(0.0)
    return f*(L*r-(L-1)*(rf+0.004/252)-(0.0095 if L>2 else 0.009)/252)+(1-f)*rf-f.diff().abs().fillna(0)*0.001
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
print(f"{'':26s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E)+"      1929-2026")
for vn,L in [("B",2),("C",3)]:
    s=leg(spx,L); q=leg(ndq,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    for RISKADJ in (False,True):
        r=run("simple"); out=[]
        for a,b in E+[("1929","2026")]:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{vn+(' return/vol' if RISKADJ else ' 12-month (current)'):26s}"+"".join(f"{c:>15s}" for c in out),flush=True)
