import pandas as pd, numpy as np
O,H,L,C,V=[pd.read_pickle(f"ext/dt/{f}.pkl") for f in ["open","high","low","close","volume"]]
G=pd.read_pickle("ext/dt/group.pkl")
etf=["SPY","QQQ","IWM"]; stk=[c for c in C.columns if c not in etf]
O,H,L,C,V=[x[stk] for x in (O,H,L,C,V)]
pc=C.shift(1)
bad=(O<=0)|(V<=0)|((O==H)&(H==L)&(L==C))|((O/pc-1).abs()>0.6)
O=O.mask(bad); 
gap=O/pc-1; oc=C/O-1; cc=C/pc-1
cost=pd.Series({s:{"sp500":0.0005,"sp400":0.001,"sp600":0.002}[G[s]] for s in stk})
base_oc=oc.mean(axis=1)  # same-day average of all stocks: a null that shares any survivorship bias
def report(nm,ret,ntr,cost_mult=1.0):
    out=[]
    for a,b in [("2000","2012"),("2013","2026")]:
        r=ret[a:b].fillna(0); n=ntr[a:b]
        yrs=len(r)/252; cagr=(1+r).prod()**(1/yrs)-1
        eq=(1+r).cumprod(); dd=(1-eq/eq.cummax()).max()
        out.append(f"{cagr:6.1%}/DD{dd:4.0%} ({n.sum()/yrs:5.0f} tr/yr)")
    print(f"{nm:52s} train {out[0]}  test {out[1]}",flush=True)
def daily(mask,side,hold=oc,cmul=2.0):
    # equal weight across triggered trades each day; 2 crossings x cost x cmul (gap days have wide spreads)
    net=(side*hold-cost[hold.columns]*2*cmul).where(mask)
    return net.mean(axis=1).fillna(0), mask.sum(axis=1)
print("=== A/B: GAP trades, open->close, costs x2 for wide gap-day spreads ===")
for g in [0.02,0.04,0.06,0.10]:
    for grp in ["sp500","sp600"]:
        cols=[s for s in stk if G[s]==grp]
        dn=(gap[cols]<-g); up=(gap[cols]>g)
        report(f"{grp} gap DOWN >{g:.0%}: buy open, sell close (fade)",*daily(dn,1,oc[cols]))
        report(f"{grp} gap UP >{g:.0%}: buy open, sell close (gap&go)",*daily(up,1,oc[cols]))
        report(f"{grp} gap UP >{g:.0%}: short open, cover close (fade)",*daily(up,-1,oc[cols]))
print("=== Stocks in play: gap >4% AND yesterday's volume > 2x its 50d avg ===")
rv=(V/V.rolling(50).mean()).shift(1)
for grp in ["sp500","sp400","sp600"]:
    cols=[s for s in stk if G[s]==grp]
    report(f"{grp} in-play gap UP: long open->close",*daily((gap[cols]>0.04)&(rv[cols]>2),1,oc[cols]))
    report(f"{grp} in-play gap DOWN: short open->close",*daily((gap[cols]<-0.04)&(rv[cols]>2),-1,oc[cols]))
print("=== D: short-term reversal, buy biggest 1-day losers at close, sell next close ===")
nx=cc.shift(-1)  # next day close->close
ma200=C.rolling(200).mean()
for grp in ["sp500","sp600"]:
    cols=[s for s in stk if G[s]==grp]
    rk=cc[cols].rank(axis=1)
    for k in [5,10]:
        m=rk<=k
        report(f"{grp} 1-day reversal: {k} worst losers, hold 1 day",*daily(m,1,nx[cols],cmul=1.0))
        report(f"{grp}   ...only if above 200-day avg",*daily(m&(C[cols]>ma200[cols]),1,nx[cols],cmul=1.0))
    report(f"{grp} overnight reversal: worst 10 by open->close, hold close->next open",*daily(oc[cols].rank(axis=1)<=10,1,(O.shift(-1)/C-1)[cols],cmul=1.0))
