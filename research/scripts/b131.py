"""Batch 131: does ~10% managed futures (taken from the core) soften Version C's no-oil crash enough to pay for itself?
Account 55/25/20 (calendar trades), core oil-on vs oil-off (b130). MF = batch 37 simulated long/short sleeve; also real DBMF from 2019-06
(sim before). MF share of the account: 0, 5.5% (10% of core), 11% (20% of core). Pre-registered: recommend more strongly for C only if
it cuts the oil-off worst drop by >=5 points AND costs <=1.5 pts/yr in the oil-on account 2015-26; stays optional either way."""
import json, urllib.request
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
ex,u=reserve(True); fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
R=pd.read_pickle("ext/b130_core.pkl"); MF=pd.read_pickle("ext/b131_mf.pkl")["MF (long/short)"].reindex(idx).fillna(0)
d=json.load(urllib.request.urlopen(urllib.request.Request("https://query1.finance.yahoo.com/v8/finance/chart/DBMF?range=10y&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=30))["chart"]["result"][0]
db=pd.Series(d["indicators"]["adjclose"][0]["adjclose"],index=pd.to_datetime(d["timestamp"],unit="s").normalize()).pct_change()
db=db.reindex(idx); MFr=db.where(db.notna()&(idx>=pd.Timestamp("2019-06-01")),MF-0.009/252).fillna(0)   # sim before DBMF, with ETF-like fee
for nm in R.columns:
    core=R[nm].reindex(idx).fillna(0)
    for ml,m in [("sim MF",MF-0.009/252),("real DBMF from 2019-06",MFr)]:
        for f in [0.0,0.10,0.20]:
            if f==0 and ml!="sim MF": continue
            rr,_=mixr([core,m,btc,res],[0.55*(1-f),0.55*f,0.25,0.20],"band5"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
            z=m2(rr,"2015","2026-11"); x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11")
            print(f"core {nm:8s} {('no MF' if f==0 else f'{f:.0%} of core in '+ml):34s} 2015-20 {x[0]:6.2%}  2021-26 {y[0]:6.2%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  2022 {cy[2022]:+.1%}",flush=True)
