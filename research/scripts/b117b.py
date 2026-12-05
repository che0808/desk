"""Batch 117 part 2: real 2015-26 whole account, Version B 60/25/15 with calendar trades, dip/calendar fund 2x vs 3x."""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
for nm,f3 in [("B, reserve 2x (current)",False),("B, reserve 3x",True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
    rr,_=mixr([cB,btc,res],[0.6,0.25,0.15],"band5")
    x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
    print(f"{nm:24s} 2015-20 {x[0]:6.2%}/DD{x[1]:4.1%}  2021-26 {y[0]:6.2%}/DD{y[1]:4.1%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  worst yr {cy.min():+.1%}",flush=True)
