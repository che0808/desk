"""Batch 101: presidential-cycle leverage tilt. The S&P/Nasdaq trend legs use 3x funds only in pre-election years (1931, 1935, ..., 2023, 2027)
and 2x otherwise, vs always 2x (B) and always 3x (C). SIMPLE proxy 1929-2026. Pre-registered: the tilt must beat always-2x in every era
and match always-3x's return with a smaller drop in most eras. Usage (from research/): python3 scripts/b101.py"""
import numpy as np, pandas as pd
src=open("scripts/b48.py").read().split("E=[(")[0]; exec(src)
s2,s3=leg(spx,"2x"),leg(spx,"3x"); q2,q3=leg(ndq,"2x"),leg(ndq,"3x")
q2=q2.where(ndq.notna()).fillna(s2); q3=q3.where(ndq.notna()).fillna(s3)
yr3=pd.Series(((idx.year-1931)%4==0),index=idx)
r=spx.fillna(0)
print("S&P average return by year of the presidential term (price + 3.5% div approx):")
for a,b in [("1929","1975"),("1976","2026")]:
    y=(1+r[a:b]).groupby(r[a:b].index.year).prod()-1; k=(y.index-1929)%4
    print(f"  {a}-{b}: "+"  ".join(f"yr{(j)+1}: {y[k==j].mean():+.1%}" for j in range(4)))
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
print(f"{'SIMPLE proxy (oil on)':34s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
for nm,(ls,lq) in {"legs always 2x (B)":(s2,q2),"legs always 3x (C)":(s3,q3),"3x only in pre-election years":(s3.where(yr3,s2),q3.where(yr3,q2))}.items():
    legS=ls.fillna(rf); legQ=lq.fillna(legS); rr=run("simple")
    print(f"{nm:34s}"+"".join(f"{met(rr[a:b])[0]:9.1%}/DD{met(rr[a:b])[1]:3.0%} " for a,b in E),flush=True)
