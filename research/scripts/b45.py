"""Batch 45: SIMPLE core without the top-5 picks. (a) SPY/QQQ 200-day legs only (50/50); (b) 50% equal weight over all live streams + legs 25/25.
Usage (scratchpad): python3 b45.py real ; python3 b45.py mix ; (research/) python3 scripts/b45.py proxy"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART=="real":
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
    fn="crash_nm_v7.py"
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid: D2[c]=lx(c,2); emb2[c]=2
    def legs(h,live,top):
        w=np.zeros_like(h); w[iS]=0.5; w[iQ]=0.5; return w
    def ew(h,live,top):
        w=np.zeros_like(h); w[live]=0.5/len(live); w[iS]+=0.25; w[iQ]+=0.25; return w
    out={}
    for nm,f in [("(a) SPY/QQQ legs only",legs),("(b) EW all + legs",ew)]:
        WFUN=f; t=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True); out[nm]=t
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
        print(f"{nm:24s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
    pd.to_pickle(out,"ext/b45_core.pkl")
elif PART=="mix":
    _b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
    Sg=pd.read_pickle("ext/b33_simple.pkl"); R=pd.read_pickle("ext/b45_core.pkl")
    for nm,c in [("current SIMPLE (top-5 12m)",Sg["12m equal (current)"]),*R.items()]:
        r,_=mixr([c.reindex(idx).fillna(0),btc,dip_res],[0.6,0.25,0.15],"band5")
        x=m2(r,"2015","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11")
        print(f"B with {nm:28s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}")
else:
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
    src=src.replace('            else: new[top] = 0.1; nl = (0.25, 0.25)','''            elif kind == "legs": nl = (0.5, 0.5)
            elif kind == "ew": new[live] = 0.5 / len(live); nl = (0.25, 0.25)
            else: new[top] = 0.1; nl = (0.25, 0.25)''')
    assert 'kind == "legs"' in src
    exec(src)
    E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
    print(f"{'proxy (oil filter on)':26s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
    for kind,lbl in [("simple","current (top-5 12m)"),("legs","(a) legs only"),("ew","(b) EW all + legs")]:
        r=run(kind); row=[]
        for a,b in E:
            x=r[a:b]; e=(1+x).cumprod(); y=len(x)/252; row.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{lbl:26s}"+"".join(f"{c:>16s}" for c in row),flush=True)
