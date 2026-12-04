"""Batch 32: momentum lookback for the MARGIN full core (3m vs 12m vs 12-1m), and 12-1m for SIMPLE.
Usage (scratchpad, next to crash_*_v7.py): python3 b32.py margin | simple ; (research/): python3 scripts/b32.py proxy"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART in ("margin","simple"):
    SPREAD=0.03; WFUN=None; LB=63; SKIP=0
    fn="crash_m_v7.py" if PART=="margin" else "crash_nm_v7.py"
    if PART=="simple": MAXTOT=1.0
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    if PART=="simple":
        for c in liquid: D2[c]=lx(c,2); emb2[c]=2
        WFUN=simple(5,0.10,0.25,iS,iQ); kw=dict(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
    else:
        WFUN=lambda h,live,top:(lambda w:(w.__setitem__(live,0.5/len(live)),w.__setitem__(top[:5],w[top[:5]]+0.1),w)[2])(np.zeros_like(h))
        kw=dict(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
    for lb,sk,lbl in [(63,0,"3 months (current)" if PART=="margin" else "3 months"),(252,0,"12 months" + (" (current)" if PART=="simple" else "")),(252,21,"12-1 months (skip latest month)"),(126,0,"6 months")]:
        if PART=="simple" and lb==63: continue
        LB,SKIP=lb,sk; t=tr4(**kw)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
        print(f"{PART:6s} {lbl:34s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
else:
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - LB:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - LB + 1:i + 1 - SKIP, live]")
    exec(src)
    E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
    print(f"{'proxy':28s}" + "".join(f"{a+'-'+b[2:4]:>17s}" for a, b in E))
    for kind in ["full","simple"]:
        for LB,SKIP,lbl in [(63,0,"3m"),(252,0,"12m"),(252,21,"12-1m")]:
            S_=run(kind); print(f"{kind:6s} {lbl:21s}" + "".join(f"{met(S_[a:b])[0]:9.1%}/DD{met(S_[a:b])[1]:3.0%}  " for a, b in E), flush=True)
