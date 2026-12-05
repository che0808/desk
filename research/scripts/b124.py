"""Batch 124: the oil filter's threshold for the 3x-leg core (Version C). The +25% WTI y/y rule was chosen on the margin machine.
SIMPLE proxy 1929-2026 with legs at 2x (B) and 3x (C), thresholds +15% / +25% (current) / +35% / no filter.
Pre-registered: change C's threshold only if better than +25% in every era since 1950 with no deeper worst drop in any era.
Run from research/: python3 scripts/b124.py"""
import numpy as np, pandas as pd
src=open("scripts/b51.py").read().split('    E=[("1929"')[0].split('if PART=="proxy":\n')[1]
src="\n".join(l[4:] if l.startswith("    ") else l for l in src.split("\n"))
exec(src)
yoy=(o/o.shift(12)-1)
E=[("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1950","2026")]
print(f"{'SIMPLE proxy':28s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E)+"   months out 1950+")
for nm,L in [("B (2x legs)",2),("C (3x legs)",3)]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    for th in (0.15,0.25,0.35,None):
        spike=((yoy>th) if th is not None else (yoy>9e9)).reindex(idx,method="ffill").fillna(False).values
        r=run("simple"); out=[]
        for a,b in E:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        lab=f"+{th:.0%}" if th is not None else "no filter"
        print(f"{nm+' '+lab:28s}"+"".join(f"{c:>15s}" for c in out)+f"   {pd.Series(spike,index=idx)['1950':].mean():5.0%}",flush=True)
