"""Batch 96: Fama-French 49-industry momentum (top-5 by 12-month return, equal weight, re-picked monthly) as (a) an extra 2x+trend stream
in the SIMPLE proxy pool, (b) a replacement for the Nasdaq/QQQ leg. Proxy 1929-2026. Pre-registered: better in all five eras without a
deeper drop. Usage (from research/): python3 scripts/b96.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
src=src.replace("Pdf = pd.DataFrame(pool)","Pdf = pd.DataFrame(pool)\nif ADD: Pdf['IND49 momentum top-5'] = im_stream")
pre=src.split("Pdf = pd.DataFrame(pool)")[0]
exec(pre)
ind=pd.read_pickle("ext/49_Industry_Portfolios_daily.pkl").reindex(idx)
Pm=(1+ind.fillna(0)).cumprod().where(ind.notna().cumsum()>0).resample("ME").last()
mom=(Pm/Pm.shift(12)-1)
picks=mom.apply(lambda r:list(r.dropna().nlargest(5).index) if r.notna().sum()>=20 else [],axis=1)
mo=idx.to_period("M").to_timestamp("M"); prev={m:p for m,p in zip(picks.index,picks.values)}
months=sorted(set(mo)); pm={m:prev.get(months[k-1],[]) if k>0 else [] for k,m in enumerate(months)}
im=pd.Series([ind.loc[d,pm[m]].mean() if pm[m] else np.nan for d,m in zip(idx,mo)],index=idx)
im_stream=trend_stream(im)
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
def m_(r): e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
print(f"{'':34s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
print(f"{'IND49 momentum top-5, 1x':34s}"+"".join(f"{m_(im[a:b].fillna(0))[0]:9.1%}/DD{m_(im[a:b].fillna(0))[1]:3.0%} " for a,b in E))
print(f"{'  as 2x + trend stream':34s}"+"".join(f"{m_(im_stream[a:b].fillna(0))[0]:9.1%}/DD{m_(im_stream[a:b].fillna(0))[1]:3.0%} " for a,b in E))
for nm,ADD,repl in [("SIMPLE proxy (current)",False,False),("(a) + IND49 momentum in pool",True,False),("(b) IND49 momentum replaces QQQ leg",False,True)]:
    exec(src)
    if repl: legQ=im_stream.fillna(rf)
    r=run("simple"); print(f"{nm:34s}"+"".join(f"{met(r[a:b])[0]:9.1%}/DD{met(r[a:b])[1]:3.0%} " for a,b in E),flush=True)
