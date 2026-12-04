"""Batch 35b: pre-registered rate-rise filter on the pre-2000 proxy core (12m top-5): cash when the 1-year Treasury yield (FRED GS1,
monthly, known with a 1-month lag) is more than 1.5 points above a year earlier. Alone and combined with the oil filter."""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
gs=pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=GS1",index_col=0,parse_dates=True).iloc[:,0],errors="coerce")
gs=gs.resample("ME").last()
rr=((gs-gs.shift(12))>1.5).shift(1)          # month-end t known by t+1 (1-month lag), applies to the next month
rate=rr.shift(1).reindex(idx,method="ffill").fillna(False).values.astype(bool)
oil=spike.copy()
print(f"rate filter on {rate[idx>='1954'].mean():.0%} of days since 1954; oil {oil[idx>='1954'].mean():.0%}")
res={}
for nm,arr in [("oil only (current)",oil),("NO filter",np.zeros(len(oil),bool)),("rate only",rate),("oil OR rate",oil|rate)]:
    spike=arr
    for kind in ["full","simple"]: res[(kind,nm)]=run(kind)
E=[("1954","1976"),("1977","1999"),("2000","2013"),("2014","2026")]
print(f"{'core, filter':30s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for (kind,nm),r in res.items():
    row=[]
    for a,b in E:
        x=r[a:b]; e=(1+x).cumprod(); y=len(x)/252; row.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
    print(f"{kind+', '+nm:30s}"+"".join(f"{c:>15s}" for c in row),flush=True)
