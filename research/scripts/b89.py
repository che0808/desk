"""Batch 89: dip reserve size (15% vs 20/25/30%) when it also runs the calendar trades.
Pre-2000: B core proxy (b35 'simple + oil') + 2x reserve sim (b87) without BTC (85/15 etc.), monthly rebalance, 1950-2026.
Real: whole account 2015-26 for B and C with the calendar trades. Usage (scratchpad): python3 b89.py"""
import numpy as np, pandas as pd
exec(open("b87.py").read().split("def met(")[0])
core=pd.read_pickle("/home/user/desk/research/ext/b35_proxy.pkl")["simple + oil"]
resv=res["dip rules + calendar trades (2x)"]
j=core.index.intersection(resv.index); core=core[j]; resv=resv[j]
def mixm(parts,ws):
    v=np.array(ws,float); out=[]; ix=parts[0].index; P=np.column_stack([p.values for p in parts])
    me=np.r_[ix[1:].month!=ix[:-1].month,True]
    for i in range(len(ix)):
        v=v*(1+P[i]); out.append(v.sum())
        if me[i]: v=v.sum()*np.array(ws)
    return pd.Series(out,index=ix).pct_change().fillna(0)
def met(x):
    q=(1+x).cumprod(); return f"{q.iloc[-1]**(252/len(x))-1:5.1%}/DD{(1-q/q.cummax()).max():3.0%}"
print("Pre-2000 proxy (B core 2x + reserve 2x with dip+calendar trades, no BTC):")
for w in [0.15,0.20,0.25,0.30]:
    r=mixm([core,resv],[1-w,w])
    print(f"  reserve {w:.0%}: "+"  ".join(f"{a}-{b} {met(r[a:b])}" for a,b in [("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]))
