"""Batch 114: sleeve split with the active dip reserve, long history. BTC-like sleeve fixed at 25% (T-bills + X); core vs reserve:
65/25/10, 60/25/15 (current), 55/25/20, 50/25/25. Model as batch 113 (1929+ core proxy, Fama-French reserve sim, windows from 1950).
Batch 89 rejected a bigger reserve on 2015-26 alone; this asks whether the long history disagrees.
Pre-registered: a split is adopted only if, for C with X = 0 and X = 10%, BOTH the 10-year median and the worst 10 years improve, and the
real 2015-26 whole account (b89/b77 harness) falls by no more than 0.5 point. Run from research/: python3 scripts/b114.py"""
import numpy as np, pandas as pd
exec(open("scripts/b113.py").read().split("print(f\"reserve alone")[0])
def acctw(core,X,res,w):
    ix=core["1950":].index; core=core.reindex(ix).fillna(0); w=np.array(w)
    df=pd.DataFrame({"c":core,"s":rf.reindex(ix).fillna(0)+X/252,"r":res.reindex(ix).fillna(0)}); m=df.index.to_period("M").values
    out=[];vals=w.copy()
    for i,row in enumerate(df.values):
        if i>0 and m[i]!=m[i-1]: vals=vals.sum()*w
        t0=vals.sum(); vals=vals*(1+row); out.append(vals.sum()/t0-1)
    return pd.Series(out,index=ix)
def dd(r): q=(1+r).cumprod(); return (1-q/q.cummax()).max()
for nm,L in [("B",2),("C",3)]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]
    for X in (0.0,0.10):
        for w in [(0.65,0.25,0.10),(0.60,0.25,0.15),(0.55,0.25,0.20),(0.50,0.25,0.25)]:
            r=acctw(core,X,RES[L],w); a=roll(r,5); b=roll(r,10)
            print(f"{nm} X={X:.0%} {w[0]:.0%}/{w[1]:.0%}/{w[2]:.0%}: 5y med {a.median():6.1%} worst5 {a.min():6.1%} | 10y med {b.median():6.1%} P>=20% {(b>=0.2).mean():4.0%} worst10 {b.min():6.1%} | worst drop {dd(r):4.0%}",flush=True)
