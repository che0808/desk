exec(open("b11.py").read().split('print("=== 1.')[0])
R=pd.read_pickle("ext/b12_core.pkl"); cnm=R[(1.0,1.5,2.5)].reindex(idx).fillna(0); cm_=R[(9.9,1.5,2.5)].reindex(idx).fillna(0)
cash=cf.reindex(idx).ffill()
def mix3(parts,ws):
    vals=[w for w in ws]; out=[]; tot=1.0
    for t in idx:
        vals=[v*(1+p[t]) for v,p in zip(vals,parts)]; tot=sum(vals); out.append(tot)
        if (t+pd.offsets.BDay(1)).month!=t.month: vals=[tot*w for w in ws]
    return pd.Series(out,index=idx).pct_change().fillna(0)
# dip reserve sleeve: cash that goes into SSO/QLD (2x) when trio fires; trio_gated() is in units of account exposure with cap .5 -> scale to the reserve
tg=trio_gated(w=0.5,cap=0.5)            # excess return per unit of account for 0.5x exposure max
dip_res=cash+tg/0.25                     # a reserve fully deployed in 2x funds = 2x exposure when 1 rule fires... per unit of reserve: 0.5x exposure <-> 0.25 of account in 2x funds
def rep(nm,r):
    A=m2(r,"2015","2026-11"); B=m2(r,"2021","2026-11"); yr=(1+r["2015":"2026-11"]).groupby(r["2015":"2026-11"].index.year).prod()-1
    print(f"{nm:62s} 2015-26 {A[0]:5.1%}/DD{A[1]:3.0%}  2021-26 {B[0]:5.1%}/DD{B[1]:3.0%}  worst yr {yr.min():+.0%}",flush=True)
rep("WITH margin: 70 core / 30 BTC + trio (reference)",mix(cm_,btc,0.3)+tg)
rep("NO margin: 70 core / 30 BTC",mix3([cnm,btc],[0.7,0.3]))
for wc,wb,wd in [(0.60,0.25,0.15),(0.55,0.30,0.15),(0.50,0.30,0.20)]:
    rep(f"NO margin: {wc:.0%} core / {wb:.0%} BTC / {wd:.0%} dip reserve (2x funds)",mix3([cnm,btc,dip_res],[wc,wb,wd]))
rep("NO margin, haircut core -3%/yr: 55/30/15",mix3([cnm-0.03/252,btc,dip_res],[0.55,0.30,0.15]))
