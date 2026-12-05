"""Batch 129: 'what to expect' table for the adopted versions over the long history (windows from 1950), complementing batch 113 (5/10y)
and batch 116 (2015-26 only). Version C 55/25/20 (3x legs, 3x reserve) and B 60/25/15 (2x), BTC-like sleeve at T-bills + 0% or + 10%.
Percentiles of 1/3/5/10-year annualised returns, chance of a loss, worst calendar year, worst drop. Not a candidate: expectations only.
Run from research/: python3 scripts/b129.py"""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
def dd(r): q=(1+r).cumprod(); return (1-q/q.cummax()).max()
for nm,L,w in [("C",3,(0.55,0.25,0.20)),("B",2,(0.60,0.25,0.15))]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]
    for X in (0.0,0.10):
        r=acctw(core,X,RES[L],w); cy=r.groupby(r.index.year).apply(lambda v:(1+v).prod()-1)
        print(f"=== {nm} {w[0]:.0%}/{w[1]:.0%}/{w[2]:.0%}, BTC sleeve T-bills+{X:.0%}: worst drop {dd(r):.0%}, worst calendar year {cy.min():+.1%} ({cy.idxmin()}), losing calendar years {(cy<0).mean():.0%} of {len(cy)}")
        for y in (1,3,5,10):
            a=roll(r,y); p=np.percentile(a,[5,10,25,50,75,90])
            print(f"  {y:2d}y: 5% {p[0]:+6.1%}  10% {p[1]:+6.1%}  25% {p[2]:+6.1%}  median {p[3]:+6.1%}  75% {p[4]:+6.1%}  90% {p[5]:+6.1%} | P(loss) {(a<0).mean():4.0%}  P(>=20%) {(a>=0.2).mean():4.0%}  worst {a.min():+6.1%}",flush=True)
        if X==0.0:
            print("  worst 5 calendar years: "+", ".join(f"{k} {v:+.0%}" for k,v in cy.nsmallest(5).items()))
