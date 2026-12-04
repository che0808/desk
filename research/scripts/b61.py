"""Batch 61: leveraged low-volatility (betting-against-beta style) stream. Low-vol portfolio = each month the 10 of the FF 49 industries with
the lowest trailing 1-year daily volatility, equal weight. Tested 1x/2x with a 200-day trend filter in the SIMPLE proxy:
(a) as an extra pool stream, (b) replacing the QQQ leg. Run from research/: python3 scripts/b61.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
I49=pd.read_pickle("ext/49_Industry_Portfolios_daily.pkl").reindex(idx)
I49=I49.where(I49>-0.99)   # FF uses -99.99 for missing (already scaled)
vol=I49.rolling(252,min_periods=200).std()
me=idx.to_series().groupby(idx.to_period("M")).transform("max")==idx.to_series()
W=pd.DataFrame(np.nan,index=idx,columns=I49.columns)
for t in idx[me.values]:
    v=vol.loc[t].dropna()
    if len(v)>=20: W.loc[t]=0.0; W.loc[t,v.nsmallest(10).index]=0.1
W=W.ffill().shift(1)
lowvol=(W*I49.fillna(0)).sum(axis=1).where(W.sum(axis=1)>0)
print(f"low-vol portfolio from {lowvol.first_valid_index().date()}")
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1929","2026")]
print(f"{'stand-alone':36s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for nm,x in [("market 1x",mkt.reindex(idx)),("low-vol 1x",lowvol),("market 2x + trend",trend_stream(mkt.reindex(idx))),("low-vol 2x + trend",trend_stream(lowvol))]:
    print(f"{nm:36s}"+"".join(f"{met(x[a:b].fillna(0))[0]:6.1%}/DD{met(x[a:b].fillna(0))[1]:3.0%}" .rjust(15) for a,b in E),flush=True)
lv2=trend_stream(lowvol)
legS0,legQ0,Pdf0=legS,legQ,Pdf.copy()
print(f"\n{'SIMPLE proxy (oil on)':36s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for nm in ["current","(a) + low-vol 2x stream in pool","(b) low-vol 2x trend replaces QQQ leg"]:
    Pdf=Pdf0.copy(); legS,legQ=legS0,legQ0
    if nm.startswith("(a)"): Pdf["LowVol 2x trend"]=lv2
    if nm.startswith("(b)"): legQ=lv2.fillna(legS0)
    r=run("simple")
    print(f"{nm:36s}"+"".join(f"{met(r[a:b])[0]:6.1%}/DD{met(r[a:b])[1]:3.0%}".rjust(15) for a,b in E),flush=True)
