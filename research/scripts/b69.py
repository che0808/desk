"""Batch 69: Version A (margin) at different borrow spreads over T-bills: 0.5% (box spreads), 1.5% (low-cost broker), 3% (assumed), 6%.
Usage (scratchpad): python3 b69.py"""
import numpy as np, pandas as pd
WFUN=None; LB=252; SKIP=0
fn="crash_m_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
D2=D2o.copy(); emb2=dict(emb2o)
def WFUN(h,live,top):
    w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=0.1; return w
out={}
for sp in (0.005,0.015,0.03,0.06):
    SPREAD=sp; t=tr4(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True); out[sp]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"A core, borrow T-bill+{sp:.1%}  02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
pd.to_pickle(out,"ext/b69_A.pkl")
