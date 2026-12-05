"""Batch 99: on calendar days (turn-of-month + pre-holiday), the BTC sleeve's idle cash also holds UPRO (C) / SSO (B), on top of the
dip reserve's calendar trades. Pre-registered: better in both halves, worst drop and worst year no more than 1 point worse.
Usage (scratchpad): python3 b99.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
bp=F["BTC-USD"]["adj"]; bw=(sum((bp>bp.rolling(n).mean()).astype(float) for n in (20,50,100))/3).shift(1).reindex(idx).ffill().fillna(0)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
    pb=fl*(1-bw); btc2=btc+pb*(fund-cash)-pb.diff().abs().fillna(0)*0.0004
    for nm,parts in [("calendar trades in dip reserve (option)",[core,btc,res]),("+ BTC sleeve idle cash on calendar days",[core,btc2,res])]:
        rr,_=mixr(parts,[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
        print(f"{vn}: {nm:42s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}  worst yr {cy.min():+.1%}",flush=True)
