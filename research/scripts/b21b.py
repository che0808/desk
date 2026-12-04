SPREAD=0.03
import numpy as np
WFUN=None
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_m_v7.py"))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
res={}
for nm,f in [("MARGIN base",lambda h,live,top: (lambda w:(w.__setitem__(live,0.5/len(live)),w.__setitem__(top[:5],w[top[:5]]+0.1),w)[2])(np.zeros_like(h))),("MARGIN SIMPLE",simple(5,0.10,0.25,iS,iQ))]:
    WFUN=f; t=tr4(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True); res[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"{nm:44s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
pd.to_pickle(res,"ext/b21b.pkl")
