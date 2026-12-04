"""Batch 63: accuracy check of the simulated leveraged funds (L*r - (L-1)*(T-bill+0.4%) - 0.95%/yr) vs the real SSO/QLD/UPRO/TQQQ.
Usage (scratchpad): python3 b63.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd
for base,fund,L in [("SPY","SSO",2),("QQQ","QLD",2),("SPY","UPRO",3),("QQQ","TQQQ",3)]:
    b=F[base]["adj"].pct_change(); f=F[fund]["adj"].pct_change()
    d=pd.concat([b,f],axis=1,keys=["b","f"]).dropna(); d=d[d.index>=d.index[0]+pd.Timedelta(days=30)]
    c=cash.reindex(d.index).ffill().fillna(0)
    syn=L*d.b-(L-1)*(c+0.004/252)-0.0095/252
    for a,z in [(str(d.index[0].year),"2026-11"),("2015","2026-11"),("2021","2026-11")]:
        x=syn[a:z]; y=d.f[a:z]; yrs=len(x)/252
        cs=(1+x).prod()**(1/yrs)-1; cr=(1+y).prod()**(1/yrs)-1
        print(f"{fund:4s} {a}-{z[:4]}: simulated {cs:+6.1%}/yr  real {cr:+6.1%}/yr  gap {cr-cs:+.2%}/yr  daily tracking corr {np.corrcoef(x,y)[0,1]:.4f}")
