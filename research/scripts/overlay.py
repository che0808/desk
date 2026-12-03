import numpy as np, pandas as pd
exec(open("mega3.py").read().split("# exhaustive")[0].replace("for L in [1,1.5,2,2.5]","for L in []"))
# long-history features (same transforms) for 1950-2001 market check
FL=pd.DataFrame(feats).shift(1)
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mk=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rfm=(1+F["RF"]).resample("ME").prod()-1
H=slice("1950","2001"); mkH=mk[H].values; rfH=rfm[H].values; FLH=FL.reindex(mk[H].index)
def g(r,m=None): r=r if m is None else r[m]; return np.expm1(np.log1p(r).mean()*12)
def timing_value(on,l1=1.5,l2=0.5):
    out=[]
    for m in [tr,te]:
        r,L=levsys(on,l1,l2); Lbar=L[m].mean(); rc,_=levsys(np.ones(T,bool),Lbar,Lbar)
        out.append(g(r,m)-g(rc,m))
    return out
cols=list(Fe.columns); qv=[.2,.35,.5,.65,.8]
rows=[]
for k,nm in enumerate(RN):
    on=S[:,k]
    if on.mean()<0.4: continue                       # must be "on" most of the time (risk-off filter)
    vtr,vte=timing_value(on)
    if vtr<=0: continue                              # selection uses train only
    # 1950-2001 market check, same raw threshold
    qi=RN.index(nm)//(2*N); d=1 if ((RN.index(nm)//N)%2==0) else -1; col=cols[RN.index(nm)%N]
    th=qs[qi][RN.index(nm)%N]
    x=FLH[col].values if col in FLH else None
    if x is None or np.isnan(x).mean()>0.2: hist=np.nan; hdd=np.nan
    else:
        onH=np.where(np.isnan(x),True,d*(x-th)>0); rH=np.where(onH,mkH,rfH)
        # compare to constant exposure with same average
        e=onH.mean(); rC=e*mkH+(1-e)*rfH
        sh=lambda r:(r-rfH).mean()/r.std()*12**.5
        hist=sh(rH)-sh(rC)
    rows.append((nm,vtr,vte,hist,on[tr].mean()))
D=pd.DataFrame(rows,columns=["rule","value train","value test","1950-01 Sharpe gain","% on"])
print(f"rules with positive train timing value: {len(D)} of {len(RN)}")
print(f"  of those, positive in test: {(D['value test']>0).mean():.0%}; positive in 1950-2001 (where testable): {(D['1950-01 Sharpe gain']>0).sum()}/{D['1950-01 Sharpe gain'].notna().sum()}")
P=D[(D["value test"]>0)&(D["1950-01 Sharpe gain"]>0)].sort_values("value train",ascending=False)
print(f"passed ALL THREE: {len(P)}")
P["var"]=P.rule.str.split("|").str[0]
print(P.groupby("var").agg(n=("rule","size"),tr=("value train","mean"),te=("value test","mean"),h=("1950-01 Sharpe gain","mean")).sort_values("n",ascending=False).head(15).round(3).to_string())
# null: same with scrambled signals
rng=np.random.default_rng(3); cnt=0; tot=0
for k in rng.integers(0,len(RN),1500):
    on=S[rng.permutation(T),k]
    if on.mean()<0.4: continue
    a,b=timing_value(on); 
    if a>0: tot+=1; cnt+= b>0
print(f"NULL: scrambled rules positive in train -> positive in test: {cnt/tot:.0%}")
P.to_pickle("ext/overlay_pass.pkl"); D.to_pickle("ext/overlay_all.pkl")
