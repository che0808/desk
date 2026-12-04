exec(open("b12b.py").read().split('def rep(')[0])
R14=pd.read_pickle("ext/b14_core.pkl")
for nm,c in R14.items():
    c=c.reindex(idx).fillna(0); r=mix3([c,btc,dip_res],[0.6,0.25,0.15])
    A=m2(r,"2015","2026-11"); B=m2(r,"2021","2026-11"); C=m2(r,"2015","2020")
    print(f"60/25/15 with {nm:32s} 2015-20 {C[0]:5.1%}/DD{C[1]:3.0%}  2021-26 {B[0]:5.1%}/DD{B[1]:3.0%}  2015-26 {A[0]:5.1%}/DD{A[1]:3.0%}")
