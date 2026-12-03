import pandas as pd, numpy as np, sys
sys.path.insert(0,"scripts")
from lt_engine import cash
L=pd.read_csv("data/strategy_library.csv",index_col=0,parse_dates=True)
T=pd.read_csv("data/lt_returns.csv",index_col=0,parse_dates=True)
for c in ["SPY2x + 200d trend","SPY3x + 200d trend","QQQ2x + 200d trend","QQQ3x + 200d trend"]: L[c]=T[c]
# 2x sector momentum + filter (borrow T-bill+0.5%)
sm=L["Sector momentum top-3 + SPY 200d filter"]; L["Sector mom+filter 2x"]=2*sm-(cash+0.005/252)
L=L.drop(columns=["SPY buy&hold","QQQ buy&hold"])  # keep pure benchmarks out of pool? keep as candidates:
L["SPY buy&hold"]=T["SPY buy&hold"]; L["QQQ buy&hold"]=T["QQQ buy&hold"]
cs=cash.reindex(L.index).fillna(0)
M=(1+L).resample("ME").prod(min_count=1)-1          # monthly, NaN where stream not live
Mc=(1+cs).resample("ME").prod()-1
spy=M["SPY buy&hold"]
N=list(M.columns); print(len(N),"streams")
def stats(r,a,b):
    x=r[a:b].dropna(); y=len(x)/12; e=(1+x).prod(); c=(1+x).cumprod(); dd=(1-c/c.cummax()).max()
    return e**(1/y)-1, dd, x.mean()/x.std()*12**.5
def evalw(Wt,cost=0.001,overlay=None):
    out=[];prev=pd.Series(0.,index=N)
    for t in Wt.index:
        w=Wt.loc[t].fillna(0); i=M.index.get_loc(t)
        if i+1>=len(M): break
        nx=M.iloc[i+1].reindex(N).fillna(0)
        g=w.sum(); r=(w*nx).sum()+(1-g)*Mc.iloc[i+1] if g<=1 else (w*nx).sum()-(g-1)*(Mc.iloc[i+1]+0.005/12)
        r-=cost*(w-prev).abs().sum(); prev=w; out.append((M.index[i+1],r))
    return pd.Series(dict(out))
start=M.index.get_loc(pd.Timestamp("2002-01-31"))
dates=M.index[start:-1]
def live(t,n): # streams with n months history up to t
    h=M.loc[:t].iloc[-n:]; return [c for c in N if h[c].notna().all()]
W={}
# 1 equal weight all
W["EW all"]=pd.DataFrame({t:pd.Series(1/len(live(t,1)),index=live(t,1)) for t in dates}).T
# 2 top-k momentum
for lb in [3,6,12]:
  for k in [1,3,5]:
    rows={}
    for t in dates:
        c=live(t,lb); s=(1+M.loc[:t,c].iloc[-lb:]).prod()-1; rows[t]=pd.Series(1/k,index=s.nlargest(k).index)
    W[f"top{k} by {lb}m"]=pd.DataFrame(rows).T
# 3 rolling Kelly (max mu'w - .5 w'Sw), long-only, sum<=cap; projected gradient
def kelly(mu,S,cap,shrink=0.5,iters=400):
    n=len(mu); mu=shrink*mu+(1-shrink)*mu.mean(); w=np.ones(n)/n*min(cap,1)
    lr=0.5/np.max(np.linalg.eigvalsh(S))
    for _ in range(iters):
        w=w+lr*(mu-S@w); w=np.clip(w,0,None)
        if w.sum()>cap: w=w*cap/w.sum()
    return w
for lb in [36,60]:
  for cap in [1,1.5,2]:
    rows={}
    for t in dates:
        c=live(t,lb); X=M.loc[:t,c].iloc[-lb:]; ex=X.sub(Mc.loc[X.index],axis=0)
        w=kelly(ex.mean().values,np.cov(ex.values.T)+np.eye(len(c))*1e-5,cap); rows[t]=pd.Series(w,index=c)
    W[f"Kelly {lb}m cap{cap}"]=pd.DataFrame(rows).T
# 4 vol-target overlay on EW all and top5 by 3m (target ann vol v, max lev 2.5 using trailing 6m)
R={k:evalw(v) for k,v in W.items()}
def voltgt(r,v,mx=2.5):
    o=[]
    for i,t in enumerate(r.index):
        h=r.iloc[max(0,i-6):i]
        L_=1 if len(h)<4 else min(mx,v/(h.std()*12**.5))
        bc=Mc.reindex([t]).iloc[0]
        o.append(L_*r.iloc[i]-(L_-1)*(bc+0.005/12) if L_>1 else L_*r.iloc[i]+(1-L_)*bc)
    return pd.Series(o,index=r.index)
base=R["EW all"]; mom=R["top5 by 3m"]
R["Machine 50/50 (EW2x+top5)"]=0.5*(2*base-(Mc.reindex(base.index)+0.005/12))+0.5*mom
for v in [0.15,0.2,0.25,0.3]:
    R[f"EW all voltgt {v:.0%}"]=voltgt(base,v)
    R[f"Machine voltgt {v:.0%}"]=voltgt(0.5*base+0.5*mom,v)
R["SPY"]=spy.reindex(base.index)
rows=[]
for k,r in R.items():
    a=stats(r,"2002-02","2026-11"); h1=stats(r,"2002-02","2013-12"); h2=stats(r,"2014-01","2026-11")
    rows.append((k,a[0],a[1],a[2],h1[0],h2[0],min(h1[0],h2[0])))
D=pd.DataFrame(rows,columns=["sys","CAGR","maxDD","Sharpe","02-13","14-26","worst half"]).set_index("sys").sort_values("CAGR",ascending=False)
pd.set_option("display.width",200); print(D.round(3).to_string())
pd.to_pickle(R,"ext/ultimate_R.pkl")
