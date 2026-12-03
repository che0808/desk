import numpy as np, pandas as pd
exec(open("mega3.py").read().split("# exhaustive")[0].replace("for L in [1,1.5,2,2.5]","for L in []"))
v=Fe["DCOILWTICO|chg12"].values
sys_={"SPY (S&P 500)":Mx["SPY buy&hold"].values,"Best system (no oil filter)":base}
for q in [.5,.65,.8]:
    on=v<np.quantile(v[tr],q)
    for l1,l2 in [(1.5,.5),(2,.5)]:
        sys_[f"Oil filter {l1}x/{l2}x q{q}"]=levsys(on,l1,l2)[0]
idx=Mx.index
def dca(r):
    r=pd.Series(r,index=idx)["2020-01":"2026-11"]; bal=1000.0; put=1000.0; peak=0; worst=0
    for t,ret in r.items():
        mondays=pd.date_range(t.replace(day=1),t,freq="W-MON"); n=len(mondays); dim=t.day
        bal*= (1+ret)
        for d in mondays:                     # each weekly $100 earns the rest of the month
            frac=(dim-d.day+1)/dim; bal+=100*(1+ret)**frac; put+=100
        peak=max(peak,bal); worst=max(worst,1-bal/peak)
    return put,bal,worst
for k,r in sys_.items():
    p,b,w=dca(r); print(f"{k:32s} put in ${p:,.0f}  ->  ${b:,.0f}   profit ${b-p:,.0f}   worst drop {w:.0%}")
