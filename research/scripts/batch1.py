exec(open("scripts/crash.py").read().split("def evalcfg")[0])
Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True)
# ---- 1. validate 2x approximation: real SSO/QLD vs simulated 2x from SPY/QQQ (lt_engine lev) ----
from lt_engine import lev, R as ER
for real,base_ in [("SSO","SPY"),("QLD","QQQ")]:
    sim2=lev(base_,2); rr=Y[real].pct_change()
    ix=sim2.dropna().index.intersection(rr.dropna().index); ix=ix[ix>="2007-01-01"]
    a=(1+sim2[ix]).prod()**(252/len(ix))-1; b=(1+rr[ix]).prod()**(252/len(ix))-1
    print(f"[1] {real}: real {b:.1%}/yr vs simulated 2x {a:.1%}/yr ({ix[0].year}-{ix[-1].year}), daily corr {sim2[ix].corr(rr[ix]):.3f}")
# 2/3 x 3x-stream approximation vs exact 2x for SPY 200d trend
ex2=D["SPY2x + 200d trend"]; ap=(2/3)*D["SPY3x + 200d trend"]+(1/3)*cs
print(f"    approx(2/3 of 3x stream) vs exact 2x stream, SPY 200d trend: {((1+ap['2002':]).prod()**(252/len(ap['2002':]))-1):.1%} vs {((1+ex2['2002':]).prod()**(252/len(ex2['2002':]))-1):.1%}")
