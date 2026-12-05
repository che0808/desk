"""Batch 127 part 2: BTC safeguard window on REAL boom-and-fade assets (pre-2000 + international check).
Sleeve = 2x trend ensemble (fraction of 20/50/100-day MAs the asset is above, like the BTC sleeve), rest T-bills.
Account = 75% US market (stand-in core) + 25% sleeve, monthly re-set; safeguard: if the sleeve's trailing N-yr return < T-bills,
its 25% goes to the core. N = none / 2 / 3 / 4. Assets: 10 US industries 1950-2026 and 14 foreign indices 1975-2026 (local currency).
Pre-registered: move to 2y only if 2y beats 3y in >=60% of assets in BOTH 1950/75-1999 and 2000-26 and the median gain is >= +0.2 pt.
Usage (from research/): python3 scripts/b127b.py"""
import numpy as np, pandas as pd, glob, os
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=F["RF"]; mkt=F["Mkt-RF"]+rf
IND=pd.read_pickle("ext/10_Industry_Portfolios_daily.pkl")
A={f"US {c}":IND[c] for c in IND.columns}
for f in sorted(glob.glob("ext/intl/*.pkl")):
    n=os.path.basename(f)[:-4]
    if n.startswith("b43") or n.startswith("etf_") or "_" in n: continue
    s=pd.read_pickle(f).dropna(); s.index=pd.to_datetime(s.index).astype("datetime64[ns]"); r=s.pct_change(); A[n]=r.where(r.abs()<0.25)
def sleeve(r):
    r=r.dropna(); c=rf.reindex(r.index).fillna(0); px=(1+r).cumprod()
    w=sum((px>px.rolling(n).mean()).astype(float) for n in (20,50,100)).shift(1)/3
    return (w*(2*r-c-0.009/252)+(1-w)*c-w.diff().abs().fillna(0)*0.0005).fillna(0)
def acct(s,core,yrs):
    ix=s.index; c=rf.reindex(ix).fillna(0); es=(1+s).cumprod().values; ec=(1+c).cumprod().values
    me=np.r_[ix[1:].month!=ix[:-1].month,True]; sv=s.values; cv=core.reindex(ix).fillna(0).values
    v=[0.75,0.25]; out=np.empty(len(ix))
    for i in range(len(ix)):
        v=[v[0]*(1+cv[i]),v[1]*(1+sv[i])]; tot=v[0]+v[1]; out[i]=tot
        if me[i]:
            w=0.25
            k=int(252*yrs) if yrs else 0
            if yrs and i>=k and es[i]/es[i-k]<ec[i]/ec[i-k]: w=0.0
            v=[tot*(1-w),tot*w]
    return pd.Series(out,index=ix).pct_change().fillna(0)
def cagr(r): return (1+r).prod()**(252/len(r))-1
NS=[0,2,3,4]; rows=[]
for nm,r in A.items():
    s=sleeve(r); s=s[s.index>=("1947" if nm.startswith("US") else "1972")]
    res={N:acct(s,mkt,N) for N in NS}
    a0=max(pd.Timestamp("1950" if nm.startswith("US") else "1975"),s.index[0]+pd.DateOffset(years=4))
    row={"asset":nm}
    for lab,(a,b) in {"early":(a0,pd.Timestamp("1999-12-31")),"late":(max(a0,pd.Timestamp("2000")),pd.Timestamp("2026-12-31"))}.items():
        for N in NS: row[(lab,N)]=cagr(res[N][a:b]) if (b-a).days>5*365 else np.nan
    rows.append(row)
    print(f"{nm:12s}"+"".join(f"  {lab} "+" ".join(f"{('none' if N==0 else f'{N}y')}:{row[(lab,N)]*100:6.2f}" for N in NS) for lab in ["early","late"]),flush=True)
D=pd.DataFrame(rows).set_index("asset")
for lab in ["early","late"]:
    for N in [0,2,4]:
        d=((D[(lab,N)]-D[(lab,3)])*100).dropna()
        print(f"{lab:5s}: {('none' if N==0 else f'{N}y')} vs 3y  beats in {(d>0).mean():4.0%} of {len(d)} assets, median {d.median():+.2f} pt, mean {d.mean():+.2f} pt")
