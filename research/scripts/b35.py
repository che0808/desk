"""Batch 35: rate-shock years with and WITHOUT the oil filter.
Usage (scratchpad): python3 b35.py margin | simple  -> ext/b35_<part>.pkl ; (research/): python3 scripts/b35.py proxy ; (scratchpad) python3 b35.py report"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART in ("margin","simple"):
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0
    fn="crash_m_v7.py" if PART=="margin" else "crash_nm_v7.py"
    if PART=="simple": MAXTOT=1.0
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    if PART=="simple":
        for c in liquid: D2[c]=lx(c,2); emb2[c]=2
        def WFUN(h,live,top):
            w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
        kw=dict(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
    else:
        def WFUN(h,live,top):
            w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=0.1; return w
        kw=dict(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
    out={"with oil filter":tr4(**kw)}
    print("oil months 2002-26:", f"{spd.mean():.0%}", flush=True)
    spd=np.zeros(len(spd),dtype=bool)
    out["NO oil filter"]=tr4(**kw)
    pd.to_pickle(out,f"ext/b35_{PART}.pkl")
elif PART=="proxy":
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
    exec(src)
    res={}
    for kind in ["full","simple"]:
        res[kind+" + oil"]=run(kind)
    spike=np.zeros(len(spike),dtype=bool)
    for kind in ["full","simple"]:
        res[kind+" NO oil"]=run(kind)
    res["S&P 500"]=spx.fillna(0)
    pd.to_pickle(res,"ext/b35_proxy.pkl")
    E=[("1973","1974"),("1977","1981"),("1994","1994"),("2022","2022"),("1929","1999"),("2000","2026")]
    print(f"{'proxy (12m top-5)':22s}"+"".join(f"{a+'-'+b[2:]:>13s}" for a,b in E))
    for k,r in res.items():
        row=[]
        for a,b in E:
            x=r[a:b]; e=(1+x).cumprod(); y=len(x)/252; row.append(f"{e.iloc[-1]**(1/y)-1:+7.1%}/{(1-e/e.cummax()).max():3.0%}")
        print(f"{k:22s}"+"".join(f"{c:>13s}" for c in row),flush=True)
else:
    for part in ["margin","simple"]:
        R=pd.read_pickle(f"ext/b35_{part}.pkl")
        for k,r in R.items():
            y=(1+r).groupby(r.index.year).prod()-1
            def met(a,b):
                x=r[a:b]; e=(1+x).cumprod(); n=len(x)/252; return e.iloc[-1]**(1/n)-1,(1-e/e.cummax()).max()
            a=met("2002","2013"); b=met("2014","2026-11")
            print(f"{part:6s} {k:16s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  2008 {y[2008]:+.0%}  2022 {y[2022]:+.0%}  2021 {y[2021]:+.0%}  2023 {y[2023]:+.0%}")
