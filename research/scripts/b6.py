exec(open("audit_full.py").read().split("print(f\"{'margin'")[0])
SP=0.03; core=M[SP].reindex(idx).fillna(0); b=mix(core,btc,0.3)
def show(nm,ov,e=None,n=60):
    r=b+ov; A=m2(r,"2015","2020"); B=m2(r,"2021","2026-11"); C=m2(r,"2015","2026-11")
    s=f"{nm:58s} 15-20 {A[0]:5.1%} 21-26 {B[0]:5.1%} all {C[0]:5.1%}/DD{C[1]:3.0%}"
    if e is not None:
        rng=np.random.default_rng(7); spyx=(F["SPY"]["adj"].pct_change()-cf-SP/252).reindex(idx).fillna(0)
        nl=np.percentile([m2(b+pd.Series(np.roll(e.values,rng.integers(100,len(e)-100)),index=idx)*spyx,"2015","2026-11")[0] for _ in range(n)],95)
        s+=f" null95 {nl:.1%}"
    print(s,flush=True); return C
trio=[("SPY","RSI2<10 & uptrend, exit >5d avg"),("QQQ","IBS<0.2 hold 1d"),("SPY","Monday down -> hold Tuesday")]
def trio_pos():
    out={}
    for a,s in trio: p,S=signals(a); out[(a,s)]=(p,S[s])
    return out
TP=trio_pos()
def build(w=0.5,cap=0.5,sp=SP,cost=0.0004,vehicle=None,scale=None):
    parts=[];ex=[]
    for (a,s),(p,pos) in TP.items():
        c=cf.reindex(p.index).ffill()
        if vehicle:   # use real 2x fund returns at half weight, no margin
            v={"SPY":"SSO","QQQ":"QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
            g=pos.shift(1)*(rv-c)*0.5   # 0.5 of the weight in a 2x fund = same exposure, cash otherwise earns T-bill
        else: g=pos.shift(1)*(p.pct_change()-c-sp/252)
        if scale is not None: g=g*scale.reindex(p.index).ffill().shift(1).fillna(1)
        parts.append((g-pos.diff().abs()*cost/2).rename(a+s)); ex.append(pos.shift(1).rename(a+s))
    P=pd.concat(parts,axis=1).fillna(0)*w; E=pd.concat(ex,axis=1).fillna(0)*w
    e=E.sum(axis=1); sc=np.minimum(1,cap/e.replace(0,np.nan)).fillna(1)
    return (P.sum(axis=1)*sc).reindex(idx).fillna(0),(e*sc).reindex(idx).fillna(0)
print("=== baseline at realistic margin T-bill+3% ===")
show("core+BTC",pd.Series(0.0,index=idx))
ov,e=build(); show("+ trio via margin (0.5x)",ov,e)
print("=== 1. trio via 2x funds (SSO/QLD at half weight, no extra margin) ===")
ov,e=build(vehicle=True); show("+ trio via SSO/QLD",ov,e)
print("=== 2. trio sized by VIX (rule chosen on 2000-2012 in-market returns) ===")
V=VIX
for (a,s),(p,pos) in TP.items():
    r=p.pct_change(); ps=pos.shift(1)>0; vv=V.reindex(p.index).ffill().shift(1)
    q=pd.qcut(vv["2000":"2012"],3,labels=["low","mid","high"])
    tr=r["2000":"2012"][ps["2000":"2012"]].groupby(q[ps["2000":"2012"]]).mean()*1e4
    te=r["2013":][ps["2013":]].groupby(pd.cut(vv["2013":],[0,vv["2000":"2012"].quantile(1/3),vv["2000":"2012"].quantile(2/3),999],labels=["low","mid","high"])[ps["2013":]]).mean()*1e4
    print(f"  {a} {s[:22]}: in-market bp/day by VIX tercile train {tr.round(0).to_dict()} | test {te.round(0).to_dict()}")
for k in [20,25]:
    sc=(V>k).astype(float)*1.0+0.5   # 1.5x when VIX>k, 0.5x otherwise
    ov,e=build(cap=0.75,scale=sc); show(f"+ trio, 1.5x size when VIX>{k} else 0.5x (cap .75)",ov,e)
print("=== 3. SPY vs QQQ pair reversion (long laggard/short leader, 0.5x each leg) ===")
ps,pq=F["SPY"]["adj"],F["QQQ"]["adj"]; j=pd.concat([ps,pq],axis=1,keys=["s","q"]).dropna()
rel=np.log(j.q/j.s); 
for L in [5,10]:
    z=(rel-rel.rolling(60).mean())/rel.rolling(60).std(); dev=rel.diff(L)
    for th in [1.5,2.0]:
        pos=pd.Series(np.where(z>th,-1,np.where(z<-th,1,0)),index=j.index).astype(float)  # +1 = long QQQ short SPY
        rr=j.q.pct_change()-j.s.pct_change(); g=pos.shift(1)*rr*0.5-pos.diff().abs()*0.0004
        for a_,b_ in [("2000","2012"),("2013","2026")]:
            x=g[a_:b_]; print(f"  z>{th} (L{L}) {a_}-{b_}: {((1+x).prod()**(252/len(x))-1):+.1%}/yr, in {(pos[a_:b_]!=0).mean():.0%} of days",end=" |")
        print()
        break
print("=== 4. RSI2 SPY exit variants (training-period choice) ===")
p,_=signals("SPY"); r2=rsi(p); up=p>p.rolling(200).mean()
for nm,ex in [("exit >5d avg (current)",p>p.rolling(5).mean()),("exit RSI2>70",r2>70),("exit close>prior high",p>F["SPY"]["high"].reindex(p.index).shift(1)*(F["SPY"]["adj"]/F["SPY"]["close"]).reindex(p.index)),("exit >10d avg",p>p.rolling(10).mean())]:
    pos=stateful((r2<10)&up,ex); rr=p.pct_change(); ps_=pos.shift(1)
    st=[(rr[a_:b_][ps_[a_:b_]>0].mean()*1e4,(ps_[a_:b_]>0).mean()) for a_,b_ in [("2000","2012"),("2013","2026")]]
    print(f"  {nm:24s} train {st[0][0]:+.0f}bp/day in {st[0][1]:.0%} | test {st[1][0]:+.0f}bp/day in {st[1][1]:.0%}")
