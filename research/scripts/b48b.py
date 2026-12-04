"""Batch 48b: aggressive SIMPLE core = current rules but SPY/QQQ trend streams in 3x funds (BOOST), exposure caps 2.0/2.5/3.0. Usage: python3 b48b.py core | mix"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART=="core":
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
    fn="crash_nm_v7.py"
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    def WFUN(h,live,top):
        w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
    out={}
    for boost,cap in [(False,2.0),(True,2.0),(True,2.5),(True,3.0)]:
        D2=D2o.copy(); emb2=dict(emb2o)
        for c in liquid:
            L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L); emb2[c]=L
        t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True); nm=f"{'BOOST 3x legs' if boost else 'current 2x'} cap {cap}"; out[nm]=t
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11"); y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
        e=(1+t["2002":]).cumprod(); roll=((e.shift(-1260)/e)**(1/5)-1).dropna()
        print(f"{nm:22s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}  worst yr {y.min():+.0%}  5y>=20% {(roll>=0.2).mean():.0%}",flush=True)
    pd.to_pickle(out,"ext/b48_core.pkl")
else:
    _b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
    R=pd.read_pickle("ext/b48_core.pkl")
    bf=btc.copy(); m=bf.index>="2021-01-01"; bf[m]=cash[m]-0.20/252
    for nm,c in R.items():
        for bl,b in [("actual BTC",btc),("BTC fades 2021",bf)]:
            r,_=mixr([c.reindex(idx).fillna(0),b,dip_res],[0.6,0.25,0.15],"band5")
            x=m2(r,"2015","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11")
            print(f"B, {nm:22s} {bl:15s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
