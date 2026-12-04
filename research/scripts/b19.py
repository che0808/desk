exec(open("b12b.py").read().split('def rep(')[0])
R14=pd.read_pickle("ext/b14_core.pkl"); R15=pd.read_pickle("ext/b15_core.pkl")
nm_core=R14["liquid 2x only, thin stay 1x"].reindex(idx).fillna(0)
bo_core=R15["B. SPY/QQQ streams 3x + 3x streams kept 3x, cap 2.5"].reindex(idx).fillna(0)
V={"MARGIN 70 core/30 BTC + dip trio": mix(cm_,btc,0.3)+tg,
   "NO-MARGIN 60/25/15": mix3([nm_core,btc,dip_res],[0.6,0.25,0.15]),
   "NO-MARGIN BOOST 60/25/15": mix3([bo_core,btc,dip_res],[0.6,0.25,0.15]),
   "MARGIN, BTC edge gone (core only)": cm_}
spy_=spy
def aftertax(r,st,lt_frac=0.0,lt=0.15):
    r=r["2015":"2026-11"]; yr=(1+r).groupby(r.index.year).prod()-1; v=1.0; carry=0.0
    for g in yr:
        gain=v*g; base=gain+carry
        if base>0: v=v+gain-base*((1-lt_frac)*st+lt_frac*lt); carry=0.0
        else: v=v+gain; carry=base
    return v**(1/(len(r)/252))-1
def spy_at(r,div=0.014,lt=0.15,liquidate=True):
    r=r["2015":"2026-11"]; yrs=len(r)/252; v=(1+r).prod(); v_div=v*(1-div*lt)**yrs    # dividend tax drag
    basis=1.0; v_end=v_div-(v_div-basis)*lt if liquidate else v_div
    return v_end**(1/yrs)-1
print(f"{'2015-26 (USD, federal only, illustrative)':40s} {'pre-tax':>8s} {'IRA/Roth':>9s} {'tax 24% ST':>11s} {'tax 32% ST':>11s} {'32%, 30% LT':>12s}")
for k,r in V.items():
    pre=m2(r,"2015","2026-11")[0]
    ira="  n/a" if "MARGIN" in k and "NO-MARGIN" not in k else f"{pre:8.1%}"
    print(f"{k:40s} {pre:8.1%} {ira:>9s} {aftertax(r,0.24):11.1%} {aftertax(r,0.32):11.1%} {aftertax(r,0.32,0.3):12.1%}")
pre=m2(spy_,"2015","2026-11")[0]
print(f"{'SPY buy & hold (sold at end, 15% LT)':40s} {pre:8.1%} {pre:9.1%} {spy_at(spy_):11.1%} {spy_at(spy_):11.1%} {spy_at(spy_,liquidate=False):12.1%} (last col: not sold)")
for k in ["NO-MARGIN 60/25/15","NO-MARGIN BOOST 60/25/15"]:
    r=V[k]; print(f"{k} 2021-26: pre-tax {m2(r,'2021','2026-11')[0]:.1%}, taxable 32% {aftertax(r['2021':],0.32):.1%}")
