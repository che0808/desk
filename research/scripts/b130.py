"""Batch 130: stress test - crashes WITHOUT an oil spike. The oil filter happened to put the core in cash in 2008 and 2022.
Version C core (3x SPY/QQQ legs, cap 2.5, breaker -25%/20d, 200-day legs) rerun 2002-26 with the oil filter switched off,
to show what 2008 and 2022 would have done if oil had not spiked first. Honesty check, not a candidate. Usage (scratchpad): python3 b130.py"""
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
for c in liquid:
    L=3 if c in spyqqq else 2; D2[c]=lx(c,L); emb2[c]=L
out={}
spd0=spd.copy()
out["oil on"]=tr4(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
spd=np.zeros_like(spd0) if isinstance(spd0,np.ndarray) else spd0*False
out["oil off"]=tr4(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=False)
spd=spd0
pd.DataFrame(out).to_pickle("ext/b130_core.pkl")
for nm,t in out.items():
    y=(1+t["2002":]).groupby(t["2002":].index.year).prod()-1
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11")
    print(f"C core, {nm:8s}: 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  | 2008 {y[2008]:+.0%}  2020 {y[2020]:+.0%}  2022 {y[2022]:+.0%}  worst yr {y.min():+.0%} ({y.idxmin()})")
    for a_,b_ in [("2007-06","2009-12"),("2020-01","2020-12"),("2021-11","2023-06")]:
        e=(1+t[a_:b_]).cumprod(); print(f"     worst drop {a_}..{b_}: {(1-e/e.cummax()).max():.0%}")
