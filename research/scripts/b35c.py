"""Batch 35c: does the oil filter beat random timing ON THE CORE (pre-2000 proxy, full core, 12m top-5)? Same spells, shifted in time."""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
oil=spike.copy(); m0=idx>=pd.Timestamp("1950-01-01")
def mt(r,a,b):
    x=r[a:b]; e=(1+x).cumprod(); y=len(x)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
real=run("full"); R={p:mt(real,*p) for p in [("1950","1999"),("2000","2026"),("1950","2026")]}
rng=np.random.default_rng(7); N=[]
seg=oil[m0]
for k in range(40):
    sh=int(rng.integers(500,len(seg)-500)); arr=oil.copy(); arr[m0]=np.roll(seg,sh); spike=arr; r=run("full")
    N.append([mt(r,*p) for p in R])
N=np.array(N)  # (k, period, [cagr,dd])
for j,p in enumerate(R):
    print(f"{p[0]}-{p[1]}: real {R[p][0]:.1%}/DD{R[p][1]:.0%} | nulls median {np.median(N[:,j,0]):.1%}/DD{np.median(N[:,j,1]):.0%} | real beats {np.mean(N[:,j,0]<R[p][0]):.0%} on return, {np.mean(N[:,j,1]>R[p][1]):.0%} on DD, {np.mean(N[:,j,0]/N[:,j,1]<R[p][0]/R[p][1]):.0%} on return/DD",flush=True)
