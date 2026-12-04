"""Batch 88: cost and timing stress for the optional calendar trades (turn-of-month + pre-holiday) with the idle dip reserve.
Costs 4 (baseline), 10 and 20 bp per side; and trades entered one day late. Usage (scratchpad): python3 b88.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi)
late=fl.shift(1,fill_value=False)&~fl.shift(-1,fill_value=False)|(fl&fl.shift(1,fill_value=False))   # skip each run's first day
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    rows=[("current reserve",cash+ex)]
    for nm,flag,c in [("+ calendar, 4bp/side",fl,0.0004),("+ calendar, 10bp/side",fl,0.0010),("+ calendar, 20bp/side",fl,0.0020),("+ calendar, entered a day late, 4bp",late,0.0004)]:
        pos=flag.astype(float)*(1-u)
        rows.append((nm,cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*c))
    for nm,res in rows:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:36s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
print(f"calendar trades per year: {(fl.astype(int).diff()==1).sum()/((idx[-1]-idx[0]).days/365.25):.1f}")
