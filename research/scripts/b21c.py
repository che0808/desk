exec(open("b12b.py").read().split('def rep(')[0])
A=pd.read_pickle("ext/b21a.pkl"); B=pd.read_pickle("ext/b21b.pkl")
for nm,c,ws in [("SIMPLE no-margin 60/25/15",A["SIMPLE k5 10%/25% (adopted)"],[0.6,0.25,0.15]),("SIMPLE+BOOST no-margin 60/25/15",A["SIMPLE + BOOST cap 2.5"],[0.6,0.25,0.15])]:
    ci=c.reindex(idx).fillna(0); r=mix3([ci,btc,dip_res],ws)
    a=m2(r,"2015","2020"); b=m2(r,"2021","2026-11"); full=c["2002":"2026-11"]
    yr=(1+full).groupby(full.index.year).prod()-1; e=(1+full).cumprod(); r5=((e/e.shift(1260))**(1/5)-1).dropna()
    s=spy.reindex(full.index).fillna(0); bq=(full.rolling(63).cov(s)/s.rolling(63).var()).quantile(.95)
    print(f"{nm:32s} mix 15-20 {a[0]:5.1%}/DD{a[1]:3.0%}  21-26 {b[0]:5.1%}/DD{b[1]:3.0%} | core: worst yr {yr.min():+.0%}, 5y median {r5.median():.1%}, P(5y>=20%) {np.mean(r5>=0.2):.0%}, -20% day {bq*-20:.0f}% of core")
