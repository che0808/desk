"""Batch 46: timing luck. Run the current cores with ONE rebalance day (offset -20..0 trading days from month end) to see how much results depend on the day picked; compare with the 4-tranche average and an 8-tranche version.
Usage (scratchpad): python3 b46.py margin | simple"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
SPREAD=0.03; WFUN=None; LB=252; SKIP=0
fn="crash_m_v7.py" if PART=="margin" else "crash_nm_v7.py"
if PART=="simple": MAXTOT=1.0
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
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
def one(o): return sim2(Dm=D2,embm=emb2,reb=[min(n-2,max(261,i+o)) for i in me],**kw)
def avg(offs):
    eqs=[(1+one(o)).cumprod() for o in offs]; return (sum(eqs)/len(eqs)).pct_change().fillna(0)
P=[("2002","2013"),("2014","2026-11"),("2002","2026-11")]
rows=[]; out={}
for o in range(-20,1):
    t=one(o); out[o]=t; r=[met(t,a,b) for a,b in P]; rows.append([o]+[x for y in r for x in y[:2]])
    print(f"{PART} offset {o:+3d}  02-13 {r[0][0]:5.1%}/DD{r[0][1]:3.0%}  14-26 {r[1][0]:5.1%}/DD{r[1][1]:3.0%}  all {r[2][0]:5.1%}/DD{r[2][1]:3.0%}",flush=True)
R=pd.DataFrame(rows,columns=["o","r1","d1","r2","d2","r3","d3"])
for c in ["r1","r2","r3","d3"]:
    print(f"{PART} single-day {c}: worst {R[c].min():5.1%}  median {R[c].median():5.1%}  best {R[c].max():5.1%}")
for nm,offs in [("4 tranches (current)",(-15,-10,-5,0)),("8 tranches",(-17,-15,-12,-10,-7,-5,-2,0)),("2 tranches",(-10,0))]:
    t=avg(offs); out[nm]=t; r=[met(t,a,b) for a,b in P]
    print(f"{PART} {nm:22s} 02-13 {r[0][0]:5.1%}/DD{r[0][1]:3.0%}  14-26 {r[1][0]:5.1%}/DD{r[1][1]:3.0%}  all {r[2][0]:5.1%}/DD{r[2][1]:3.0%}",flush=True)
pd.to_pickle(out,f"ext/b46_{PART}.pkl")
