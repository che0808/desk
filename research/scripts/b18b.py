SPREAD=0.03
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_m.py"))
import pandas as pd, numpy as np
Cc=pd.read_csv("data/long_close_fixed.csv",index_col=0,parse_dates=True)["SPY"]
gm=Cc.resample("ME").last(); below=(gm<gm.rolling(10).mean())          # known at month end m
spm_alt=(spm.reindex(below.index).fillna(False)&below)
spd_orig=spd.copy(); spd_alt=spm_alt.reindex(D.index,method="ffill").fillna(False).values
rows=[]
for nm,s in [("oil filter (current)",spd_orig),("oil AND SPY below 10-mo avg",spd_alt),("no oil filter",np.zeros_like(spd_orig))]:
    spd=s
    t=tr4(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"margin core, {nm:28s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  months out {s.mean():.0%}",flush=True)
