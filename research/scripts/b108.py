"""Batch 108: concentration check on the core. The top-5 picks (by 12-month return) can include the SPY/QQQ 200-day trend streams that
already hold 25% each, or other SPY/QQQ-based streams. Variant: skip SPY/QQQ-based streams when picking the top 5 (take the next ones).
Pre-registered: adopt only if better in both 2002-13 and 2014-26 for B AND C cores, with no deeper drawdown, then a pre-2000 check is
needed before any change. Usage (scratchpad): python3 b108.py"""
import numpy as np, pandas as pd
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
SQ=set(cols.index(c) for c in cols if c.startswith(("SPY","QQQ")))
print("SPY/QQQ-based streams in pool:",[c for c in cols if c.startswith(("SPY","QQQ"))])
cnt={"n":0,"sq":0,"legs":0}
def cur(h,live,top):
    t=list(top[:5]); cnt["n"]+=1; cnt["sq"]+=any(x in SQ for x in t); cnt["legs"]+=any(x in (iS,iQ) for x in t)
    w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
def nolegs(h,live,top):
    t=[x for x in top if x not in (iS,iQ)][:5]; w=np.zeros_like(h); w[t]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
def nosq(h,live,top):
    t=[x for x in top if x not in SQ][:5]; w=np.zeros_like(h); w[t]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
for vn,boost,cap in [("B",False,2.0),("C",True,2.5)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid:
        L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L); emb2[c]=L
    for nm,f in [("current",cur),("skip the two trend legs",nolegs),("skip all SPY/QQQ streams",nosq)]:
        WFUN=f; cnt.update(n=0,sq=0,legs=0); t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11"); y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
        ex=f" (top-5 held a SPY/QQQ stream {cnt['sq']/max(cnt['n'],1):.0%} of picks, a trend leg {cnt['legs']/max(cnt['n'],1):.0%})" if nm=="current" else ""
        print(f"{vn}: {nm:26s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {y.min():+.0%}{ex}",flush=True)
