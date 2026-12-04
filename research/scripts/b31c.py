"""Batch 31c: start-date test with 2008 included: core alone 2002-2026 (BTC with no edge, safeguard on -> no BTC)."""
import pandas as pd, numpy as np
A=pd.read_pickle("ext/b21a.pkl"); core=A["SIMPLE k5 10%/25% (adopted)"]
R=pd.read_pickle("ext/b12_core.pkl"); cm=R[(9.9,1.5,2.5)]
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=ff["RF"].reindex(core.index).ffill().fillna(0)
mk=(ff["Mkt-RF"]+ff["RF"]).reindex(core.index).fillna(0)
print("core", core.index[0].date(), core.index[-1].date(), "| margin core", cm.index[0].date())
def mixc(c,wc):  # core share wc, rest T-bills (dip reserve idle as T-bills: conservative)
    m=(1+c["2002":"2026-11"]).resample("ME").prod()-1; t=(1+rf["2002":"2026-11"]).resample("ME").prod()-1
    return wc*m+(1-wc)*t
def roll(m,yrs):
    e=(1+m).cumprod(); k=12*yrs; return ((e.shift(-k)/e)**(1/yrs)-1).dropna()
mkm=(1+mk["2002":"2026-11"]).resample("ME").prod()-1
print(f"{'version (2002-2026 starts)':46s}{'yrs':>4s}{'worst':>8s}{'10th pct':>10s}{'median':>8s}{'% losing':>10s}{'% >=20%/yr':>12s}")
for nm,m in [("B-like: 85% SIMPLE core / 15% T-bills",mixc(core,0.85)),("A-like: 100% margin core",mixc(cm.reindex(core.index).fillna(0),1.0)),("US stock market (Fama-French)",mkm)]:
    for y in [1,3,5]:
        x=roll(m,y); print(f"{nm:46s}{y:4d}{x.min():8.0%}{x.quantile(.1):10.0%}{x.median():8.0%}{(x<0).mean():10.0%}{(x>=0.2).mean():12.0%}")
    x=roll(m,1); print("   worst 1-yr starts:", ", ".join(f"{d:%Y-%m} {v:+.0%}" for d,v in x.nsmallest(3).items()))
