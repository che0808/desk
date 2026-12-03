exec(open("crash.py").read().split("def evalcfg")[0])
src=open("crash.py").read().split("def sim(")[1].split("def evalcfg")[0]
# variant sim with optional immediate oil exit
src2="def sim2("+src.replace("def sim(","def sim2(")
src2=src2.replace("cost=0.001,brk=None,effcap=None):","cost=0.001,brk=None,effcap=None,oil_now=False):")
src2=src2.replace("        if i in reb:","        if oil_now and spd[i] and not spd[i-1] and h.sum()>0:\n            cp=eq-0.0005*h.sum(); h[:]=0; loan=0.0\n        if i in reb:")
exec(src2)
def tr4(**kw):
    eqs=[(1+sim2(Dm=D2,embm=emb2,reb=[min(n-2,max(261,i+o)) for i in me],**kw)).cumprod() for o in (-15,-10,-5,0)]
    return (sum(eqs)/4).pct_change().fillna(0)
base=dict(lev=1.5,effcap=2.5,brk=(10,0.20))
def rep(nm,t):
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"{nm:40s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%} ratio {c[0]/c[1]:.2f}",flush=True); return t
out={}
out["base"]=rep("BASE core (1.5x, cap2.5, brk -20%/10d)",tr4(**base))
out["oilnow"]=rep("idea 1: oil exit all tranches immediately",tr4(**base,oil_now=True))
for v in [0.25,0.35]: out[f"vt{v}"]=rep(f"idea 2: vol target {v:.0%}",tr4(**{**base,"vt":v}))
for b in [(5,0.15),(10,0.15),(10,0.25),(20,0.25)]: out[f"brk{b}"]=rep(f"idea 3: breaker -{b[1]:.0%} in {b[0]}d",tr4(**{**base,"brk":b}))
pd.to_pickle(out,"ext/ideas_core.pkl")
