"""Batch 120: refreshed 'max return' table on the adopted Version C base (3x legs + 3x dip reserve + calendar trades), varying the BTC
and reserve shares. Real 2015-26 account, plus the BTC-fades-from-2021 case. For information; no adoption. Usage (scratchpad): python3 b120.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
ex,u=reserve(True); fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
bf=btc.copy(); bf[idx>="2021"]=cash[idx>="2021"]-0.20/252
for w in [(0.55,0.25,0.20),(0.50,0.30,0.20),(0.45,0.35,0.20),(0.50,0.25,0.25),(0.45,0.30,0.25),(0.40,0.35,0.25),(0.50,0.35,0.15)]:
    rr,_=mixr([cC,btc,res],list(w),"band5"); rf_,_=mixr([cC,bf,res],list(w),"band5")
    x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
    yf=m2(rf_,"2021","2026-11"); cyf=rf_.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
    fin=10000*(1+rr["2015":"2026-11"]).prod()
    print(f"{w[0]:.0%}/{w[1]:.0%}/{w[2]:.0%}: 2015-20 {x[0]:5.1%}  2021-26 {y[0]:5.1%}  2015-26 {z[0]:5.1%} (${fin:,.0f} from $10k)  DD {z[1]:4.1%}  worst yr {cy.min():+.1%} | BTC fades: 2021-26 {yf[0]:5.1%}/DD{yf[1]:4.1%} worst yr {cyf.min():+.1%}",flush=True)
