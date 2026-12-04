"""Batch 59: add a 4th dip rule, QQQ RSI(2)<10 & above 200-day (exit first close above 5-day avg), via QLD (B) / TQQQ (C).
Independent check: same rule on the Nasdaq Composite 1971-1999 and S&P 1929-89. Usage (scratchpad): python3 b59.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100-100/(1+up/dn)
def rule(p):
    ent=(rsi2(p)<10)&(p>p.rolling(200).mean()); ma5=p.rolling(5).mean(); pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and p.iloc[i]>ma5.iloc[i]: inp=False
        elif not inp and ent.iloc[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index)
for nm,f in [("Nasdaq Composite","IXIC"),("S&P 500","GSPC")]:
    g=pd.read_pickle(f"/home/user/desk/research/ext/old/{f}.pkl")["close"]; r=g.pct_change(); pos=rule(g).shift(1).fillna(0)
    for a,b in ([("1971","1985"),("1986","1999"),("2000","2026")] if f=="IXIC" else [("1929","1959"),("1960","1989"),("1990","2026")]):
        x=r[a:b]; ps=pos[a:b]
        print(f"{nm} {a}-{b}: in trade {ps.mean():.0%} of days, avg day in trade {x[ps>0].mean()*1e4:+.1f} bp vs all days {x.mean()*1e4:+.1f} bp")
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
p,S=signals("QQQ"); TP4=dict(TP); TP4[("QQQ","RSI2<10 & uptrend, exit >5d avg")]=(p,S["RSI2<10 & uptrend, exit >5d avg"])
def reserve(tp,fund3):
    P=[];E=[]
    for (a,s),(p,pos) in tp.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0004); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1)
    return cash+P.sum(axis=1)*sc, (e*sc).clip(upper=1)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    for nm,tp in [("3 rules (current)",TP),("+ QQQ RSI(2) rule",TP4)]:
        res,u=reserve(tp,f3); rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:20s} reserve busy {(u['2015':]>0).mean():.0%}  2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
