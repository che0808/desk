SPREAD=0.03; MAXTOT=1.0
import numpy as np
WFUN=None
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm_v7.py"))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
for c in liquid: D2[c]=lx(c,2); emb2[c]=2
L7=[cols.index(c) for c in ["SPY 1x + 200d trend","QQQ 1x + 200d trend","GLD + 10-month trend","IWM + 10-month trend","VNQ + 10-month trend","XLK + 10-month trend","Sector mom+filter 2x"]]
def hybrid(h,live,top):
    w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25
    l7=[j for j in L7 if j in live]; w[l7]+=0.25/len(l7); return w
res={}
for nm,f in [("FULL (31 streams)",lambda h,live,top:(lambda w:(w.__setitem__(live,0.5/len(live)),w.__setitem__(top[:5],w[top[:5]]+0.1),w)[2])(np.zeros_like(h))),
             ("SIMPLE",simple(5,0.10,0.25,iS,iQ)),("HYBRID",hybrid)]:
    WFUN=f; t=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True); res[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"{nm:20s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
pd.to_pickle(res,"ext/b23.pkl")
