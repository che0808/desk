"""Batch 119: size dip rules by evidence in Version C's reserve: rule A (RSI2) uses the whole reserve, rule C (Monday) only half.
Pre-registered: adopt only if the 1950+ 10y median and worst 10y improve (BTC sleeve T-bills + 0% and + 10%) and the real 2015-26 account
(scratchpad b119b.py) improves in both halves. Run from research/: python3 scripts/b119.py"""
import numpy as np, pandas as pd
exec(open("scripts/b113.py").read().split("print(f\"reserve alone")[0])
exec("def acctw"+open("scripts/b114.py").read().split("def acctw")[1].split("def dd")[0])
A_=gate(ruleA(g),g); C_=gate(ruleC(g),g)
def resv(wc):
    e2=(A_+wc*C_).clip(upper=1).shift(1).fillna(0); cal2=pd.Series(np.where(e2>0,0,(tom_flag(g.index)|preh(g.index)).astype(float)),index=g.index)
    x2=e2+cal2; return rfg+x2*((3*mk-2*rfg-0.0095/252)-rfg)-x2.diff().abs().fillna(0)*0.0004
L=3; s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
core=run("simple")["1929":"2026-11"]
for X in (0.0,0.10):
    for nm,wc in [("rule C full size (current)",1.0),("rule C half size",0.5)]:
        r=acctw(core,X,resv(wc),(0.55,0.25,0.20)); b=roll(r,10)
        print(f"X={X:.0%} {nm:28s} 10y median {b.median():6.2%} worst 10y {b.min():6.2%}",flush=True)
