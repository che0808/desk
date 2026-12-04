SPREAD=0.03; MAXTOT=1.0
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm.py"))
import pandas as pd, numpy as np
D2o=D2.copy(); emb2o=dict(emb2)
csv_s=pd.Series(csv,index=D2o.index)
def to2x(c): return 2*D2o[c]-(csv_s+0.004/252)-0.0095/252
allx=[c for c in D2o.columns if emb2o[c]==1 and "Bitcoin" not in c]
thin_kw=["TLT","EFA","EEM","Dual Momentum","Faber","60/40","Sector momentum top-3"]   # 2x funds with spreads >= 25bp (UBT, UST, EFO, EET, sector 2x mix)
liquid=[c for c in allx if not any(k in c for k in thin_kw)]
print("converted (liquid 2x funds only):",liquid); print("kept 1x:",[c for c in allx if c not in liquid])
res={}
for nm,conv in [("all 1x -> 2x (batch 13)",allx),("liquid 2x only, thin stay 1x",liquid)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in conv: D2[c]=to2x(c); emb2[c]=2
    t=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True); res[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); cc=met(t,"2002","2026-11")
    print(f"{nm:32s}: 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {cc[0]:5.1%}/DD{cc[1]:3.0%}",flush=True)
pd.to_pickle(res,"ext/b14_core.pkl")
