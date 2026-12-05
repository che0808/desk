"""Batch 135: does the vol-target leverage (Lvt x 1.5) ever bind for the no-margin B/C cores, in the backtest and in the live formula?"""
import numpy as np, pandas as pd
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0; LOG=[]
fn="crash_nm_v7.py"
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
src=src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]").replace("            tot=min(tot,MAXTOT)","            LOG.append((dates[i],Lvt*lev,effcap/max(1e-9,(w*ev).sum()) if effcap else 9));tot=min(tot,MAXTOT)")')
exec(src)
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
def WFUN(h,live,top):
    w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
for vn,boost,cap in [("B",False,2.0),("C",True,2.5)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid:
        L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L); emb2[c]=L
    LOG.clear(); t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True)
    X=pd.DataFrame(LOG,columns=["d","lvt","capx"]); bind=X.lvt<np.minimum(1,X.capx)
    print(f"{vn}: rebalances {len(X)}; Lvt*1.5 below min(1, cap limit) in {bind.mean():.1%} of them; min Lvt*1.5 {X.lvt.min():.2f}; cap limit<1 in {(X.capx<1).mean():.1%}; median cap limit {X.capx.median():.2f}")
    if bind.any(): print("   dates where vol target bound:", sorted(set(X.d[bind].dt.strftime('%Y-%m'))))
print("--- effect of dropping the vol target (vt=99 -> Lvt=2 always, so only the cap and the 100% limit apply) ---")
for vn,boost,cap in [("B",False,2.0),("C",True,2.5)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid:
        L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L); emb2[c]=L
    for nm,vt in [("vol target 30% (backtest)",0.30),("no vol target (= live in practice)",99)]:
        LOG.clear(); t=tr4(lev=1.5,vt=vt,effcap=cap,brk=(20,0.25),oil_now=True)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
        print(f"{vn}: {nm:36s} 02-13 {a[0]:5.2%}/DD{a[1]:3.0%}  14-26 {b[0]:5.2%}/DD{b[1]:3.0%}  all {c[0]:5.2%}/DD{c[1]:3.0%}",flush=True)
