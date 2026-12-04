import sys, numpy as np, pandas as pd
mode=sys.argv[1]   # margin | simple
res={}
for lagged in [False,True]:
    src="crash_m_v7" if mode=="margin" else "crash_nm_v7"
    if lagged: src+="_lag"
    g={"SPREAD":0.03,"MAXTOT":1.0 if mode=="simple" else 99.0,"WFUN":None,"np":np}
    if mode=="margin": del g["MAXTOT"]
    exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py",src+".py"),g)
    exec(open("b21_common.py").read(),g)
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=g["setup"](g)
    if mode=="margin":
        g["WFUN"]=lambda h,live,top:(lambda w:(w.__setitem__(live,0.5/len(live)),w.__setitem__(top[:5],w[top[:5]]+0.1),w)[2])(np.zeros_like(h)); cap=2.5
    else:
        for c in liquid: g["D2"][c]=lx(c,2); g["emb2"][c]=2
        g["WFUN"]=g["simple"](5,0.10,0.25,iS,iQ); cap=2.0
    for k in ([1,2,5] if not lagged else [1]):
        t=g["tr4"](lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True,cost=0.001*k); nm=f"{mode} cost x{k}"+(" + 1-day-stale signals" if lagged else "")
        res[nm]=t; a=g["met"](t,"2002","2013"); b=g["met"](t,"2014","2026-11")
        print(f"{nm:44s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}",flush=True)
pd.to_pickle(res,f"ext/b25_{mode}.pkl")
