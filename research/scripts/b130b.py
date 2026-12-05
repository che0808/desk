"""Batch 130 part 2: whole Version C account (55/25/20, calendar trades) 2015-26 with the oil-on vs oil-off core from b130.py."""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
ex,u=reserve(True); fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
R=pd.read_pickle("ext/b130_core.pkl"); bf=btc.copy(); bf[idx>="2021"]=cash[idx>="2021"]-0.20/252
for nm in R.columns:
    core=R[nm].reindex(idx).fillna(0)
    for bl,b in [("actual BTC",btc),("BTC fades 2021",bf)]:
        rr,_=mixr([core,b,res],[0.55,0.25,0.20],"band5"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
        z=m2(rr,"2015","2026-11"); e=(1+rr["2021-11":"2023-06"]).cumprod()
        print(f"C account, core {nm:8s} {bl:15s} 2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  2022 {cy[2022]:+.1%}  2021-11..2023-06 drop {(1-e/e.cummax()).max():.0%}  worst yr {cy.min():+.1%} ({cy.idxmin()})",flush=True)
