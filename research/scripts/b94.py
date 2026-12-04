"""Batch 94: BTC sleeve weight 15-35% (dip reserve fixed at 15%, core takes the rest), actual BTC and a BTC-fade case
(T-bills -20%/yr from 2021, as in PLAYBOOK). B and C with the calendar trades. Usage (scratchpad): python3 b94.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi)
bf=btc.copy(); bf[idx>="2021"]=cash[idx>="2021"]-0.20/252
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    pos=fl.astype(float)*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
    for wb in [0.15,0.20,0.25,0.30,0.35]:
        ws=[0.85-wb,wb,0.15]
        rr,_=mixr([core,btc,res],ws,"band5"); rf_,_=mixr([core,bf,res],ws,"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); f=m2(rf_,"2021","2026-11")
        cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
        print(f"{vn}: BTC {wb:.0%} (core {0.85-wb:.0%})  2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  | BTC fades 2021-26 {f[0]:5.1%}/DD{f[1]:3.0%}  worst yr {cy.min():+.0%}",flush=True)
