import numpy as np, pandas as pd
exec(open("infl.py").read().split('print("Inflation-shock')[0])
on=~shock("oil",mi_idx); gld=Rv[:,SN.index("GLD buy&hold")]; gldt=Rv[:,SN.index("GLD + 10-month trend")]
for nm in ["MACHINE vt30","QQQ3x + 200d trend","SPY3x + 10-month trend (monthly check)"]:
    r=Rv[:,SN.index(nm)]
    for l1 in [1,1.5]:
        rr=lambda alt: np.where(on, l1*r-(l1-1)*(cv+0.005/12), alt)
        for altn,alt in [("cash",cv),("gold",gld),("gold trend",gldt)]:
            x=rr(alt); print(f"{nm[:28]:28s} {l1}x calm, {altn:10s} on oil spike: 02-26 {g(x):5.1%} train {g(x,tr):5.1%} test {g(x,te):5.1%} DD {ddf(x):.0%}")
