exec(open("mr_lib.py").read())
exec(open("dt_overlay.py").read().split("rep(\"chosen")[0].replace("Cl=pd.read_pickle","Cl0=pd.read_pickle"))
R=pd.read_pickle("ext/mr_scan.pkl")
eq_assets=["SPY","QQQ","IWM","DIA","MDY","XLK","XLF","XLE","XLV","XLY","XLP","XLI","XLU","XLB","EFA","EEM","VNQ","SMH"]
sel=R[(R.t_tr>2.0)&R.asset.isin(eq_assets)]
print(f"selected on TRAINING only (pre-2013, t>2): {len(sel)} combos:", ", ".join(f"{a}:{s[:18]}" for a,s in zip(sel.asset,sel.sig)))
cash_full=pd.Series([TB.get(d.year,3.7 if d.year>2026 else {1999:4.7,2000:5.8,2001:3.4,2002:1.6,2003:1.0,2004:1.4,2005:3.2,2006:4.8,2007:4.4,2008:1.4,2009:0.15,2010:0.14,2011:0.05,2012:0.09,2013:0.06}.get(d.year,3.7))/100/252 for d in F["SPY"].index],index=F["SPY"].index)
def overlay(sel,w,cap,cost=0.0004):
    parts=[]
    for a,s in zip(sel.asset,sel.sig):
        p,S=signals(a); pos=S[s]; r=p.pct_change()
        parts.append(((pos.shift(1)*(r-cash_full.reindex(r.index).ffill()-0.005/252))-pos.diff().abs()*cost/2).rename(a+s)*w)
    P=pd.concat(parts,axis=1).fillna(0)
    expo=(P!=0).sum(axis=1)*w
    scale=np.minimum(1,cap/expo.replace(0,np.nan)).fillna(1)
    return P.sum(axis=1)*scale, (expo*scale)
for w,cap in [(0.25,1.0),(0.25,1.5),(0.5,1.5),(0.5,2.0)]:
    ov,ex=overlay(sel,w,cap)
    for a,b in [("2000","2012"),("2013","2026")]:
        x=ov[a:b]; yrs=len(x)/252; eqc=(1+x).cumprod()
        print(f"  basket w={w} cap={cap}: {a}-{b} standalone excess return {(1+x).prod()**(1/yrs)-1:5.1%}/yr DD{(1-eqc/eqc.cummax()).max():3.0%}, avg exposure {ex[a:b].mean():.2f}x",flush=True)
    rep(f"chosen + basket w={w} cap={cap}",base+ov.reindex(idx).fillna(0))
rep("chosen + RSI2 SPY 0.5x (current add-on)",base+0.5*rsi2("SPY")[0]) if False else None
rep("chosen (no add-on)",base)
# shuffled-timing null for the best-looking config
ov,ex=overlay(sel,0.25,1.0); rng=np.random.default_rng(1)
spyx=(F["SPY"]["adj"].pct_change()-cash_full-0.005/252).reindex(idx).fillna(0)
e=ex.reindex(idx).fillna(0).values; res=[]
for i in range(200):
    res.append(met(base+pd.Series(np.roll(e,rng.integers(100,len(e)-100)),index=idx)*spyx,"2015","2026-11")[0])
print(f"null for w=0.25 cap=1.0 (same exposure, shuffled timing, SPY): median {np.median(res):.1%} 95th {np.percentile(res,95):.1%}")
pd.to_pickle(sel,"ext/mr_sel.pkl")
