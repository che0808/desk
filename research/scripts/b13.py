SPREAD=0.03; MAXTOT=1.0
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm.py"))
import pandas as pd, numpy as np
D2o=D2.copy(); emb2o=dict(emb2)
def to2x(c):
    return 2*D2o[c]-(csv_s+0.004/252)-0.0095/252
csv_s=pd.Series(csv,index=D2o.index)
trend=[c for c in D2o.columns if emb2o[c]==1 and ("trend" in c or "Faber" in c or "Dual Momentum" in c or "Sector momentum" in c) and "Bitcoin" not in c]
allx=[c for c in D2o.columns if emb2o[c]==1 and "Bitcoin" not in c]
print("trend streams converted:",len(trend),"| all-1x converted:",len(allx))
res={}
for nm,conv in [("none (as batch 12)",[]),("trend/allocation streams -> 2x funds",trend),("all 1x streams -> 2x funds",allx)]:
    for cap in [2.0,2.5]:
        D2=D2o.copy(); emb2=dict(emb2o)
        for c in conv: D2[c]=to2x(c); emb2[c]=2
        t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True); res[(nm,cap)]=t
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); cc=met(t,"2002","2026-11")
        print(f"NO margin, {nm:38s} cap {cap}: 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {cc[0]:5.1%}/DD{cc[1]:3.0%}",flush=True)
pd.to_pickle(res,"ext/b13_core.pkl")
