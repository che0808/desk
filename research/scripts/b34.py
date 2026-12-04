"""Batch 34: margin core leverage / exposure cap re-check with the 12-month top-5 core.
Usage (scratchpad): python3 b34.py g1 | g2  -> ext/b34_<g>.pkl ;  python3 b34.py report"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
GRID={"g1":[(1.25,2.5),(1.5,2.5),(1.75,2.5)],"g2":[(1.5,2.0),(1.5,3.0),(1.75,3.0)]}
if PART in GRID:
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0
    fn="crash_m_v7.py"
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    def full(h,live,top):
        w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=0.1; return w
    WFUN=full; out={}
    for lev,cap in GRID[PART]:
        out[(lev,cap)]=tr4(lev=lev,effcap=cap,brk=(20,0.25),oil_now=True); print(lev,cap,"done",flush=True)
    pd.to_pickle(out,f"ext/b34_{PART}.pkl")
else:
    R={**pd.read_pickle("ext/b34_g1.pkl"),**pd.read_pickle("ext/b34_g2.pkl")}
    ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=(ff["Mkt-RF"]+ff["RF"])
    def met(r,a,b):
        x=r[a:b]; e=(1+x).cumprod(); y=len(x)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
    print(f"{'lev, cap':12s}{'2002-13':>14s}{'2014-26':>14s}{'2002-26':>14s}{'ratio':>7s}{'2022':>7s}{'worst yr':>9s}{'-20% day':>10s}")
    for k in sorted(R):
        r=R[k]; a=met(r,"2002","2013"); b=met(r,"2014","2026-11"); c=met(r,"2002","2026-11")
        y=(1+r["2002":"2026-11"]).groupby(r["2002":"2026-11"].index.year).prod()-1
        x=pd.concat([r,mk.reindex(r.index)],axis=1).dropna()["2002":]; x.columns=["c","m"]
        beta=(x.c.rolling(60).cov(x.m)/x.m.rolling(60).var()).dropna()
        print(f"{k[0]:.2f}x cap {k[1]:.1f}{a[0]:8.1%}/DD{a[1]:3.0%}{b[0]:8.1%}/DD{b[1]:3.0%}{c[0]:8.1%}/DD{c[1]:3.0%}{c[0]/c[1]:7.2f}{y.loc[2022]:+7.0%}{y.min():+9.0%}{-0.2*beta.quantile(.95):+10.0%}")
