"""Batch 35d: pre-registered bond fix on the REAL cores: at each rebalance, if the 2-year Treasury yield (FRED DGS2) is >1.5 points above
a year earlier, give zero weight to bond-heavy streams (TLT, IEF/60-40, HFEA, GEM, Faber GTAA5); the freed weight stays in T-bills.
Usage (scratchpad): python3 b35d.py margin | simple"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
SPREAD=0.03; WFUN=None; LB=252; SKIP=0
fn="crash_m_v7.py" if PART=="margin" else "crash_nm_v7.py"
if PART=="simple": MAXTOT=1.0
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]").replace("w=WFUN(h,live,top)","w=WFUN(h,live,top,i)")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
D2=D2o.copy(); emb2=dict(emb2o)
y2=pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
y2=y2.reindex(dates,method="ffill"); RR=((y2-y2.shift(252))>1.5).fillna(False).values
BOND=[j for j,c in enumerate(cols) if any(k in c for k in ["TLT","60/40","HFEA","GEM","GTAA"])]
print("bond-heavy:",[cols[j] for j in BOND]); print(f"rate-rise flag on {RR.mean():.0%} of days 2002-26",flush=True)
FIX=False
if PART=="simple":
    for c in liquid: D2[c]=lx(c,2); emb2[c]=2
    def base(h,live,top):
        w=np.zeros_like(h); t5=[j for j in top if not (FIX_ON and j in BOND)][:5] if False else top[:5]; w[t5]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
    kw=dict(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
else:
    def base(h,live,top):
        w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=0.1; return w
    kw=dict(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
def WFUN(h,live,top,i):
    w=base(h,live,top)
    if FIX and RR[i]: w[BOND]=0.0
    return w
spd0=spd.copy(); out={}
for oil in [True,False]:
    spd=spd0 if oil else np.zeros(len(spd0),dtype=bool)
    for fx in [False,True]:
        FIX=fx; t=tr4(**kw); k=f"{'oil' if oil else 'NO oil'}{' + bond fix' if fx else ''}"; out[k]=t
        y=(1+t).groupby(t.index.year).prod()-1
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11")
        print(f"{PART:6s} {k:20s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  2022 {y[2022]:+.0%}  2004-06 {((1+t['2004':'2006']).prod())**(1/3)-1:+.0%}/yr",flush=True)
pd.to_pickle(out,f"ext/b35d_{PART}.pkl")
