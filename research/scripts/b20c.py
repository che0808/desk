exec(open("b12b.py").read().split('def rep(')[0])
import os
R20=pd.read_pickle("ext/b20_core.pkl")
for nm in ["base (all 31 streams)","(b) top-5 + SPY/QQQ 200d trend"]:
    c=R20[nm].reindex(idx).fillna(0); r=mix3([c,btc,dip_res],[0.6,0.25,0.15])
    a=m2(r,"2015","2020"); b=m2(r,"2021","2026-11"); cc=m2(r,"2015","2026-11")
    full=R20[nm]["2002":"2026-11"]; s=spy.reindex(full.index).fillna(0); bq=(full.rolling(63).cov(s)/s.rolling(63).var()).quantile(.95)
    e=(1+full).cumprod(); r5=((e/e.shift(1260))**(1/5)-1).dropna()
    print(f"{nm:32s} mix 15-20 {a[0]:5.1%}/DD{a[1]:3.0%}  21-26 {b[0]:5.1%}/DD{b[1]:3.0%}  15-26 {cc[0]:5.1%}/DD{cc[1]:3.0%} | core 5y median {r5.median():.1%}, worst 5y {r5.min():.1%} | -20% day at high exposure: {bq*-20:.0f}% of core")
