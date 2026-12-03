import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mkt=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rf=(1+F["RF"]).resample("ME").prod()-1
Fe=pd.read_pickle("ext/macro_feats.pkl").loc["1950":]
y=(mkt-rf).shift(-1); Fe=Fe.reindex(y.index).loc["1950":]
def perf(r,a="1985",b="2026"):
    r=r[a:b].dropna(); n=len(r)/12; c=(1+r).cumprod(); return f"CAGR {(1+r).prod()**(1/n)-1:.1%} DD {(1-c/c.cummax()).max():.0%} Sharpe {(r-rf.reindex(r.index)).mean()/r.std()*12**.5:.2f}"
preds={"GBM":{},"Ridge":{},"Vote":{}}
D=pd.read_csv("ext/macro_sweep.csv")
for t in pd.date_range("1984-12-31","2026-08-31",freq="ME"):
    if t.month==12 or t not in preds["GBM"]:
        pass
    tr=Fe.index[(Fe.index<=t- pd.offsets.MonthEnd(1))]  # targets known up to t
    Xtr=Fe.loc[tr]; ytr=y.loc[tr]; ok=ytr.notna()
    Xtr=Xtr[ok]; ytr=ytr[ok]
    cols=[c for c in Fe.columns if Xtr[c].notna().mean()>0.3]
    if t.month==12 or "m" not in dir():
        m=HistGradientBoostingRegressor(max_depth=2,learning_rate=0.03,max_iter=150,min_samples_leaf=40).fit(Xtr[cols],ytr)
        cr=[c for c in cols if Xtr[c].notna().mean()>0.9]; Z=Xtr[cr].fillna(Xtr[cr].median()); mu,sd=Z.mean(),Z.std()
        rg=RidgeCV(alphas=np.logspace(0,4,9)).fit((Z-mu)/sd,ytr); mcols,rcols=cols,cr
    x=Fe.loc[[t]]
    preds["GBM"][t]=m.predict(x[mcols])[0]
    preds["Ridge"][t]=rg.predict(((x[rcols].fillna(Xtr[rcols].median())-mu)/sd))[0]
P=pd.DataFrame(preds)
nx=mkt.shift(-1); nrf=rf.shift(-1)
print("Buy&hold 1985-2026:",perf(nx.loc[P.index]))
for k in ["GBM","Ridge"]:
    p=P[k]; inv=p>0
    print(f"{k} in/out:",perf(pd.Series(np.where(inv,nx.loc[p.index],nrf.loc[p.index]),index=p.index)),f"invested {inv.mean():.0%}")
    lev=np.clip(1+p/p.rolling(60,min_periods=24).std().fillna(p.std())*0.5,0,2)
    r=lev*nx.loc[p.index]-(lev-1)*(nrf.loc[p.index]+0.005/12)
    print(f"{k} scaled 0-2x:",perf(r),f"avg lev {lev.mean():.2f}")
    print(f"  {k} hit rate (sign) {(np.sign(p)==np.sign(y.loc[p.index])).mean():.1%}, corr {p.corr(y.loc[p.index]):.3f}")
P.to_pickle("ext/macro_ml_preds.pkl")
