"""Batch 64: does Version C (3x legs) need a different circuit breaker? -25%/20d (current) vs -20%/20d, -30%/20d, -25%/10d, none.
Pre-registered: keep -25%/20d unless another is better in both halves. Usage (scratchpad): python3 b64.py"""
import numpy as np, pandas as pd
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
def WFUN(h,live,top):
    w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
D2=D2o.copy(); emb2=dict(emb2o)
for c in liquid:
    L=3 if c in spyqqq else 2; D2[c]=lx(c,L); emb2[c]=L
for nm,b in []+0*[("-25%/20d (current)",(20,0.25)),("-20%/20d",(20,0.20)),("-30%/20d",(20,0.30)),("-25%/10d",(10,0.25)),("no breaker",None)]:
    t=tr4(lev=1.5,effcap=2.5,brk=b,oil_now=True)
    a=met(t,"2002","2013"); bb=met(t,"2014","2026-11"); c=met(t,"2002","2026-11"); y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
    print(f"C core, breaker {nm:20s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {bb[0]:5.1%}/DD{bb[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {y.min():+.0%}",flush=True)
R={}
for nm,b in [("cur",(20,0.25)),("10d",(10,0.25)),("30",(20,0.30)),("none",None)]:
    t=tr4(lev=1.5,effcap=2.5,brk=b,oil_now=True); R[nm]=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
Y=pd.DataFrame(R); print((Y*100).round(1).loc[[y for y in Y.index if (Y.loc[y]-Y.loc[y,'cur']).abs().max()>0.01]])
