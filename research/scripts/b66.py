"""Batch 66: breaker window for Version A (margin core): -25%/20d (current) vs -25%/10d vs -30%/20d. Usage (scratchpad): python3 b66.py"""
import numpy as np, pandas as pd
SPREAD=0.03; WFUN=None; LB=252; SKIP=0
fn="crash_m_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
D2=D2o.copy(); emb2=dict(emb2o)
def WFUN(h,live,top):
    w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=0.1; return w
R={}
for nm,b in [("-25%/20d (current)",(20,0.25)),("-25%/10d",(10,0.25)),("-30%/20d",(20,0.30))]:
    t=tr4(lev=1.5,effcap=2.5,brk=b,oil_now=True); R[nm]=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
    a=met(t,"2002","2013"); bb=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"A core, breaker {nm:20s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {bb[0]:5.1%}/DD{bb[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
Y=pd.DataFrame(R); print((Y*100).round(1).loc[[y for y in Y.index if (Y.loc[y]-Y.iloc[:,0].loc[y]).abs().max()>0.01]])
