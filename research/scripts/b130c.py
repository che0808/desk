"""Batch 130 part 3: Version B core (2x legs, cap 2.0) oil on vs off, and whole B account (60/25/15, calendar trades in SSO)."""
import numpy as np, pandas as pd
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
def WFUN(h,live,top):
    w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
D2=D2o.copy(); emb2=dict(emb2o)
for c in liquid: D2[c]=lx(c,2); emb2[c]=2
out={}; spd0=spd.copy()
out["oil on"]=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
spd=np.zeros_like(spd0) if isinstance(spd0,np.ndarray) else spd0*False
out["oil off"]=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=False)
spd=spd0
for nm,t in out.items():
    y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1; a=met(t,"2002","2026-11")
    print(f"B core {nm}: 2002-26 {a[0]:5.1%}/DD{a[1]:3.0%}  2008 {y[2008]:+.0%}  2022 {y[2022]:+.0%}")
idx_core=out
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
ex,u=reserve(False); fund=F["SSO"]["adj"].pct_change().reindex(idx).fillna(0)
pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
for nm,t in idx_core.items():
    rr,_=mixr([t.reindex(idx).fillna(0),btc,res],[0.60,0.25,0.15],"band5"); cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1); z=m2(rr,"2015","2026-11")
    print(f"B account core {nm}: 2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  2022 {cy[2022]:+.1%}")
