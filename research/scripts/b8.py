import pandas as pd, numpy as np, io, warnings; warnings.filterwarnings("ignore")
def load(f):
    L=open(f).read().splitlines(); i=[k for k,l in enumerate(L) if l.upper().startswith("DATE")][0]
    d=pd.read_csv(io.StringIO("\n".join(L[i:]))); d.columns=[c.strip().upper() for c in d.columns]
    d.index=pd.to_datetime(d.DATE); return pd.to_numeric(d["P/C RATIO"],errors="coerce").dropna()
pc=load("ext/sent/cboe_pc_equity.csv"); pt=load("ext/sent/cboe_pc_total.csv")
print("equity P/C",pc.index[0].date(),pc.index[-1].date())
F=pd.read_pickle("ext/etf/ohlc.pkl"); p=F["SPY"]["adj"]; r=p.pct_change()
def t(x): return x.mean()/x.std()*np.sqrt(len(x))
for nm,s in [("equity P/C",pc),("total P/C",pt)]:
    for L in [1,5,10]:
        a=s.rolling(L).mean()
        z=(a-a.rolling(250).mean())/a.rolling(250).std()
        for H in [1,5]:
            fwd=(p.shift(-H)/p-1).reindex(z.index)
            for th in [1.0,1.5,2.0]:
                out=[]
                for x,y in [(None,"2012"),("2013",None)]:
                    m=z[x:y]>th; f=fwd[x:y]; out.append(f"{f[m].mean()*1e4:+6.1f}bp vs {f.mean()*1e4:+5.1f} (n={m.sum()},t={t(f[m]-f.mean()) if m.sum()>5 else 0:.1f})")
                print(f"{nm} {L:2d}d avg z>{th} -> SPY next {H}d: train {out[0]} | test {out[1]}")
