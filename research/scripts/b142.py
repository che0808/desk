"""Batch 142 (new direction): monthly tail-hedge puts on the real C core 2002-26 (oil filter on and off).
Each month-end buy 1-month S&P puts (5% or 10% OTM), notional = core's trailing 63-day beta to the S&P (0 if the core is in cash).
Priced with Black-Scholes at implied vol = VIX + skew (5 pts for 5% OTM, 8 pts for 10% OTM) plus 5% of premium for the spread;
settled at the next month-end. Pre-registered: only of interest if the hedged core at the SAME return has a clearly smaller worst
drop (>=5 pts) or, re-levered to the same worst drop, earns more."""
import numpy as np, pandas as pd
from scipy.stats import norm
C=pd.read_pickle("ext/b130_core.pkl"); C.index=pd.to_datetime(C.index).astype("datetime64[ns]")
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]; g.index=pd.to_datetime(g.index).astype("datetime64[ns]")
v=pd.read_csv("ext/fred_VIXCLS.csv",index_col=0,parse_dates=True).iloc[:,0]; v=pd.to_numeric(v,errors="coerce").ffill()/100
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=F["RF"]
ix=C["2002":"2026-11"].index; S=g.reindex(ix).ffill(); V=v.reindex(ix).ffill(); R=rf.reindex(ix).fillna(0)
sr=S.pct_change().fillna(0)
me=[i for i in range(len(ix)-1) if ix[i+1].month!=ix[i].month]
def bsput(S0,K,T,sig,r): d1=(np.log(S0/K)+(r+sig**2/2)*T)/(sig*np.sqrt(T)); d2=d1-sig*np.sqrt(T); return K*np.exp(-r*T)*norm.cdf(-d2)-S0*norm.cdf(-d1)
def met(r): e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
for col in C.columns:
    c=C[col].reindex(ix).fillna(0)
    print(f"--- C core, {col}: unhedged {met(c)[0]:.1%}/DD{met(c)[1]:.0%}")
    for otm,sk in [(0.05,0.05),(0.10,0.08)]:
        h=c.values.copy(); cost=0; pay=0
        for a,b in zip(me[:-1],me[1:]):
            x=c.iloc[a-62:a+1].values; y=sr.iloc[a-62:a+1].values
            beta=max(0.0,np.cov(x,y)[0,1]/np.var(y)) if np.abs(x).sum()>0 else 0.0
            if c.iloc[a-4:a+1].abs().sum()<1e-6: beta=0.0
            if beta==0: continue
            S0=S.iloc[a]; K=S0*(1-otm); T=(b-a)/252; p=bsput(S0,K,T,V.iloc[a]+sk,R.iloc[a]*252)/S0*1.05
            po=max(K-S.iloc[b],0)/S0; h[b]+=beta*(po-p); cost+=beta*p; pay+=beta*po
        hs=pd.Series(h,index=ix); m=met(hs); yrs=len(ix)/252
        # re-lever the hedged core to the unhedged worst drop (simple scaling of daily returns)
        k=1.0
        for kk in np.arange(1.0,2.01,0.05):
            if met(hs*kk)[1]<=met(c)[1]: k=kk
        print(f"  puts {otm:.0%} OTM: {m[0]:.1%}/DD{m[1]:.0%}  premium {cost/yrs:.1%}/yr, payoff {pay/yrs:.1%}/yr | re-levered x{k:.2f} to same drop: {met(hs*k)[0]:.1%}/DD{met(hs*k)[1]:.0%}")
