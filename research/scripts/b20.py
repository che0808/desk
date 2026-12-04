SPREAD=0.03; MAXTOT=1.0
import numpy as np
def WFUN(h,live,top):
    w=np.zeros_like(h); w[live]=0.5/len(live); w[top]+=0.1; return w
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm_v.py"))
import pandas as pd
D2o=D2.copy(); emb2o=dict(emb2); csv_s=pd.Series(csv,index=D2o.index)
def lx(c,L): return L*D2o[c]-(L-1)*(csv_s+0.004/252)-0.0095/252
allx=[c for c in D2o.columns if emb2o[c]==1 and "Bitcoin" not in c]
thin_kw=["TLT","EFA","EEM","Dual Momentum","Faber","60/40","Sector momentum top-3"]
liquid=[c for c in allx if not any(k in c for k in thin_kw)]
for c in liquid: D2[c]=lx(c,2); emb2[c]=2
iS=cols.index("SPY 1x + 200d trend"); iQ=cols.index("QQQ 1x + 200d trend")
def w_base(h,live,top):
    w=np.zeros_like(h); w[live]=0.5/len(live); w[top]+=0.1; return w
def w_min1(h,live,top):          # (a) drop positions < 1% of account (core = 60% of account -> < 1/60 of core), re-spread pro rata
    w=w_base(h,live,top); w[w<1/60]=0; return w/w.sum()
def w_top5trend(h,live,top):     # (b) top-5 half + SPY/QQQ 200d trend
    w=np.zeros_like(h); w[top]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
def w_top5(h,live,top):          # (b') top-5 only
    w=np.zeros_like(h); w[top]=0.2; return w
res={}
for nm,f in [("base (all 31 streams)",w_base),("(a) drop <1% of account",w_min1),("(b) top-5 + SPY/QQQ 200d trend",w_top5trend),("(b') top-5 only",w_top5)]:
    WFUN=f; t=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True); res[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"{nm:34s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
pd.to_pickle(res,"ext/b20_core.pkl")
