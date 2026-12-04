"""Batch 38: validate the batch-37 managed-futures sleeve against real ETFs (DBMF from 2019-05, KMLM from 2020-12, CTA from 2022-03)."""
import json, urllib.request, numpy as np, pandas as pd
_s=open("scripts/b37.py").read(); exec(_s.split("def met(")[0]); exec("def mixm"+_s.split("def mixm")[1].split("for part in")[0])
def yb(sym):
    d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=10y&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=30))["chart"]["result"][0]
    adj=d["indicators"].get("adjclose",[{}])[0].get("adjclose") or d["indicators"]["quote"][0]["close"]
    return pd.Series(adj,index=pd.to_datetime(d["timestamp"],unit="s").normalize()).dropna()
sim=SL["MF (long/short)"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
print(f"{'':10s}{'period':>24s}{'real ETF':>16s}{'my sim':>16s}{'corr daily':>11s}{'corr monthly':>13s}{'ETF 2022':>9s}{'sim 2022':>9s}")
for s in ["DBMF","KMLM","CTA"]:
    p=yb(s); r=p.pct_change().dropna(); x=pd.concat([r,sim.reindex(r.index)],axis=1).dropna(); x.columns=["etf","sim"]
    x=x[:"2026-11"]; a=met(x.etf); b=met(x.sim)
    m=(1+x).resample("ME").prod()-1
    y=(1+x).groupby(x.index.year).prod()-1
    print(f"{s:10s}{str(x.index[0].date())+'..'+str(x.index[-1].date()):>24s}{a[0]:9.1%}/DD{a[1]:3.0%}{b[0]:9.1%}/DD{b[1]:3.0%}{x.etf.corr(x.sim):11.2f}{m.etf.corr(m.sim):13.2f}{y.etf.get(2022,np.nan):+9.0%}{y.sim.get(2022,np.nan):+9.0%}")
    print("   by year ETF:", " ".join(f"{k}:{v:+.0%}" for k,v in y.etf.items()), "| sim:", " ".join(f"{k}:{v:+.0%}" for k,v in y.sim.items()))
print("\n=== cores + 10% real DBMF vs + 10% sim, 2019-06..2026-11 ===")
db=yb("DBMF").pct_change()
for part in ["margin","simple"]:
    Rc=pd.read_pickle(f"ext/b35_{part}.pkl")
    for key in ["with oil filter","NO oil filter"]:
        c=Rc[key]
        for nm,s in [("none",None),("10% DBMF",db.reindex(C.index).fillna(0)),("10% sim MF",sim)]:
            r=c.reindex(C.index).fillna(0) if s is None else mixm(c,s,0.1)
            x=r["2019-06":"2026-11"]; a=met(x); y=(1+x).groupby(x.index.year).prod()-1
            print(f"{part:6s} {key:16s} {nm:12s} {a[0]:6.1%}/DD{a[1]:3.0%}  2022 {y[2022]:+.0%}  2020 {y[2020]:+.0%}")
