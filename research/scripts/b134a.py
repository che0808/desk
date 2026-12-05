"""Batch 134 part 1: backtest top-5 picks (no-margin B/C core setup as in b108) at each rebalance day, offsets 0/-5/-10/-15."""
import numpy as np, pandas as pd, pickle
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
res={}
for vn,boost in [("B",False),("C",True)]:
    D2=D2o.copy()
    for c in liquid:
        L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L)
    V=D2.values; av=~np.isnan(V)
    for o in (0,-5,-10,-15):
        for i0 in me:
            i=min(n-2,max(261,i0+o))
            live=[j for j in range(V.shape[1]) if av[i-LB:i,j].all()]
            m=np.prod(1+V[i-LB:i,live],axis=0)-1; top=[cols[live[j]] for j in np.argsort(-m)[:5]]
            res[(vn,o,dates[i0])]=(dates[i],top)
pickle.dump(res,open("ext/b134_picks.pkl","wb")); print(len(res), "pick sets; columns:", len(cols)); print(cols[:5])
