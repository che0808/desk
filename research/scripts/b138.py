"""Batch 138: weight the top-5 by inverse volatility (sum still 50%) instead of 10% each. Real B/C cores 2002-26.
Pre-registered: adopt only if B AND C improve in 2002-13 and 2014-26 with worst drop no more than 1 pt deeper, AND the long proxy improves."""
import numpy as np, pandas as pd
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
def M12(V,i,live): return np.prod(1+V[i-252:i,live],axis=0)-1
MFUN=M12
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("m=np.prod(1+V[i-63:i,live],axis=0)-1","m=MFUN(V,i,live)").replace("av[i-63:i,j]","av[i-LB:i,j]").replace("w=WFUN(h,live,top)","w=WFUN(h,live,top,V,i)")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
MODE=("eq",0)
def WFUN(h,live,top,V,i):
    w=np.zeros_like(h); t5=np.array(top[:5])
    if MODE[0]=="eq": w[t5]=0.1
    else:
        s=np.std(V[i-MODE[1]:i,t5],axis=0)+1e-6; x=(1/s); x=x/x.sum()*0.5; x=np.minimum(x,0.2); x=x/x.sum()*0.5; w[t5]=x
    w[iS]+=0.25; w[iQ]+=0.25; return w
for vn,boost,cap in [("B",False,2.0),("C",True,2.5)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid:
        L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L); emb2[c]=L
    for nm,md in [("equal 10% (current)",("eq",0)),("inverse vol 63d",("iv",63)),("inverse vol 252d",("iv",252))]:
        MODE=md; t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11"); y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
        print(f"{vn}: {nm:22s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {y.min():+.0%}",flush=True)
