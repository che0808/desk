import pandas as pd, numpy as np, os
os.chdir("/home/user/desk/research"); exec(open("scripts/lt_engine.py").read()); os.chdir("/tmp/claude-0/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/scratchpad")
R17=pd.read_pickle("ext/b17_core.pkl"); spy=R["SPY"]; cs=cash
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
def mixm(parts,ws):
    idx=parts[0].index; vals=list(ws); out=[]
    for i,t in enumerate(idx):
        vals=[v*(1+p.iloc[i]) for v,p in zip(vals,parts)]; tot=sum(vals); out.append(tot)
        if i+1<len(idx) and idx[i+1].month!=t.month: vals=[tot*w for w in ws]
    return pd.Series(out,index=idx).pct_change().fillna(0)
def roll(r,yrs):
    e=(1+r).cumprod(); n=252*yrs; x=((e/e.shift(n))**(1/yrs)-1).dropna(); return x.median(),np.mean(x>=0.2),x.min()
print(f"{'setting (core alone = BTC edge gone, its 30% moved into core)':58s} 02-26 CAGR/DD  worst yr | 5y med / P(>=20%) / worst | 10y med / P(>=20%) | -20% day: avg / high-exposure")
for nm,c in R17.items():
    c=c["2002":"2026-11"]; s=spy.reindex(c.index).fillna(0)
    a=met(c); yr=(1+c).groupby(c.index.year).prod()-1; r5=roll(c,5); r10=roll(c,10)
    b=c.rolling(63).cov(s)/s.rolling(63).var(); beta=np.cov(c,s)[0,1]/s.var()
    print(f"{nm:58s} {a[0]:5.1%}/DD{a[1]:3.0%}  {yr.min():+.0%}   | {r5[0]:5.1%} / {r5[1]:4.0%} / {r5[2]:+.1%} | {r10[0]:5.1%} / {r10[1]:4.0%} | {beta*-20:.0f}% / {b.quantile(.95)*-20:.0f}%")
print("\nBad case, 70% core / 30% BTC sleeve earning only T-bills:")
for nm,c in R17.items():
    c=c["2002":"2026-11"]; m=mixm([c,cs.reindex(c.index).fillna(0)],[0.7,0.3]); a=met(m); r5=roll(m,5)
    print(f"  {nm:34s} {a[0]:5.1%}/DD{a[1]:3.0%}  5y median {r5[0]:5.1%}, P(>=20%) {r5[1]:4.0%}")
