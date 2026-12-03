import numpy as np, pandas as pd, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("mega3.py").read().split("# exhaustive")[0].replace("for L in [1,1.5,2,2.5]","for L in []"))
nd="ext/news/"
rd=lambda f:pd.to_numeric(pd.read_csv(nd+f,index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
raw={}
raw["EPU_daily"]=rd("fred_USEPUINDXD.csv").rolling(30).mean().resample("ME").last()          # 30-day avg news-based uncertainty
raw["EquityMktVol_news"]=rd("fred_EMVOVERALLEMV.csv").resample("ME").last().shift(1)
raw["WorldEMU_daily"]=rd("fred_WLEMUINDXD.csv").rolling(30).mean().resample("ME").last()
g=pd.read_excel(nd+"gpr.xls"); g.index=pd.to_datetime(g["month"])+pd.offsets.MonthEnd(0)
raw["GeoRisk"]=g["GPR"].shift(1); raw["GeoRisk_hist"]=g["GPRH"].shift(1); raw["GeoThreats"]=g["GPRT"].shift(1); raw["GeoActs"]=g["GPRA"].shift(1)
s=pd.read_excel(nd+"news_sent.xlsx","Data"); s.index=pd.to_datetime(s["date"])
ns=s["News Sentiment"]; raw["NewsSent_30d"]=ns.rolling(30).mean().resample("ME").last(); raw["NewsSent_90d"]=ns.rolling(90).mean().resample("ME").last()
feats={}
for k,v in raw.items():
    v=v.astype(float)
    for L in [1,3,6,12]: feats[f"{k}|chg{L}"]=v.diff(L)
    for W in [12,36,60]: feats[f"{k}|z{W}"]=(v-v.rolling(W).mean())/v.rolling(W).std()
    feats[f"{k}|lvl"]=v
NF=pd.DataFrame(feats)
# --- machine overlay test (2002-13 train / 2014-26 test) ---
X=NF.shift(1).reindex(Mx.index).ffill()   # decision for month t uses data to end of t-1
X=X.loc[:,X.notna().all()]
qs=np.quantile(X[tr].values,[.2,.35,.5,.65,.8],axis=0)
def g_(r,m): return np.expm1(np.log1p(r[m]).mean()*12)
rows=[]
for j,c in enumerate(X.columns):
    for qi,q in enumerate([.2,.35,.5,.65,.8]):
        for d in [1,-1]:
            on=(d*(X[c].values-qs[qi,j])>0)
            if on.mean()<0.4: continue
            r,L=levsys(on,1.5,0.5); vals=[]
            for m in [tr,te]:
                Lb=L[m].mean(); rc,_=levsys(np.ones(T,bool),Lb,Lb); vals.append(g_(r,m)-g_(rc,m))
            rows.append((c,q,d,vals[0],vals[1],qs[qi,j]))
D=pd.DataFrame(rows,columns=["feat","q","dir","val_tr","val_te","th"])
sel=D[D.val_tr>0]
print(f"NEWS overlay rules: {len(D)}; positive in train {len(sel)}; of those positive in test {(sel.val_te>0).mean():.0%}")
# independent era: plain market in/out 1985-2001 (1926-2001 for historical geo risk), same raw thresholds
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mk=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rfm=(1+F["RF"]).resample("ME").prod()-1
NFl=NF.shift(1).reindex(mk.index)
def era(c,th,d):
    x=NFl[c]["1926":"2001"].dropna()
    if len(x)<120: return np.nan,np.nan
    on=(d*(x-th)>0); m_=mk[x.index]; f_=rfm[x.index]; r=np.where(on,m_,f_); e=on.mean(); rc=e*m_+(1-e)*f_
    sh=lambda r:((r-f_).mean()/np.std(r))*12**.5
    return sh(r)-sh(rc), x.index[0].year
sel=sel.copy(); sel[["era_gain","era_from"]]=[era(r.feat,r.th,r.dir) for r in sel.itertuples()]
P=sel[(sel.val_te>0)&(sel.era_gain>0)]
print(f"passed train+test+independent era: {len(P)} of {len(sel)}")
P=P.assign(var=P.feat.str.split("|").str[0]).sort_values("val_tr",ascending=False)
print(P.groupby("var").agg(n=("feat","size"),tr=("val_tr","mean"),te=("val_te","mean"),era=("era_gain","mean")).round(3).to_string())
print(P.head(8)[["feat","q","dir","val_tr","val_te","era_gain","era_from"]].round(3).to_string(index=False))
# null
rng=np.random.default_rng(5); c1=c2=0
for _ in range(2000):
    j=rng.integers(0,X.shape[1]); q=rng.integers(0,5); d=rng.choice([1,-1])
    on=(d*(X.iloc[:,j].values-qs[q,j])>0)[rng.permutation(T)]
    if on.mean()<0.4: continue
    r,L=levsys(on,1.5,0.5); v=[]
    for m in [tr,te]:
        Lb=L[m].mean(); rc,_=levsys(np.ones(T,bool),Lb,Lb); v.append(g_(r,m)-g_(rc,m))
    if v[0]>0: c1+=1; c2+=v[1]>0
print(f"NULL scrambled: positive-train -> positive-test {c2/c1:.0%}")
# does a news rule add anything ON TOP of the oil filter?
oil_on=~(pd.Series(Fe["DCOILWTICO|chg12"].values,index=Mx.index)>np.log(1.25)).values if False else None
D.to_pickle("ext/news_overlay.pkl"); NF.to_pickle("ext/news_feats.pkl")
