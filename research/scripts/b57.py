"""Batch 57: Version C with ALL liquid streams (incl. the top-5 picks) in 3x funds, caps 2.5 / 3.0, vs C (only SPY/QQQ legs 3x).
Usage (scratchpad): python3 b57.py"""
import numpy as np, pandas as pd
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
def WFUN(h,live,top):
    w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
print("other liquid streams:",len(others))
out={}
for nm,allx,cap in [("C: SPY/QQQ 3x, cap 2.5",False,2.5),("all liquid 3x, cap 2.5",True,2.5),("all liquid 3x, cap 3.0",True,3.0)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid:
        L=3 if (c in spyqqq or allx) else 2; D2[c]=lx(c,L); emb2[c]=L
    t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True); out[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11"); y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
    print(f"{nm:26s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {y.min():+.0%}",flush=True)
pd.to_pickle(out,"ext/b57_core.pkl")
