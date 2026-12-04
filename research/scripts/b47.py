"""Batch 47: execution realism. Current cores (4 tranches) with 2x/3x trading costs and borrow spread, and a 1-day execution delay
(ranking, oil filter, oil exit and breaker all act one day later). Usage (scratchpad): python3 b47.py margin | simple"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
SPREAD=0.03; WFUN=None; LB=252; SKIP=0; DELAY=0; CX=0.0005
fn="crash_m_v7.py" if PART=="margin" else "crash_nm_v7.py"
if PART=="simple": MAXTOT=1.0
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
core=open(fn).read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")
reps=[("0.0005*h.sum()","CX*h.sum()"),
      ("spd[min(i+1,n-1)]","spd[min(i+1-DELAY,n-1)]"),
      ("halted=False\n","halted=False; pend=False\n"),
      ("            if eq/max(hist[-N-1:])-1<-X:","            trg=eq/max(hist[-N-1:])-1<-X\n            fire=(pend if DELAY else trg); pend=trg\n            if fire:"),
      ("loan=0.0; cp=1.0;","loan=0.0; cp=1.0; pend=False;")]
for a,b in reps:
    assert a in core,a; core=core.replace(a,b)
src=src.replace(f'open("{fn}").read()',"CORE").replace("spd[i] and not spd[i-1]","spd[i-DELAY] and not spd[i-1-DELAY]").replace("0.0005*h.sum()","CX*h.sum()")
assert "spd[i-DELAY]" in src
CORE=core; exec(src)
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
D2=D2o.copy(); emb2=dict(emb2o)
if PART=="simple":
    for c in liquid: D2[c]=lx(c,2); emb2[c]=2
    def WFUN(h,live,top):
        w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
    kw=dict(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
else:
    def WFUN(h,live,top):
        w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=0.1; return w
    kw=dict(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
out={}
for nm,m,d in [("base (as assumed)",1,0),("2x costs",2,0),("3x costs",3,0),("1-day delay",1,0+1),("2x costs + 1-day delay",2,1),("3x costs + 1-day delay",3,1)]:
    SPREAD=0.03*(1+0.5*(m-1)); CX=0.0005*m; DELAY=d; SKIP=d
    t=tr4(**kw,cost=0.001*m); out[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"{PART:6s} {nm:24s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
pd.to_pickle(out,f"ext/b47_{PART}.pkl")
