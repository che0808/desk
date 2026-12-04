SPREAD=0.03
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_m.py"))
import pandas as pd, numpy as np
D2o=D2.copy(); emb2o=dict(emb2); csv_s=pd.Series(csv,index=D2o.index)
def lx(c,L): return L*D2o[c]-(L-1)*(csv_s+0.004/252)-0.0095/252
allx=[c for c in D2o.columns if emb2o[c]==1 and "Bitcoin" not in c]
thin_kw=["TLT","EFA","EEM","Dual Momentum","Faber","60/40","Sector momentum top-3"]
liquid=[c for c in allx if not any(k in c for k in thin_kw)]
spyqqq=[c for c in liquid if c.startswith(("SPY","QQQ"))]; others=[c for c in liquid if c not in spyqqq]
three=[c for c in D.columns if emb[c]==3]
res={}
def run(nm,boost,lev_,cap):
    global D2,emb2
    D2=D2o.copy(); emb2=dict(emb2o)
    if boost:
        for c in others: D2[c]=lx(c,2); emb2[c]=2
        for c in spyqqq: D2[c]=lx(c,3); emb2[c]=3
        for c in three: D2[c]=D[c]; emb2[c]=3
    t=tr4(lev=lev_,effcap=cap,brk=(20,0.25),oil_now=True); res[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); cc=met(t,"2002","2026-11")
    print(f"{nm:34s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {cc[0]:5.1%}/DD{cc[1]:3.0%}",flush=True)
run("M0 margin core (current) 1.5/2.5",False,1.5,2.5)
for L in [1.25,1.5]:
    for cap in [2.5,3.0]:
        run(f"M+BOOST lev {L} cap {cap}",True,L,cap)
pd.to_pickle(res,"ext/b17_core.pkl")
