exec(open("b12b.py").read().split('def rep(')[0])
Yb=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True)["BTC-USD"].dropna()
def btc_sleeve(cost=0.002,lag=1,skip=0.0,rng=None):
    p=Yb; r=p.pct_change(); c=cf.reindex(p.index).ffill().fillna(0.0001)
    w=(sum((p>p.rolling(k).mean()).astype(float) for k in (20,50,100))/3).values.copy()
    if skip>0:
        for i in range(1,len(w)):
            if w[i]!=w[i-1] and rng.random()<skip: w[i]=w[i-1]
    w=pd.Series(w,index=p.index)
    x=(1+(w.shift(lag)*r+(1-w.shift(lag))*c-w.diff().abs()*cost)).cumprod()
    return x.reindex(idx,method="ffill").pct_change().fillna(0)
def trio(cost=0.0004,entry="close",skip=0.0,rng=None,w=0.5,cap=0.5):
    parts=[];ex=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p).copy()
        if skip>0:
            ent=(pos>0)&(pos.shift(1).fillna(0)==0); drop=pd.Series(False,index=pos.index)
            run_id=ent.cumsum()
            kill={k for k in run_id[ent].unique() if rng.random()<skip}
            pos=pos.where(~(run_id.isin(kill)&(pos>0)),0.0)
        c=cf.reindex(p.index).ffill(); v={"SPY":"SSO","QQQ":"QLD"}[a]
        adj=F[v]["adj"].reindex(p.index); rv=adj.pct_change()
        if entry=="nextopen":
            op=(F[v]["open"]*F[v]["adj"]/F[v]["close"]).reindex(p.index)
            first=(pos.shift(1)>0)&(pos.shift(2).fillna(0)==0)       # first holding day: bought at that day's open
            rv=rv.where(~first,adj/op-1)
        g=pos.shift(1)*(rv-c)*0.5
        parts.append(g-pos.diff().abs()*cost/2); ex.append(pos.shift(1))
    P=pd.concat(parts,axis=1).fillna(0)*w; E=pd.concat(ex,axis=1).fillna(0)*w
    e=E.sum(axis=1); sc=np.minimum(1,cap/e.replace(0,np.nan)).fillna(1)
    return (P.sum(axis=1)*sc).reindex(idx).fillna(0)
base_b=btc_sleeve(); base_t=trio()
print(f"check: rebuilt BTC sleeve vs original corr {np.corrcoef(base_b,btc)[0,1]:.3f}; trio vs trio_gated corr {np.corrcoef(base_t,tg)[0,1]:.3f}")
def per(x,a,b): return m2(x,a,b)[0]
rows=[]
for nm,b_,t_ in [("baseline",base_b,base_t),("2x costs",btc_sleeve(0.004),trio(0.0008)),("5x costs",btc_sleeve(0.010),trio(0.0020)),
                 ("BTC 1 day late + dip at next open",btc_sleeve(lag=2),trio(entry="nextopen"))]:
    print(f"{nm:34s} BTC sleeve 15-20 {per(b_,'2015','2020'):6.1%} 21-26 {per(b_,'2021','2026-11'):6.1%} | dip trio (excess, per unit) 15-20 {per(t_,'2015','2020'):5.1%} 21-26 {per(t_,'2021','2026-11'):5.1%}",flush=True)
    pd.to_pickle((b_,t_),f"ext/b25_sl_{nm.split()[0]}.pkl")
rng=np.random.default_rng(3); MC={}
for sk in [0.10,0.25]:
    out=[]
    for k in range(200):
        out.append((btc_sleeve(skip=sk,rng=rng),trio(skip=sk,rng=rng)))
    MC[sk]=out
pd.to_pickle(MC,"ext/b25_mc.pkl"); print("MC done")
