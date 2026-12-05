"""Batch 153 (new direction): cap the oil filter's spell length. After N consecutive months in a spike (N = 6 or 12), the core goes back in
until oil falls back below the threshold (a new spike can then start a new spell). Proxy 1929-2026 (b22/b51 model).
Pre-registered: adopt only if B AND C improve 1929-2026 and in >=4 of 5 eras with no deeper worst drop. Run from research/: python3 scripts/b153.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
src=src.replace('"https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC"','"ext/fred_WTISPLC.csv"')
exec(src)
def leg(r, L):
    r=r.fillna(0); px=(1+r).cumprod(); f=(px>px.rolling(200).mean()).astype(float).shift(1).fillna(0.0)
    return f*(L*r-(L-1)*(rf+0.004/252)-(0.0095 if L>2 else 0.009)/252)+(1-f)*rf-f.diff().abs().fillna(0)*0.001
def capped(N):
    m=spm.copy(); run_=0; out=[]
    for v in m.values:
        run_=run_+1 if v else 0; out.append(bool(v) and (N is None or run_<=N))
    return pd.Series(out,index=m.index).reindex(idx,method="ffill").fillna(False).values
spells=(spm.astype(int).diff()==1).sum(); runs=[]; c=0
for v in spm.values:
    if v: c+=1
    elif c: runs.append(c); c=0
print(f"oil spells since 1946: {spells}; months per spell median {np.median(runs):.0f}, longest {max(runs)}; spells over 6 months: {sum(r>6 for r in runs)}, over 12: {sum(r>12 for r in runs)}")
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
print(f"{'':24s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E)+"      1929-2026")
for vn,L in [("B",2),("C",3)]:
    s=leg(spx,L); q=leg(ndq,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    for N in (None,6,12):
        spike=capped(N); r=run("simple"); out=[]
        for a,b in E+[("1929","2026")]:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{vn+(' current' if N is None else f' cap {N} months'):24s}"+"".join(f"{c:>15s}" for c in out),flush=True)
