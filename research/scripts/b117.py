"""Batch 117: Version B with its dip reserve in 3x funds (UPRO/TQQQ) instead of 2x (SSO/QLD), core unchanged (2x legs), 60/25/15,
calendar trades on. Long history (b113 model, windows from 1950). Pre-registered: adopt for B only if (1) the 10y median and the worst
10 years improve with the BTC sleeve at T-bills + 0% and + 10%, (2) the real 2015-26 account improves in both halves, and (3) B's worst
drop and worst calendar year are no more than 1 point worse in both the long history and 2015-26 (B is the lower-risk version).
Run from research/: python3 scripts/b117.py   (real-account part: scratchpad b117b.py)"""
import numpy as np, pandas as pd
exec(open("scripts/b113.py").read().split("print(f\"reserve alone")[0])
def dd(r): q=(1+r).cumprod(); return (1-q/q.cummax()).max()
L=2; s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
core=run("simple")["1929":"2026-11"]
for X in (0.0,0.10):
    for nm,res in [("B, reserve 2x (current)",RES[2]),("B, reserve 3x",RES[3])]:
        r=acct(core,X,res); b=roll(r,10); y=(1+r).groupby(r.index.year).prod()-1
        print(f"X={X:.0%} {nm:24s} 10y median {b.median():6.2%} worst 10y {b.min():6.2%} | worst drop {dd(r):5.1%} worst year {y.min():+6.1%}",flush=True)
