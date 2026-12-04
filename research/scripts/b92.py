"""Batch 92: absolute-momentum check on the top-5 picks: a pick whose own 12-month return is negative is replaced by cash.
real: B core (2x liquid) 2002-26 in the realistic sim; proxy: b22 SIMPLE proxy 1929-2026. Usage: python3 b92.py real ; (research/) python3 scripts/b92.py proxy"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART=="real":
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
    fn="crash_nm_v7.py"
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]").replace("w=WFUN(h,live,top)","w=WFUN(h,live,top,dict(zip(live,m)))")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid: D2[c]=lx(c,2); emb2[c]=2
    def cur(h,live,top,mm):
        w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
    def absm(h,live,top,mm):
        w=np.zeros_like(h); t=[j for j in top[:5] if mm[j]>0]; w[t]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
    for nm,f in [("current top-5",cur),("top-5, cash if own 12m < 0",absm)]:
        WFUN=f; t=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
        print(f"{nm:30s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
else:
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
    src=src.replace('            else: new[top] = 0.1; nl = (0.25, 0.25)','''            elif kind == "absm": new[[t for t, mv in zip(top, np.sort(-m)[:5]) if -mv > 0]] = 0.1; nl = (0.25, 0.25)
            else: new[top] = 0.1; nl = (0.25, 0.25)''')
    assert 'kind == "absm"' in src
    exec(src)
    E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
    print(f"{'proxy (oil filter on)':30s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
    for nm,k in [("current top-5","simple"),("top-5, cash if own 12m < 0","absm")]:
        r=run(k); print(f"{nm:30s}"+"".join(f"{met(r[a:b])[0]:9.1%}/DD{met(r[a:b])[1]:3.0%} " for a,b in E),flush=True)
