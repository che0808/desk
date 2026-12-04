exec(open("b12b.py").read().split('def rep(')[0])
R15=pd.read_pickle("ext/b15_core.pkl")
A_=R15["A. baseline: liquid 2x (batch 14)"].reindex(idx).fillna(0); B_=R15["B. SPY/QQQ streams 3x + 3x streams kept 3x, cap 2.5"].reindex(idx).fillna(0)
def line(nm,r):
    a=m2(r,"2015","2020"); b=m2(r,"2021","2026-11"); c=m2(r,"2015","2026-11")
    yr=(1+r["2015":"2026-11"]).groupby(r["2015":"2026-11"].index.year).prod()-1
    print(f"{nm:46s} 15-20 {a[0]:5.1%}/DD{a[1]:3.0%}  21-26 {b[0]:5.1%}/DD{b[1]:3.0%}  15-26 {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {yr.min():+.0%}")
for cn,c in [("2x core",A_),("3x SPY/QQQ core",B_)]:
    for wc,wb,wd in [(0.60,0.25,0.15),(0.70,0.20,0.10),(0.75,0.25,0.0)]:
        line(f"{cn} {wc:.0%}/{wb:.0%}/{wd:.0%}",mix3([c,btc,dip_res],[wc,wb,wd]))
    line(f"{cn} 60/25/15, BTC earns only T-bills",mix3([c,cash,dip_res],[0.6,0.25,0.15]))
# bad decade: core 2002-13 with BTC and dip both = T-bills
full=pd.read_pickle("ext/b15_core.pkl")
for nm in ["A. baseline: liquid 2x (batch 14)","B. SPY/QQQ streams 3x + 3x streams kept 3x, cap 2.5"]:
    c=full[nm]["2002":"2013"]; cs_=pd.Series(csv,index=dates)["2002":"2013"] if 'csv' in dir() else None
