"""Batch 123: Version C's exposure cap (2.0 / 2.5 current / 3.0, core runs from batch 48) in the whole account with the adopted
55/25/20 split, 3x dip reserve and calendar trades. Pre-registered: change the cap only if the whole account is better in both 2015-20
and 2021-26 with no deeper worst drop and no worse worst year. Usage (scratchpad): python3 b123.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
ex,u=reserve(True); fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
R=pd.read_pickle("ext/b48_core.pkl")
for cap in ("2.0","2.5","3.0"):
    core=R[f"BOOST 3x legs cap {cap}"].reindex(idx).fillna(0)
    rr,_=mixr([core,btc,res],[0.55,0.25,0.20],"band5")
    x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
    c2=m2(core,"2002","2013") if core.index[0]<=pd.Timestamp("2003-01-01") else (np.nan,np.nan)
    print(f"cap {cap}: 2015-20 {x[0]:6.2%}/DD{x[1]:4.1%}  2021-26 {y[0]:6.2%}/DD{y[1]:4.1%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  worst yr {cy.min():+.1%}",flush=True)
for cap in ("2.0","2.5","3.0"):
    c=R[f"BOOST 3x legs cap {cap}"]; a=m2(c,"2002","2013"); b=m2(c,"2014","2026-11")
    print(f"core alone cap {cap}: 2002-13 {a[0]:5.1%}/DD{a[1]:3.0%}  2014-26 {b[0]:5.1%}/DD{b[1]:3.0%}")
