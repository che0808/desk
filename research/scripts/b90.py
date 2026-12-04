"""Batch 90: a band around the 200-day average for the trend legs (in when price > MA*(1+b), out when price < MA*(1-b)), b = 0/1/2/3%.
US: 2x and 3x total market (Fama-French) traded on the S&P's 200-day signal, 1950-2026 by era. Abroad: 14 indices at 2x (b40 method).
Pre-registered: adopt a band only if it beats b=0 in every US era and in most foreign markets in both 1990-2009 and 2010-26.
Usage (from research/): python3 scripts/b90.py"""
import numpy as np, pandas as pd
def sig(p,b):
    ma=p.rolling(200).mean().values; pv=p.values; s=np.zeros(len(p)); on=False
    for i in range(len(p)):
        if np.isnan(ma[i]): s[i]=0; continue
        if on and pv[i]<ma[i]*(1-b): on=False
        elif not on and pv[i]>ma[i]*(1+b): on=True
        s[i]=on
    return pd.Series(s,index=p.index).shift(1).fillna(0)
def run(r,c,pos,L,fee=0.0095,cost=0.001):
    f=L*r-(L-1)*(c+0.004/252)-fee/252
    return pos*f+(1-pos)*c-pos.diff().abs().fillna(0)*cost
def met(x):
    q=(1+x).cumprod(); return (q.iloc[-1]**(252/len(x))-1,(1-q/q.cummax()).max())
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]["1945":]; g=g[g.index.dayofweek<5]
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=(ff["Mkt-RF"]+ff["RF"]).reindex(g.index).fillna(0); rf=ff["RF"].reindex(g.index).ffill().fillna(0)
eras=[("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]
for L in (2,3):
    print(f"US total market {L}x with the S&P 200-day signal:")
    for b in (0,0.01,0.02,0.03):
        pos=sig(g,b); x=run(mk,rf,pos,L); sw=(pos.diff().abs()>0).sum()/((g.index[-1]-g.index[0]).days/365.25)
        print(f"  band {b:.0%}: "+"  ".join(f"{a}-{z} {met(x[a:z])[0]:5.1%}/DD{met(x[a:z])[1]:3.0%}" for a,z in eras)+f"  switches/yr {sw:.1f}")
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
out={b:{e:[] for e in ("1990","2010")} for b in (0.01,0.02,0.03)}
for s in IDX:
    p=pd.read_pickle(f"ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]; r=p.pct_change(); r=r.where(r.abs()<0.25,0).fillna(0)+0.025/252
    c=ff["RF"].reindex(p.index).ffill().fillna(0.0001)
    base=run(r,c,sig(p,0),2)
    for b in out:
        x=run(r,c,sig(p,b),2)
        for a,z in [("1990","2009"),("2010","2026")]:
            if len(base[a:z])<1000: continue
            out[b][a].append(met(x[a:z])[0]-met(base[a:z])[0])
print("Abroad (2x, 200-day): band minus no band, CAGR points")
for b in out:
    print(f"  band {b:.0%}: "+"  ".join(f"{a}+: better in {sum(v>0 for v in out[b][a])} of {len(out[b][a])}, median {np.median(out[b][a])*100:+.1f}" for a in out[b]))
