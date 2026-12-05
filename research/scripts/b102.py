"""Batch 102: robustness of dip rule A's entry threshold (RSI(2) below 5 / 10 / 15 / 20, above the 200-day; exit close > 5-day average).
Not a tweak: checks whether the edge is a smooth effect or a knife-edge at 10. US S&P by era and 14 foreign indices.
Usage (from research/): python3 scripts/b102.py"""
import numpy as np, pandas as pd
exec(open("scripts/b100.py").read().split("def ruleA")[0].split('"""',2)[2])
def ruleT(p,T):
    ent=((rsi2(p)<T)&(p>p.rolling(200).mean())).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and pv[i]>ma5[i]: inp=False
        elif not inp and ent[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index).shift(1).fillna(0)
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=ff["RF"]
TS=(5,10,15,20)
def sc(p,a,b,T):
    r=p.pct_change().fillna(0); c=rf.reindex(p.index).ffill().fillna(0); pos=ruleT(p,T)[a:b]; x=(r-c)[a:b]
    return (pos*x).sum()/(len(x)/252), (pos*x).sum()/max(pos.sum(),1)*1e4
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]; g=g[g.index.dayofweek<5]
print("S&P: excess per year at 1x in trades (bp per day held)")
for a,b in [("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]:
    print(f"  {a}-{b}: "+"  ".join(f"<{T}: {sc(g,a,b,T)[0]:+6.2%} ({sc(g,a,b,T)[1]:+5.1f})" for T in TS))
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
res={T:{"1990":[],"2010":[]} for T in TS}
for s in IDX:
    p=pd.read_pickle(f"ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]; p=p[~p.index.duplicated()]
    for a,b in [("1990","2009"),("2010","2026")]:
        if len(p[a:b])<1000: continue
        for T in TS: res[T][a].append(sc(p,a,b,T)[1])
print("Abroad: bp per day held (median across markets; markets positive)")
for T,d in res.items(): print(f"  RSI2<{T}: "+"  ".join(f"{a}+: median {np.median(d[a]):+5.1f}, positive {sum(v>0 for v in d[a])} of {len(d[a])}" for a in d))
