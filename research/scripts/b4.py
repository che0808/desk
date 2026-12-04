exec(open("mr_overlay2.py").read().split('rep("chosen (no add-on)"')[0])
def ovp(pos,p,w=0.5,cost=0.0004,ret=None):
    c=cf.reindex(p.index).ffill().fillna(0.0001)
    rr=p.pct_change() if ret is None else ret
    g=pos.shift(1)*(rr-np.sign(w)*(c+0.005/252))-pos.diff().abs()*cost/2
    return (g*w).reindex(idx).fillna(0),(pos.shift(1)*abs(w)).reindex(idx).fillna(0)
def show(nm,ov,e,n=60):
    A=m2(base+ov,"2015","2020"); B=m2(base+ov,"2021","2026-11"); C=m2(base+ov,"2015","2026-11"); nl=null(e,n)
    ok=A[0]>0.491 and B[0]>0.281 and C[0]>nl[1] and C[1]<=0.27
    print(f"{nm:55s} 15-20 {A[0]:5.1%} 21-26 {B[0]:5.1%} all {C[0]:5.1%}/DD{C[1]:3.0%} null95 {nl[1]:.1%} -> {'PASS' if ok else 'fail'}",flush=True)
print("=== 1. crypto dip signals (BTC/ETH daily, overlay 0.25x; BTC from 2015) ===")
for s in ["BTC-USD","ETH-USD"]:
    p,S=signals(s)
    for nm in ["RSI2<10 & uptrend, exit >5d avg","IBS<0.2 hold 1d","3 down closes & uptrend, exit >5d avg","RSI2<10 no trend filter"]:
        # crypto trades 7 days; cost 0.2% per side
        ov,e=ovp(S[nm],p,0.25,cost=0.004); show(f"{s} {nm}",ov,e)
print("=== 2. short-side hedge: short QQQ/SPY when IBS>0.8 (or RSI2>90) in downtrend, 0.5x ===")
for a in ["SPY","QQQ"]:
    d=F[a]; p=d["adj"]; ibs=((d["close"]-d["low"])/(d["high"]-d["low"])).where(d["high"]>d["low"]); dn=p<p.rolling(200).mean(); r2=rsi(p)
    show(f"short {a} IBS>0.8 & downtrend, 1d",*ovp(((ibs>0.8)&dn).astype(float),p,-0.5))
    show(f"short {a} RSI2>90 & downtrend, exit <5d avg",*ovp(stateful((r2>90)&dn,p<p.rolling(5).mean()),p,-0.5))
    show(f"short {a} IBS>0.9 any trend, 1d",*ovp((ibs>0.9).astype(float),p,-0.5))
print("=== 4. QQQ/SPY dip held overnight only (close -> next open) ===")
for a in ["QQQ","SPY"]:
    d=F[a]; adjf=d["adj"]/d["close"]; o=d["open"]*adjf; p=d["adj"]; ibs=((d["close"]-d["low"])/(d["high"]-d["low"])).where(d["high"]>d["low"])
    on=(o/p.shift(1)-1)  # overnight return earned on day t if held from close t-1
    show(f"{a} IBS<0.2 hold overnight only",*ovp((ibs<0.2).astype(float),p,0.5,ret=on))
    show(f"{a} down >1% day, hold overnight only",*ovp((p.pct_change()<-0.01).astype(float),p,0.5,ret=on))
print("=== 3. mega-cap stock dip signals (IBS<0.2 hold 1d / RSI2<10 & uptrend), 2014+ data, 10 names 0.1x each cap 0.5x ===")
O,H,L,Cc=[pd.read_pickle(f"ext/dt/{f}.pkl") for f in ["open","high","low","close"]]
mega=["AAPL","MSFT","NVDA","AMZN","GOOGL","META","AVGO","JPM","XOM","UNH"]
for nm in ["IBS","RSI2"]:
    parts=[];ex=[]
    for s in mega:
        p=Cc[s].dropna()["2013":]; h=H[s].reindex(p.index); l=L[s].reindex(p.index)
        if nm=="IBS": pos=(((p-l)/(h-l))<0.2).astype(float)
        else: pos=stateful((rsi(p)<10)&(p>p.rolling(200).mean()),p>p.rolling(5).mean())
        o,e=ovp(pos,p,0.1,cost=0.001); parts.append(o); ex.append(e)
    E=pd.concat(ex,axis=1).sum(axis=1); sc=np.minimum(1,0.5/E.replace(0,np.nan)).fillna(1)
    # scale uses exposure known at prior close (pos.shift(1)) -> no look-ahead
    show(f"mega-cap {nm} basket",pd.concat(parts,axis=1).sum(axis=1)*sc,E*sc)
print("=== 5. industry 1-week reversal (FF 49 industries, buy 5 worst of last week, hold 1 week), standalone excess vs equal-weight ===")
I=pd.read_pickle("ext/49_Industry_Portfolios_daily.pkl")
I=I if isinstance(I,pd.DataFrame) else I[0]
I=I.replace([-99.99,-999],np.nan)/100
wk=(1+I).resample("W-FRI").prod()-1
rk=wk.rank(axis=1); nxt=wk.shift(-1)
for k in [5]:
    lo=nxt.where(rk<=k).mean(axis=1)-nxt.mean(axis=1); hi=nxt.where(rk>wk.notna().sum(axis=1).values[:,None]-k).mean(axis=1)-nxt.mean(axis=1)
    for a,b in [("1990","2005"),("2006","2015"),("2016","2026")]:
        print(f"  {a}-{b}: worst-5 next-week excess {lo[a:b].mean()*52:+.1%}/yr (t={lo[a:b].mean()/lo[a:b].std()*np.sqrt(len(lo[a:b])):.1f}); best-5 {hi[a:b].mean()*52:+.1%}/yr; costs ~2x0.1%x52=10%/yr for full turnover")
