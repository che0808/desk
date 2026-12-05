"""Batch 139: projections for the report. Block bootstrap (1-year blocks, random start days) of the long-history account
returns (1950-2026, same model as batch 129: no-margin B 60/25/15 with 2x legs, C 55/25/20 with 3x legs; BTC-like sleeve at
T-bills + 0% or +10%), with an execution/decay haircut of 0, 2 or 4 points a year subtracted. Dollar outcomes from $10,000.
Not a candidate: expectations only. Run from research/: python3 scripts/b139.py"""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
rng=np.random.default_rng(139); N=20000; B=252
def boot(r,years,hc):
    x=np.log1p(r.values-hc/252); n=len(x); out=np.empty(N)
    for k in range(N):
        st=rng.integers(0,n-B,size=years); out[k]=sum(x[s:s+B].sum() for s in st)
    return np.exp(out)
for nm,L,w in [("C",3,(0.55,0.25,0.20)),("B",2,(0.60,0.25,0.15))]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]
    for X in (0.0,0.10):
        r=acctw(core,X,RES[L],w)["1950":]
        for hc in (0.0,0.02,0.04):
            line=[]
            for y in (1,5,10,20):
                g=boot(r,y,hc); p=np.percentile(g,[10,50,90])*10000; cagr=np.median(g)**(1/y)-1
                p20=(g**(1/y)-1>=0.20).mean(); pl=(g<1).mean()
                line.append(f"{y:2d}y: 10% ${p[0]:>9,.0f} | median ${p[1]:>10,.0f} ({cagr:5.1%}/yr) | 90% ${p[2]:>10,.0f} | P(>=20%/yr) {p20:4.0%} P(loss) {pl:4.0%}")
            print(f"=== {nm}, BTC sleeve T-bills+{X:.0%}, haircut {hc:.0%}/yr"); print("\n".join("  "+l for l in line),flush=True)
