exec(open("b12b.py").read().split('def rep(')[0])
M=pd.read_pickle("ext/b25_margin.pkl"); S=pd.read_pickle("ext/b25_simple.pkl")
sl={k:pd.read_pickle(f"ext/b25_sl_{k}.pkl") for k in ["baseline","2x","5x","BTC"]}
def acct(core_m,core_s,b_,t_):
    mg=mix(core_m.reindex(idx).fillna(0),b_,0.3)+t_
    nm=mix3([core_s.reindex(idx).fillna(0),b_,cash+t_/0.25],[0.6,0.25,0.15])
    return mg,nm
def fmt(r): return f"15-20 {m2(r,'2015','2020')[0]:5.1%}  21-26 {m2(r,'2021','2026-11')[0]:5.1%}/DD{m2(r,'2021','2026-11')[1]:3.0%}"
for nm,km,ks,sk in [("baseline","margin cost x1","simple cost x1","baseline"),("2x costs everywhere","margin cost x2","simple cost x2","2x"),
                    ("5x costs everywhere","margin cost x5","simple cost x5","5x"),
                    ("late: core stale 1d, BTC 1d late, dip next open","margin cost x1 + 1-day-stale signals","simple cost x1 + 1-day-stale signals","BTC")]:
    mg,nm_=acct(M[km],S[ks],*sl[sk]); print(f"{nm:48s} MARGIN {fmt(mg)} | NO-MARGIN SIMPLE {fmt(nm_)}",flush=True)
MC=pd.read_pickle("ext/b25_mc.pkl")
for sk,runs in MC.items():
    a=[];b=[]
    for b_,t_ in runs:
        mg,nm_=acct(M["margin cost x1"],S["simple cost x1"],b_,t_); a.append(m2(mg,"2021","2026-11")[0]); b.append(m2(nm_,"2021","2026-11")[0])
    print(f"skip {sk:.0%} of dip trades & BTC switches (200 runs), 2021-26: MARGIN median {np.median(a):.1%} 5th pct {np.percentile(a,5):.1%} | NO-MARGIN SIMPLE median {np.median(b):.1%} 5th pct {np.percentile(b,5):.1%}")
