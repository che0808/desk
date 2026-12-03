import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
exec(open("maxit.py").read().split("rows=[]")[0])
def runL(Lfun):
    out=[];eq=[1.0];Ls=[]
    for i in range(len(rv)):
        L=0.0 if sp[i] else Lfun(i,np.array(out),np.array(eq)); Ls.append(L)
        x=L*rv[i]-(L-1)*(bc[i]+(0.005/12 if L>1 else 0)) if L>0 else bc[i]
        out.append(x); eq.append(eq[-1]*(1+x))
    return np.array(out),np.array(Ls)
print(f"{'rule':40s} avgL(invested) | 02-13 CAGR/DD | 14-26 CAGR/DD || same-avg constant: 02-13 | 14-26")
for d in [0.05,0.1,0.15,0.2,0.3]:
    for hi,base_ in [(2,1.5),(2.5,1.5),(2,1.25),(1.5,1.0)]:
        x,L=runL(lambda i,h,e,d=d,hi=hi,b=base_: hi if e[-1]/e.max()-1<-d else b)
        Lb=L[L>0].mean(); c,_=runL(lambda i,h,e,Lb=Lb: Lb)
        a=met(x,tr); b=met(x,te); ca=met(c,tr); cb=met(c,te)
        flag="WIN" if (a[0]>=ca[0] and b[0]>=cb[0] and a[1]<=ca[1]+0.01 and b[1]<=cb[1]+0.01) else ""
        print(f"dip>{d:.0%}: {base_}x -> {hi}x{'':18s} {Lb:5.2f} | {a[0]:5.1%}/{a[1]:3.0%} | {b[0]:5.1%}/{b[1]:3.0%} || {ca[0]:5.1%}/{ca[1]:3.0%} | {cb[0]:5.1%}/{cb[1]:3.0%} {flag}")
# fraction of time in 'dip mode'
x,L=runL(lambda i,h,e: 2 if e[-1]/e.max()-1<-0.1 else 1.5)
print("dip>10% 1.5->2x: share of months in dip mode",f"{(L==2).mean():.0%}")
# independent check on plain US market 1927-2001 with 10m trend (a different 'system'): buy dip on its own equity
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mk=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rfm=(1+F["RF"]).resample("ME").prod()-1
lvl=(1+mk).cumprod(); on=(lvl>lvl.rolling(10).mean()).shift(1).fillna(False)
sysr=pd.Series(np.where(on,mk,rfm),index=mk.index)["1927":"2001"]; rf_=rfm["1927":"2001"].values; s=sysr.values
def mrun(d,hi,b):
    out=[];eq=[1.0];Ls=[]
    for i in range(len(s)):
        L=hi if eq[-1]/max(eq)-1<-d else b; Ls.append(L)
        x=L*s[i]-(L-1)*(rf_[i]+0.005/12); out.append(x); eq.append(eq[-1]*(1+x))
    o=np.array(out); c=np.cumprod(1+o); return np.expm1(np.log1p(o).mean()*12),(1-c/np.maximum.accumulate(c)).max(),np.mean(Ls)
print("\nIndependent check: US market + 10-month trend, 1927-2001")
for d in [0.1,0.2]:
    a=mrun(d,2,1.5); c=mrun(9,a[2],a[2])
    print(f"  dip>{d:.0%} 1.5x->2x: {a[0]:.1%} DD {a[1]:.0%} (avgL {a[2]:.2f}) vs constant same avg: {c[0]:.1%} DD {c[1]:.0%}")
