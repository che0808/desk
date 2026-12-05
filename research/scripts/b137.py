"""Batch 137: top-5 ranking by a lookback ensemble (average rank of 6-, 9-, 12-month returns) vs 12 months alone. Real B/C cores 2002-26.
Pre-registered: adopt only if B AND C improve in 2002-13 and 2014-26 with worst drop no more than 1 pt deeper, AND the long proxy
(scripts/b137p.py) improves 1929-2026 and in >=4 of 5 eras."""
import numpy as np, pandas as pd
from scipy.stats import rankdata
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
def M12(V,i,live): return np.prod(1+V[i-252:i,live],axis=0)-1
def MENS(V,i,live):
    rk=[rankdata(np.prod(1+V[i-L:i,live],axis=0)) for L in (126,189,252)]; return np.mean(rk,axis=0)
MFUN=M12
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("m=np.prod(1+V[i-63:i,live],axis=0)-1","m=MFUN(V,i,live)").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
def WFUN(h,live,top):
    w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
for vn,boost,cap in [("B",False,2.0),("C",True,2.5)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid:
        L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L); emb2[c]=L
    for nm,f in [("12-month (current)",M12),("ensemble 6/9/12 avg rank",MENS)]:
        MFUN=f; t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11"); y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
        print(f"{vn}: {nm:26s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {y.min():+.0%}",flush=True)
