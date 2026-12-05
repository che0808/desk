"""Batch 103: should the S&P and Nasdaq trend legs switch together? (a) current: each leg on its own 200-day; (b) both held while EITHER
index is above its 200-day; (c) both held only while BOTH are above. 2x legs (B) and 3x legs (C) in the SIMPLE proxy, 1975-2026
(before 1971 the two legs are the same). Pre-registered: change only if better in 1975-99, 2000-13 and 2014-26 without a deeper drop.
Usage (from research/): python3 scripts/b103.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
def xL(r,L): return L*r-(L-1)*(rf+0.004/252)-(0.0095 if L>1 else 0.0009)/252
def on_(r):
    px=(1+r.fillna(0)).cumprod(); return (px>px.rolling(200).mean()).shift(1).fillna(False)
oS=on_(spx); oQ=on_(ndq).where(ndq.notna(),oS).astype(bool)
nq_=ndq.where(ndq.notna(),spx).fillna(0); sp_=spx.fillna(0)
def mk(on,r,L): return pd.Series(np.where(on,xL(r,L),rf),index=idx)-on.astype(int).diff().abs().fillna(0)*0.001
E=[("1975","1999"),("2000","2013"),("2014","2026")]
print(f"{'SIMPLE proxy':40s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
for L in (2,3):
    for nm,(a1,a2) in {"each leg on its own 200-day (current)":(oS,oQ),"both on while EITHER is above":(oS|oQ,oS|oQ),"both on only while BOTH are above":(oS&oQ,oS&oQ)}.items():
        legS=mk(a1,sp_,L); legQ=mk(a2,nq_,L); r=run("simple")
        print(f"{L}x {nm:37s}"+"".join(f"{met(r[a:b])[0]:9.1%}/DD{met(r[a:b])[1]:3.0%} " for a,b in E),flush=True)
