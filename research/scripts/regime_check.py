import numpy as np, pandas as pd
exec(open("regime.py").read().split("rows = []")[0])
exec(open("regime.py").read().split("# ----")[1].split('print("\\n\\nPART 2')[0].replace("-"*83,""))
def strat(sym, kind):
    c=C[sym]; r=c.pct_change(); vol=r.rolling(20).std()*np.sqrt(252); up=c>c.rolling(200).mean(); hv=vol>vol.rolling(252).median()
    if kind=="bh": w=pd.Series(1.0,index=c.index)
    elif kind=="regime": w=pd.Series(np.select([up&~hv,up&hv,~up&(rsi(c)<10)],[2.0,1.0,1.0],0.0),index=c.index)
    elif kind=="voltgt": w=(0.15/vol).clip(upper=1.0)
    return backtest(sym,w.fillna(0))
print(f"{'':<6}{'B&H train/test Sharpe':>24}{'Regime train/test':>20}{'VolTgt train/test':>20}{'Regime test CAGR vs B&H':>26}{'Regime test DD vs B&H':>24}")
wins={"regime":[0,0],"voltgt":[0,0]}
for s in ["IWM","DIA","XLK","XLF","XLE","XLV","XLY","XLP","XLI","XLU","XLB"]:
    res={k:(metrics(strat(s,k)[:SPLIT]),metrics(strat(s,k)[SPLIT:])) for k in ["bh","regime","voltgt"]}
    for k in wins:
        wins[k][0]+=res[k][0][2]>res["bh"][0][2]; wins[k][1]+=res[k][1][2]>res["bh"][1][2]
    b,g,v=res["bh"],res["regime"],res["voltgt"]
    print(f"{s:<6}{b[0][2]:>12.2f}/{b[1][2]:<10.2f}{g[0][2]:>9.2f}/{g[1][2]:<9.2f}{v[0][2]:>9.2f}/{v[1][2]:<9.2f}{g[1][0]:>12.1%} vs {b[1][0]:<9.1%}{g[1][1]:>11.1%} vs {b[1][1]:.1%}")
for k,(a,b) in wins.items(): print(f"{k}: beat B&H Sharpe in train {a}/11, in test {b}/11")
