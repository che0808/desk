"""Batch 105: in Version C, run the US-only dip rule B (QQQ IBS) in 2x QLD instead of 3x TQQQ (risk control), rest unchanged.
Pre-registered: adopt only if worst drop AND worst year improve by >=1 point while 2015-26 CAGR falls by <0.5 point. Usage: python3 b105.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
print("TP keys:",list(TP.keys()))
def reserve2(fund3, two_for=()):
    P=[];E=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        f3=fund3 and (a,s) not in two_for
        v={"SPY":"UPRO" if f3 else "SSO","QQQ":"TQQQ" if f3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0004); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1)
    return P.sum(axis=1)*sc, (e*sc).clip(upper=1)
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
qk=[k for k in TP if k[0]=="QQQ"]
for nm,two in [("C current (all 3x)",()),("C, rule B in 2x QLD",tuple(qk))]:
    ex,u=reserve2(True,two); pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
    rr,_=mixr([cC,btc,res],[0.6,0.25,0.15],"band5")
    x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
    print(f"{nm:26s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.2%}/DD{z[1]:4.1%}  worst yr {cy.min():+.2%}",flush=True)
