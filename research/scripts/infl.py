import numpy as np, pandas as pd
exec(open("overlay.py").read().split("cols=list(Fe.columns)")[0])
def yoy(s):  # 12m change of monthly series with publication lag, from base dict
    v=pd.to_numeric(pd.read_csv(f"ext/fred_{s}.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill().shift(2); return np.log(v).diff(12)
base=Rv[:,mi]
O,PP,CP=yoy("WTISPLC"),yoy("PPIACO"),yoy("CPIAUCSL")
def shock(rule,idx):
    o,p,c=O.reindex(idx).shift(1),PP.reindex(idx).shift(1),CP.reindex(idx).shift(1)
    flags={"oil":o>0.25,"ppi":p>0.06,"cpi":c>0.045}
    if rule in flags: return flags[rule].fillna(False).values
    n=sum(f.fillna(False).astype(int) for f in flags.values()).values
    return n>=int(rule[-1])
mi_idx=Mx.index; hidx=mk[H].index
sh=lambda r,rf_:(r-rf_).mean()/r.std()*12**.5
def ddf(r): c=np.cumprod(1+r); return (1-c/np.maximum.accumulate(c)).max()
print("Inflation-shock filter (fixed round-number thresholds: oil>+25%, PPI>+6%, CPI>+4.5% yoy). Risk-off = cut exposure.")
print(f"{'rule':10s} {'%off 02-26':>10s} | machine 1.5x/0.5x: train  test   DD  | same-avg constant: train test DD | 1950-01 mkt in/out: CAGR DD  (B&H {g(mkH):.1%} DD {ddf(mkH):.0%})")
for rule in ["oil","ppi","cpi","any1","any2"]:
    off=shock(rule,mi_idx); on=~off
    r,L=levsys(on,1.5,0.5); Lb=L.mean(); rc,_=levsys(np.ones(T,bool),Lb,Lb)
    offH=shock(rule,hidx); rH=np.where(offH,rfH,mkH)
    print(f"{rule:10s} {off.mean():10.0%} | {g(r,tr):27.1%} {g(r,te):6.1%} {ddf(r):4.0%} | {g(rc,tr):22.1%} {g(rc,te):5.1%} {ddf(rc):3.0%} | {g(rH):25.1%} {ddf(rH):3.0%}  off {offH.mean():.0%}")
# best combo going forward: machine + any1 inflation shock, leverage table
print("\nmachine + 'any1' inflation filter, leverage when calm / when shock:")
on=~shock("any1",mi_idx)
for l1,l2 in [(1,0.5),(1.5,0.5),(1.5,0),(2,0.5),(2,0)]:
    r,L=levsys(on,l1,l2); s=pd.Series(r,index=mi_idx); y=(1+s).groupby(s.index.year).prod()-1
    print(f"  {l1}x/{l2}x: 2002-26 {g(r):.1%}  train {g(r,tr):.1%} test {g(r,te):.1%}  DD {ddf(r):.0%}  losing yrs {(y<0).sum()}/25  worst yr {y.min():+.0%}")
pd.to_pickle(shock,"ext/_x.pkl") if False else None
