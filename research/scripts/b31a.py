"""Batch 31a: top-5 lookback for SIMPLE (1/3/6/12 months). Part 1: real core 2002-26 (run in the scratchpad, like b21a).
Part 2: pre-2000 proxy (b22 pool) 1929-2026."""
import sys
PART = sys.argv[1] if len(sys.argv) > 1 else "real"
if PART == "real":
    import numpy as np, pandas as pd
    SPREAD=0.03; MAXTOT=1.0; WFUN=None; LB=63
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm_v7.py")
    exec(src.replace('open("crash_nm_v7.py").read()','open("crash_nm_v7.py").read().replace("V[i-63:i,live]","V[i-LB:i,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    import inspect
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid: D2[c]=lx(c,2); emb2[c]=2
    WFUN=simple(5,0.10,0.25,iS,iQ)
    for lb in [21,63,126,252]:
        LB=lb; t=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
        print(f"lookback {lb//21:2d} months: 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
else:
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - LB:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - LB + 1:i + 1, live]")
    exec(src)
    print(f"{'lookback':10s}" + "".join(f"{a+'-'+b[2:4]:>17s}" for a, b in [("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]))
    for LB in [21, 63, 126, 252]:
        S_ = run("simple")
        print(f"{LB//21:2d} months " + "".join(f"{met(S_[a:b])[0]:9.1%}/DD{met(S_[a:b])[1]:3.0%}  " for a, b in [("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]), flush=True)
