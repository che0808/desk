exec(open("ideas_core.py").read().split("out={}")[0])
comb=rep("COMBINED: oil-now + breaker -25%/20d",tr4(**{**base,"brk":(20,0.25)},oil_now=True))
core_old=pd.read_pickle("ext/ideas_core.pkl")["base"]
Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True)
def trendsleeve(sym,wins=(20,50,100)):
    p=Y[sym].dropna(); r=p.pct_change(); c=cs.reindex(p.index).ffill().fillna(0.0001)
    w=sum((p>p.rolling(k).mean()).astype(float) for k in wins)/len(wins)
    x=(1+(w.shift(1)*r+(1-w.shift(1))*c-w.diff().abs()*0.002)).cumprod()
    return x.reindex(core_old.index,method="ffill").pct_change().fillna(0)
btc=trendsleeve("BTC-USD"); eth=trendsleeve("ETH-USD"); btcf=trendsleeve("BTC-USD",(10,20,50)); btcs=trendsleeve("BTC-USD",(50,100,200))
gld=pd.read_csv("ext/yf/adjclose.csv",index_col=0,parse_dates=True)["GLD"]
Y["GLD"]=gld; gold=trendsleeve("GLD",(50,100,200))
btcvol=Y["BTC-USD"].pct_change().rolling(60).std().reindex(core_old.index,method="ffill")*np.sqrt(365)
def mix(core,sl,wfun,mode="monthly",band=0.10):
    a_,b_=None,None; out=[]; idx=core["2015":].index; prev_tot=1.0
    for k,t in enumerate(idx):
        if a_ is None: w=wfun(t,k); a_,b_=1-w,w
        a_*=1+core[t]; b_*=1+sl[t]; tot=a_+b_; out.append(tot)
        last=(t+pd.offsets.BDay(1)).month!=t.month
        if mode=="monthly" and last: w=wfun(t,k); a_,b_=tot*(1-w),tot*w
        if mode=="band": 
            w=wfun(t,k)
            if abs(b_/tot-w)>band: a_,b_=tot*(1-w),tot*w
    return pd.Series(out,index=idx).pct_change().fillna(0)
def rep2(nm,m):
    a=met(m,"2015","2020"); b=met(m,"2021","2026-11"); c=met(m,"2015","2026-11")
    print(f"{nm:44s} 15-20 {a[0]:5.1%}/DD{a[1]:3.0%}  21-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%} ratio {c[0]/c[1]:.2f}",flush=True)
for nm,core in [("old core",core_old),("new core",comb)]:
    print(f"--- {nm} ---")
    rep2("4: baseline 30% BTC trend",mix(core,btc,lambda t,k:0.3))
    med=btcvol["2015":].median()
    rep2("4: BTC sleeve sized by BTC volatility (avg 30%)",mix(core,btc,lambda t,k:float(np.clip(0.3*med/btcvol[t],0.1,0.5)) if pd.notna(btcvol[t]) else 0.3))
    rep2("5: 30% split BTC/ETH trend",mix(core,0.5*btc+0.5*eth,lambda t,k:0.3))
    rep2("6: faster BTC trend (10/20/50)",mix(core,btcf,lambda t,k:0.3))
    rep2("6: slower BTC trend (50/100/200)",mix(core,btcs,lambda t,k:0.3))
    rep2("7: rebalance only if off by >10pts",mix(core,btc,lambda t,k:0.3,mode="band"))
    c3=(1+core).rolling(63).apply(np.prod,raw=True)-1; b3=(1+btc).rolling(63).apply(np.prod,raw=True)-1
    rep2("8: momentum tilt 20%/40% to winner",mix(core,btc,lambda t,k:0.4 if b3.get(t,0)>c3.get(t,0) else 0.2))
    rep2("9: 25% BTC trend + 10% gold trend",mix(core,(25/35)*btc+(10/35)*gold,lambda t,k:0.35))
pd.to_pickle(comb,"ext/core_new.pkl")
