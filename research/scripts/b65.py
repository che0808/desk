"""Batch 65: Version C whole-account numbers with the batch-64 breaker (-25%/10d), 3x dip funds (b49). Usage: python3 b65.py core | mix"""
import sys, numpy as np, pandas as pd
if sys.argv[1]=="core":
    exec(open("b64.py").read().split("for nm,b in")[0])
    t=tr4(lev=1.5,effcap=2.5,brk=(10,0.25),oil_now=True); pd.to_pickle(t,"ext/b65_coreC.pkl")
    for a,b in [("2002","2013"),("2014","2026-11"),("2002","2026-11")]: print(a,b,[f"{v:.1%}" for v in met(t,a,b)])
else:
    _b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
    _c=open("b28.py").read(); exec("def mix_dyn"+_c.split("def mix_dyn")[1].split("scen={")[0])
    cC=pd.read_pickle("ext/b65_coreC.pkl").reindex(idx).fillna(0)
    cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
    def reserve(fund3):
        P=[];E=[]
        for (a,s),(p,pos) in TP.items():
            pos=gate(pos,p); c=cf.reindex(p.index).ffill()
            v={"SPY":"UPRO" if fund3 else "SSO","QQQ":"TQQQ" if fund3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
            P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0004); E.append(pos.shift(1))
        P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
        e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1); return cash+P.sum(axis=1)*sc
    r3=reserve(True)
    bf=btc.copy(); m=bf.index>="2021-01-01"; bf[m]=cash[m]-0.20/252
    def yrs(r): y=(1+r["2015":"2026-11"]).groupby(r["2015":"2026-11"].index.year).prod()-1; return y.min()
    for nm,core,res in [("B (reference)",cB,dip_res),("C, batch-64 breaker",cC,r3)]:
        r,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5"); x=m2(r,"2015","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11")
        print(f"{nm:22s} actual BTC   2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%} worst yr {yrs(r):+.0%}")
        r=mix_dyn(core,bf,res,True)[0]; y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11")
        print(f"{nm:22s} BTC fades 21 (safeguard) 2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
