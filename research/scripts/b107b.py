"""Batch 107 part 2: real 2015-26 whole account, turn-of-month window -1..+3 (current) vs -2..+3, both with pre-holiday trades."""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
def flag(ix,ne,hi):
    s=pd.Series(1,index=ix); per=ix.to_period("M")
    return (s.groupby(per).cumcount(ascending=False)<ne)|(s.groupby(per).cumcount()+1<=hi)
phi=preh(idx)&(idx<idx[-1])
print("check: flag(1,3)==tfi:",bool((flag(idx,1,3)==tfi).all()))
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    for nm,tf_ in [("TOM -1..+3 (current)",flag(idx,1,3)),("TOM -2..+3",flag(idx,2,3))]:
        fl=(tf_|phi).astype(float); pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
        print(f"{vn}: {nm:22s} 2015-20 {x[0]:6.2%}/DD{x[1]:3.0%}  2021-26 {y[0]:6.2%}/DD{y[1]:3.0%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  worst yr {cy.min():+.1%}",flush=True)
