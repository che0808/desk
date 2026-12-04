"""Batch 53: what are the odds of >=20%/yr? Rolling 5y/10y windows 1929-2026 of the SIMPLE proxy core (B: 2x legs, C: 3x legs), and of a
whole account 60 core / 25 BTC-like sleeve / 15 reserve with the sleeve earning T-bills + X (X = 0, 10, 20, 30%/yr) and the reserve
T-bills + 3%. Run from research/: python3 scripts/b53.py"""
import numpy as np, pandas as pd
src=open("scripts/b51.py").read().split('    E=[("1929"')[0].split('if PART=="proxy":\n')[1]
src="\n".join(l[4:] if l.startswith("    ") else l for l in src.split("\n"))
exec(src)
cores={}
for nm,L in [("B (2x legs)",2),("C (3x legs)",3)]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    cores[nm]=run("simple")["1929":"2026-11"]
def roll(r,y):
    e=(1+r).cumprod(); n=252*y; c=(e.shift(-n)/e)**(1/y)-1; return c.dropna()
def acct(core,X):
    sl=rf.reindex(core.index).fillna(0)+X/252; rs=rf.reindex(core.index).fillna(0)+0.03/252
    df=pd.DataFrame({"c":core,"s":sl,"r":rs}); m=df.index.to_period("M")
    out=[];vals=np.array([0.6,0.25,0.15])
    last=None
    for t,row in zip(df.index,df.values):
        if last is not None and m[len(out)]!=last: vals=vals.sum()*np.array([0.6,0.25,0.15])
        tot0=vals.sum(); vals=vals*(1+row); out.append(vals.sum()/tot0-1); last=m[len(out)-1]
    return pd.Series(out,index=df.index)
print(f"{'series':44s}{'5y: median':>11s}{'P>=20%':>8s}{'P<0':>6s}{'worst':>8s} |{'10y: median':>12s}{'P>=20%':>8s}{'worst':>8s}   (windows 1929-2026)")
for nm,c in cores.items():
    for lbl,r in [(f"core alone, {nm}",c)]+[(f"account {nm}, BTC sleeve T-bills+{X:.0%}",acct(c,X)) for X in (0.0,0.10,0.20,0.30)]:
        a=roll(r,5); b=roll(r,10)
        print(f"{lbl:44s}{a.median():11.1%}{(a>=0.2).mean():8.0%}{(a<0).mean():6.0%}{a.min():8.1%} |{b.median():12.1%}{(b>=0.2).mean():8.0%}{b.min():8.1%}",flush=True)
    a=roll(c["1950":],5); b=roll(c["1950":],10)
    print(f"{'  same core, windows from 1950 only':44s}{a.median():11.1%}{(a>=0.2).mean():8.0%}{(a<0).mean():6.0%}{a.min():8.1%} |{b.median():12.1%}{(b>=0.2).mean():8.0%}{b.min():8.1%}")
