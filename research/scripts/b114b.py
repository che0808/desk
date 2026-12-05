"""Batch 114 part 2: real 2015-26 whole account, Version C with calendar trades, core/BTC/reserve splits."""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
ex,u=reserve(True); fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
bf=btc.copy(); bf[idx>="2021"]=cash[idx>="2021"]-0.20/252
for w in [(0.60,0.25,0.15),(0.55,0.25,0.20),(0.50,0.25,0.25)]:
    for bl,b in [("actual BTC",btc),("BTC fades 2021",bf)]:
        rr,_=mixr([cC,b,res],list(w),"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
        print(f"C {w[0]:.0%}/{w[1]:.0%}/{w[2]:.0%} {bl:15s} 2015-20 {x[0]:6.2%}/DD{x[1]:3.0%}  2021-26 {y[0]:6.2%}/DD{y[1]:3.0%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  worst yr {cy.min():+.1%}",flush=True)
