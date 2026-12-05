"""Batch 126: cost sensitivity of Version C's dip reserve (dip rules + calendar trades, 3x funds), real 2015-26 account 55/25/20.
Cost per side per unit of reserve traded: 4bp (model base), 10, 15, 20, 30bp. Also B (60/25/15, 2x) for reference. Robustness check, no adoption."""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
def reserveK(fund3,k):
    P=[];E=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*k); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1)
    return P.sum(axis=1)*sc, (e*sc).clip(upper=1)
for vn,core,f3,w in [("C",cC,True,[0.55,0.25,0.20]),("B",cB,False,[0.60,0.25,0.15])]:
    fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    rr0,_=mixr([core,btc,cash],w,"band5"); z0=m2(rr0,"2015","2026-11")
    print(f"{vn} reserve in T-bills only           2015-26 {z0[0]:6.2%}/DD{z0[1]:4.1%}")
    for k in [0.0004,0.0010,0.0015,0.0020,0.0030]:
        ex,u=reserveK(f3,k)
        for cal in [False,True]:
            if cal: pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*k
            else: res=cash+ex
            rr,_=mixr([core,btc,res],w,"band5")
            y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
            print(f"{vn} cost {k*1e4:4.0f}bp/side  {'dip + calendar' if cal else 'dip only      '}  2021-26 {y[0]:6.2%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}",flush=True)
