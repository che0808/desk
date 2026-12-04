"""Batch 49: put the dip reserve to work harder. Usage (scratchpad): python3 b49.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
def reserve(fund3=False):
    P=[];E=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0004); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1)
    return P.sum(axis=1)*sc, (e*sc).clip(upper=1)
ex2,u=reserve(False); ex3,_=reserve(True)
print(f"check: rebuilt 2x reserve vs dip_res, 2015-26 corr {np.corrcoef((cash+ex2)['2015':],dip_res['2015':])[0,1]:.3f}")
print(f"reserve utilisation 2015-26: in a trade on {(u['2015':]>0).mean():.0%} of days, average deployed {u['2015':].mean():.0%}")
def park(core,ex):
    du=u.diff().abs().fillna(0)
    return cash+ex+(1-u)*(core-cash)-du*0.0005
for vn,core in [("B",cB),("C",cC)]:
    V=[("current: 60/25/15, 2x dip funds, idle in T-bills",[0.6,0.25,0.15],cash+ex2),
       ("(b) dip trades in 3x funds (UPRO/TQQQ)",[0.6,0.25,0.15],cash+ex3),
       ("(c) idle reserve parked in the core",[0.6,0.25,0.15],park(core,ex2)),
       ("(a) 'full size' = 30% reserve, idle parked",[0.45,0.25,0.30],park(core,ex2)),
       ("(b)+(c) 3x dip funds, idle parked",[0.6,0.25,0.15],park(core,ex3)),
       ("reference: no dip sleeve, 75/25",[0.75,0.25,0.0],cash)]
    for nm,ws,res in V:
        r,_=mixr([core,btc,res],ws,"band5")
        x=m2(r,"2015","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11")
        print(f"{vn}: {nm:48s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
# pre-2000: RSI(2)<10 & above 200d on the S&P since 1928, exit first close above 5-day avg
g=pd.read_pickle("ext/old/GSPC.pkl")["close"] if __import__("os").path.exists("ext/old/GSPC.pkl") else pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]
r=g.pct_change(); d=g.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); rsi=100-100/(1+up/dn)
ent=(rsi<10)&(g>g.rolling(200).mean()); ma5=g.rolling(5).mean(); pos=pd.Series(0,index=g.index); inpos=False
for i,t in enumerate(g.index):
    if inpos and g.iloc[i]>ma5.iloc[i]: inpos=False
    elif not inpos and ent.iloc[i]: inpos=True
    pos.iloc[i]=int(inpos)
dr=(pos.shift(1)*r).fillna(0); days=pos.shift(1).fillna(0)
for a,b in [("1929","1959"),("1960","1989"),("1990","2026")]:
    x=dr[a:b]; n=days[a:b]; trades=(pos[a:b].diff()==1).sum()
    avg=x[n>0].mean(); ann=x.sum()/((len(x))/252)
    print(f"S&P RSI(2) {a}-{b}: {trades:4d} trades, in market {n.mean():.0%} of days, avg day in trade {avg*1e4:+.1f} bp vs all days {r[a:b].mean()*1e4:+.1f} bp; 1x edge {ann:+.1%}/yr of exposure-time... 2x {2*ann:+.1%} 3x {3*ann:+.1%} (price only)")
