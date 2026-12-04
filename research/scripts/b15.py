SPREAD=0.03; MAXTOT=1.0
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm.py"))
import pandas as pd, numpy as np
D2o=D2.copy(); emb2o=dict(emb2); csv_s=pd.Series(csv,index=D2o.index)
def lx(c,L,src): return L*src[c]-(L-1)*(csv_s+0.004/252)-0.0095/252
allx=[c for c in D2o.columns if emb2o[c]==1 and "Bitcoin" not in c]
thin_kw=["TLT","EFA","EEM","Dual Momentum","Faber","60/40","Sector momentum top-3"]
liquid=[c for c in allx if not any(k in c for k in thin_kw)]
spyqqq=[c for c in liquid if c.startswith(("SPY","QQQ"))]
three=[c for c in D.columns if emb[c]==3]
print("SPY/QQQ 1x streams:",spyqqq); print("3x streams:",three)
res={}
def run(nm,conv2,conv3,keep3,cap,brk=(20,0.25)):
    global D2,emb2
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in conv2: D2[c]=lx(c,2,D2o); emb2[c]=2
    for c in conv3: D2[c]=lx(c,3,D2o); emb2[c]=3
    if keep3:
        for c in three: D2[c]=D[c]; emb2[c]=3
    t=tr4(lev=1.5,effcap=cap,brk=brk,oil_now=True); res[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); cc=met(t,"2002","2026-11")
    yr=(1+t["2002":"2026-11"]).groupby(t["2002":"2026-11"].index.year).prod()-1
    print(f"{nm:52s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {cc[0]:5.1%}/DD{cc[1]:3.0%} worst yr {yr.min():+.0%}",flush=True)
run("A. baseline: liquid 2x (batch 14)",liquid,[],False,2.0)
others=[c for c in liquid if c not in spyqqq]
for cap in [2.0,2.5,3.0]:
    run(f"B. SPY/QQQ streams 3x + 3x streams kept 3x, cap {cap}",others,spyqqq,True,cap)
run("C. only 3x streams kept 3x (UPRO/TQQQ), cap 2.5",liquid,[],True,2.5)
run("D. B cap 2.5 with breaker -20%/20d",others,spyqqq,True,2.5,(20,0.20))
pd.to_pickle(res,"ext/b15_core.pkl")
