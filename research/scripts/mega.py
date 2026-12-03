import pandas as pd, numpy as np, glob
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mkt=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rf=(1+F["RF"]).resample("ME").prod()-1
daily={"DGS10","BAA10Y","T10Y3M","VIXCLS","BAMLH0A0HYM2","DCOILWTICO","DTWEXBGS","NFCI","STLFSI4","ICSA","MORTGAGE30US"}
base={}
for f in glob.glob("ext/fred_*.csv"):
    s=f.split("fred_")[1][:-4]; d=pd.to_numeric(pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
    base[s]=d.resample("ME").last().ffill().shift(1 if s in daily else (3 if s in {"GDPC1","CP"} else 2))
for k,col in [("MKT",None),("SMB","SMB"),("HML","HML")]:
    r=mkt if col is None else (1+F[col]).resample("ME").prod()-1
    base[k+"_idx"]=(1+r).cumprod()
for k in ["Mom","ST_Rev"]:
    pass
mo=pd.read_pickle("ext/F-F_Momentum_Factor_daily.pkl").iloc[:,0]; base["MOM_idx"]=(1+(1+mo).resample("ME").prod()-1).cumprod()
base["MKT_vol"]=(F["Mkt-RF"]+F["RF"]).rolling(21).std().resample("ME").last()
# industries: 10 industry indexes
ind=pd.read_pickle("ext/10_Industry_Portfolios_daily.pkl")
for c in ind.columns: base["IND_"+c]=(1+(1+ind[c]).resample("ME").prod()-1).cumprod()
feats={}
for s,v in base.items():
    pos=(v.dropna()>0).all(); lv=np.log(v) if pos else v
    for L in [1,3,6,12,24,36]: feats[f"{s}|chg{L}"]=lv.diff(L)
    for W in [12,36,60,120]: feats[f"{s}|z{W}"]=(v-v.rolling(W).mean())/v.rolling(W).std()
    for W in [6,12,24]: feats[f"{s}|ma{W}"]=lv-lv.rolling(W).mean()
    feats[f"{s}|accel"]=lv.diff(3)-lv.diff(3).shift(3)
Fe=pd.DataFrame(feats).loc["1976":"2026-08"]
Fe=Fe.loc[:,Fe.notna().mean()>0.97].ffill()
y=mkt.shift(-1).reindex(Fe.index); r0=rf.shift(-1).reindex(Fe.index)
tr=Fe.index<"2001-01-01"; te=~tr
X=Fe.values; T,N=X.shape
print("features:",N,"months:",T)
# single rules: 5 quantile thresholds x 2 directions
qs=np.nanquantile(X[tr],[.2,.35,.5,.65,.8],axis=0)   # 5 x N
rules=[];names=[]
for qi,q in enumerate([.2,.35,.5,.65,.8]):
    for d in [1,-1]:
        rules.append((d*(X-qs[qi])>0)); names+= [f"{Fe.columns[j]} {'>' if d>0 else '<'} q{q}" for j in range(N)]
S=np.concatenate(rules,axis=1)   # T x M bool
M=S.shape[1]; print("single rules:",M)
yv,rv=y.values,r0.values
def sharpe(Sb,mask):
    R=np.where(Sb[mask],yv[mask,None],rv[mask,None]); ex=R-rv[mask,None]
    return ex.mean(0)/ (R.std(0)+1e-9)*np.sqrt(12), (np.log1p(R).mean(0)*12)
str_,gtr=sharpe(S,tr); ste,gte=sharpe(S,te)
bh_tr=sharpe(np.ones((T,1),bool),tr); bh_te=sharpe(np.ones((T,1),bool),te)
print(f"buy&hold Sharpe train {bh_tr[0][0]:.2f} test {bh_te[0][0]:.2f}; CAGR test {np.expm1(bh_te[1][0]):.1%}")
# pair rules (AND / OR) random sample of 2,000,000
rng=np.random.default_rng(1); P=2_000_000; best=[]
allsh_tr=[];allsh_te=[]
for ch in range(40):
    a=rng.integers(0,M,P//40); b=rng.integers(0,M,P//40); op=rng.random(P//40)<0.5
    Sb=np.where(op,S[:,a]&S[:,b],S[:,a]|S[:,b])
    s1,g1=sharpe(Sb,tr); s2,g2=sharpe(Sb,te)
    allsh_tr.append(s1);allsh_te.append(s2)
    best.append(pd.DataFrame({"a":a,"b":b,"op":op,"tr":s1,"te":s2,"gte":g2}))
B=pd.concat(best); ATR=np.concatenate(allsh_tr); ATE=np.concatenate(allsh_te)
ALLtr=np.concatenate([str_,ATR]); ALLte=np.concatenate([ste,ATE])
print(f"TOTAL signals tested: {len(ALLtr):,}")
order=np.argsort(-ALLtr)
for top in [1,10,100,1000,10000]:
    i=order[:top]; print(f"top {top:>6} by TRAIN Sharpe: train avg {ALLtr[i].mean():.2f} -> TEST avg {ALLte[i].mean():.2f}  (buy&hold test {bh_te[0][0]:.2f}); share beating B&H in test {(ALLte[i]>bh_te[0][0]).mean():.0%}")
print(f"all signals: corr(train Sharpe, test Sharpe) = {np.corrcoef(ALLtr,ALLte)[0,1]:.3f}")
print(f"best TEST Sharpe among all (pure hindsight): {ALLte.max():.2f}")
# null: shuffled returns
yv0=yv.copy(); perm=rng.permutation(T); yv=yv0[perm]; rv0=rv.copy(); rv=rv0[perm]
n_tr,_=sharpe(S,tr); print(f"NULL (returns shuffled, no real info): best single-rule TRAIN Sharpe {n_tr.max():.2f} vs real best single {str_.max():.2f}")
yv,rv=yv0,rv0
i=np.argsort(-str_)[:10]
print("top single rules by train:");[print(f"  {names[j]}: train {str_[j]:.2f} test {ste[j]:.2f} testCAGR {np.expm1(gte[j]):.1%}") for j in i]
np.save("ext/mega_tr.npy",ALLtr);np.save("ext/mega_te.npy",ALLte)
