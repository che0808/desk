"""Batch 95: market breadth (share of the 49 Fama-French industries above their own 10-month average) as a filter or scaler
for the leveraged trend leg. US total market 3x and 2x, 1930-2026 (signals at month end, used the next month).
Pre-registered: adopt only if better (return, without a deeper drop) in all five eras 1930-49, 1950-69, 1970-89, 1990-2009, 2010-26.
No foreign breadth data, so a pass would still need a second check. Usage (from research/): python3 scripts/b95.py"""
import numpy as np, pandas as pd
exec(open("scripts/b90.py").read().split("g=pd.read_pickle")[0].split('"""',2)[2])
ind=pd.read_pickle("ext/49_Industry_Portfolios_daily.pkl")
P=(1+ind.fillna(0)).cumprod().where(ind.notna().cumsum()>0)
Pm=P.resample("ME").last(); up=(Pm>Pm.rolling(10).mean()).astype(float).where(Pm.rolling(10).mean().notna())
br=(up.sum(axis=1)/up.notna().sum(axis=1).replace(0,np.nan)).shift(1)            # month-end breadth, used next month
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]["1927":]; g=g[g.index.dayofweek<5]
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=(ff["Mkt-RF"]+ff["RF"]).reindex(g.index).fillna(0); rf=ff["RF"].reindex(g.index).ffill().fillna(0)
b=br.reindex(g.index.to_period("M").to_timestamp("M")).values; b=pd.Series(b,index=g.index).fillna(0.5)
t=sig(g,0)                                                    # current daily 200-day switch (lagged)
eras=[("1930","1949"),("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]
def runL(r,c,expo,fee=0.0095,cost=0.001):
    f=expo*r-(expo-1).clip(lower=0)*(c+0.004/252)-fee/252*(expo>0)
    return f+(1-expo).clip(lower=0)*c-expo.diff().abs().fillna(0)*cost/3
for L in (3,2):
    V={"current: 200-day":t*L,"200-day AND breadth >= 40%":t*(b>=0.4)*L,"200-day AND breadth >= 50%":t*(b>=0.5)*L,
       "200-day OR breadth >= 60%":((t>0)|(b>=0.6)).astype(float)*L,"200-day, size x min(1, breadth/0.6)":t*np.minimum(1,b/0.6)*L,"breadth >= 50% alone":(b>=0.5).astype(float)*L}
    print(f"US total market, {L}x:")
    for nm,e in V.items():
        x=runL(mk,rf,e); print(f"  {nm:38s} "+"  ".join(f"{a}-{z[2:]} {met(x[a:z])[0]:5.1%}/DD{met(x[a:z])[1]:3.0%}" for a,z in eras))
print(f"breadth now (latest month): {br.dropna().iloc[-1]:.0%}")
