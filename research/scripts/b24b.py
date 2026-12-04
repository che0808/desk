exec(open("b12b.py").read().split('def rep(')[0])
A=pd.read_pickle("ext/b21a.pkl"); c=A["SIMPLE k5 10%/25% (adopted)"].reindex(idx).fillna(0)
X=pd.read_pickle("/home/user/desk/research/ext/b24.pkl"); put=X["put"].reindex(idx).fillna(0)
bench=0.63*spy+(1-0.63)*cash
for nm,parts,ws in [("SIMPLE 60/25/15 (current)",[c,btc,dip_res],[0.6,0.25,0.15]),
                    ("50/25/15 + 10% PUT",[c,btc,dip_res,put],[0.5,0.25,0.15,0.10]),
                    ("60/25/15 with dip reserve's idle cash in PUT",[c,btc,dip_res-cash+put],[0.6,0.25,0.15]),
                    ("50/25/15 + 10% same-beta S&P/T-bill",[c,btc,dip_res,bench],[0.5,0.25,0.15,0.10])]:
    r=mix3(parts,ws); a=m2(r,"2015","2020"); b=m2(r,"2021","2026-11")
    print(f"{nm:46s} 15-20 {a[0]:5.1%}/DD{a[1]:3.0%}  21-26 {b[0]:5.1%}/DD{b[1]:3.0%}")
