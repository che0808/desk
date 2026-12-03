import pandas as pd, numpy as np, glob
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mkt=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rf=(1+F["RF"]).resample("ME").prod()-1
daily={"DGS10","BAA10Y","T10Y3M","VIXCLS","BAMLH0A0HYM2","DCOILWTICO","DTWEXBGS","NFCI","STLFSI4","ICSA","MORTGAGE30US"}
X={}
for f in glob.glob("ext/fred_*.csv"):
    s=f.split("fred_")[1][:-4]
    d=pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0]; d=pd.to_numeric(d,errors="coerce").dropna()
    m=d.resample("ME").last().ffill()
    lag=1 if s in daily else (3 if s in {"GDPC1","CP"} else 2)   # publication delay
    X[s]=m.shift(lag)
# add market-derived variables (known at month end)
X["MKT_12m"]=(1+mkt).rolling(12).apply(np.prod,raw=True)-1
X["MKT_vol3m"]=((1+F["Mkt-RF"]+F["RF"]).pipe(lambda x:x-1).rolling(63).std()).resample("ME").last()
X["SMB_12m"]=((1+F["SMB"]).resample("ME").prod()).rolling(12).apply(np.prod,raw=True)
X["HML_12m"]=((1+F["HML"]).resample("ME").prod()).rolling(12).apply(np.prod,raw=True)
feats={}
for s,v in X.items():
    v=v.where(v>0) if v.min()>0 else v
    pos=v.min()>0
    feats[s+"_lvl_z"]=(v-v.rolling(120,min_periods=60).mean())/v.rolling(120,min_periods=60).std()
    feats[s+"_chg12"]=(np.log(v).diff(12) if pos else v.diff(12))
    feats[s+"_chg3"]=(np.log(v).diff(3) if pos else v.diff(3))
    feats[s+"_vsMA12"]=v-v.rolling(12).mean()
Fe=pd.DataFrame(feats)
y=mkt.shift(-1); yr=rf.shift(-1)   # next-month return
def perf(r):
    r=r.dropna(); n=len(r)/12; return (1+r).prod()**(1/n)-1, (r-yr.reindex(r.index)).mean()/r.std()*12**.5 if r.std()>0 else 0
rows=[]
for c in Fe.columns:
    s=Fe[c].dropna(); idx=s.index.intersection(y.dropna().index)
    if len(idx)<240: continue
    half=idx[len(idx)//2]; tr=idx[idx<half]; te=idx[idx>=half]
    # choose direction & threshold (median of train) on train
    th=s[tr].median()
    best=None
    for sgn in [1,-1]:
        inv=(sgn*(s-th)>0)
        r=np.where(inv[tr],y[tr],yr[tr]); sh=perf(pd.Series(r,index=tr))[1]
        if best is None or sh>best[0]: best=(sh,sgn)
    sgn=best[1]; inv=(sgn*(s[te]-th)>0)
    rt=pd.Series(np.where(inv,y[te],yr[te]),index=te); bh=y[te]
    c1,s1=perf(rt); c0,s0=perf(bh)
    rows.append((c,str(te[0].year),c1,c0,s1,s0,s1-s0,inv.mean()))
D=pd.DataFrame(rows,columns=["signal","test from","timed CAGR","B&H CAGR","timed Sharpe","B&H Sharpe","Sharpe gain","% invested"]).sort_values("Sharpe gain",ascending=False)
pd.set_option("display.width",220)
print(len(D),"signals tested out-of-sample;",(D["Sharpe gain"]>0).sum(),"beat buy&hold on Sharpe;",(D["timed CAGR"]>D["B&H CAGR"]).sum(),"beat on CAGR")
# random signal control
rng=np.random.default_rng(0); rs=[]
idx=y.dropna().index[-600:]
for _ in range(2000):
    inv=rng.random(len(idx))<0.6; r=pd.Series(np.where(inv,y[idx],yr[idx]),index=idx); rs.append(perf(r)[1]-perf(y[idx])[1])
print("random coin-flip signals: 95th pct Sharpe gain",np.percentile(rs,95).round(3),"; best real:",D['Sharpe gain'].max().round(3))
print(D.head(20).round(3).to_string(index=False))
print("...worst:");print(D.tail(5).round(3).to_string(index=False))
D.to_csv("ext/macro_sweep.csv",index=False); Fe.to_pickle("ext/macro_feats.pkl")
