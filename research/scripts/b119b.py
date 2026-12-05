"""Batch 119 part 2: real 2015-26 account, Version C 55/25/20 with calendar trades; rule C (Monday) at full vs half size."""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
def reserveW(fund3,wc):
    P=[];E=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p)*(wc if s.startswith("Monday") else 1.0); c=cf.reindex(p.index).ffill()
        v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0004); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1)
    return P.sum(axis=1)*sc, (e*sc).clip(upper=1)
fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
for nm,wc in [("rule C full size (current)",1.0),("rule C half size",0.5)]:
    ex,u=reserveW(True,wc); pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
    rr,_=mixr([cC,btc,res],[0.55,0.25,0.20],"band5")
    x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
    print(f"{nm:28s} 2015-20 {x[0]:6.2%}/DD{x[1]:4.1%}  2021-26 {y[0]:6.2%}/DD{y[1]:4.1%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  worst yr {cy.min():+.1%}",flush=True)
