"""Batch 110: Version C holds both trend legs (S&P and Nasdaq) in 3x funds. Is 3x worth it on the Nasdaq leg, the more volatile one?
Part 1: 200-day trend on the Nasdaq Composite (1971+) and S&P (1950+, Fama-French market), 2x vs 3x, by era.
Part 2: 2002-26 core sim with only one leg in 3x (SPY 3x/QQQ 2x, SPY 2x/QQQ 3x) vs both, then the 2015-26 whole account.
Pre-registered: a split is adopted only if (1) the 2x leg beat 3x in its own index in at least 2 of 3 eras since 1972, and (2) the C core is
no more than 0.5 point/yr worse in both 2002-13 and 2014-26 with a drawdown at least 2 points smaller. Usage: python3 b110.py [1|2]"""
import sys, numpy as np, pandas as pd
P=sys.argv[1] if len(sys.argv)>1 else "1"
if P=="1":
    def run(r,c,pos,L,fee=0.0095,cost=0.001):
        f=L*r-(L-1)*(c+0.004/252)-fee/252; return pos*f+(1-pos)*c-pos.diff().abs().fillna(0)*cost
    def met(x): q=(1+x).cumprod(); return (q.iloc[-1]**(252/len(x))-1,(1-q/q.cummax()).max())
    ff=pd.read_pickle("/home/user/desk/research/ext/F-F_Research_Data_Factors_daily.pkl")
    for nm,f in [("Nasdaq Composite","IXIC"),("S&P 500","GSPC")]:
        p=pd.read_pickle(f"/home/user/desk/research/ext/old/{f}.pkl")["close"]["1945":]; p=p[p.index.dayofweek<5]
        rf=ff["RF"].reindex(p.index).ffill().fillna(0)
        r=p.pct_change().fillna(0)+(0.01/252 if f=="IXIC" else 0.02/252)       # rough dividend add-back (price index)
        if f=="GSPC": r=(ff["Mkt-RF"]+ff["RF"]).reindex(p.index).fillna(0)
        pos=(p>p.rolling(200).mean()).astype(float).shift(1).fillna(0)
        print(nm+": 200-day trend, CAGR/worst drop")
        for a,b in [("1972","1989"),("1990","2009"),("2010","2026")]:
            print(f"  {a}-{b}: "+"  ".join(f"{L}x {met(run(r,rf,pos,L)[a:b])[0]:5.1%}/DD{met(run(r,rf,pos,L)[a:b])[1]:3.0%}" for L in (1,2,3)))
else:
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
    fn="crash_nm_v7.py"
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    def WFUN(h,live,top):
        w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
    out={}
    for nm,pref in [("both 3x (current C)",("SPY","QQQ")),("SPY 3x, QQQ 2x",("SPY",)),("SPY 2x, QQQ 3x",("QQQ",))]:
        D2=D2o.copy(); emb2=dict(emb2o)
        for c in liquid:
            L=3 if (c in spyqqq and c.startswith(pref)) else 2; D2[c]=lx(c,L); emb2[c]=L
        t=tr4(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True); out[nm]=t
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11"); y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
        print(f"core {nm:22s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {y.min():+.0%}",flush=True)
    pd.to_pickle(out,"ext/b110_core.pkl")
