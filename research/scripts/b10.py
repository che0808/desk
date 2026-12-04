SPREAD=0.03
src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_m.py")
exec(src)
import numpy as np, pandas as pd
# patch sim2: optional random top-5
s2=open("crash_m.py").read().split("def sim(")[1].split("def evalcfg")[0]
s2="def sim3("+s2.replace("cost=0.001,brk=None,effcap=None):","cost=0.001,brk=None,effcap=None,oil_now=False,randtop=None):")
s2=s2.replace("        if i in reb:","        if oil_now and spd[i] and not spd[i-1] and h.sum()>0:\n            cp=eq-0.0005*h.sum(); h[:]=0; loan=0.0\n        if i in reb:")
s2=s2.replace("top=[live[j] for j in np.argsort(-m)[:5]]","top=[live[j] for j in (randtop.permutation(len(live))[:5] if randtop is not None else np.argsort(-m)[:5])]")
exec(s2)
kw=dict(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
allcols=list(D2.columns)
def run(sub=None,rt=None):
    global cols
    cols=sub or allcols
    r=sim3(Dm=D2[cols],embm=emb2,reb=me,randtop=rt,**kw); cols=allcols
    a=met(r,"2002","2013"); b=met(r,"2014","2026-11"); return a[0],a[1],b[0],b[1]
full=run(); print(f"FULL pool ({len(allcols)} streams), 1 schedule: 02-13 {full[0]:.1%}/DD{full[1]:.0%}  14-26 {full[2]:.1%}/DD{full[3]:.0%}",flush=True)
rng=np.random.default_rng(11); R=[]
for i in range(20):
    sub=sorted(rng.choice(allcols,len(allcols)//2,replace=False).tolist()); R.append(run(sub))
R=np.array(R); print("RANDOM HALF pools (20): "+"  ".join(f"{nm} median {np.median(R[:,k]):.1%} [10th {np.percentile(R[:,k],10):.1%}, 90th {np.percentile(R[:,k],90):.1%}]" for k,nm in enumerate(["CAGR 02-13","DD 02-13","CAGR 14-26","DD 14-26"])),flush=True)
Q=[]
for i in range(20): Q.append(run(None,np.random.default_rng(100+i)))
Q=np.array(Q); print("RANDOM top-5 picks (20): "+"  ".join(f"{nm} median {np.median(Q[:,k]):.1%} [10th {np.percentile(Q[:,k],10):.1%}, 90th {np.percentile(Q[:,k],90):.1%}]" for k,nm in enumerate(["CAGR 02-13","DD 02-13","CAGR 14-26","DD 14-26"])))
print(f"momentum picks beat random picks in {(Q[:,0]<full[0]).mean():.0%} (02-13) and {(Q[:,2]<full[2]).mean():.0%} (14-26) of runs")
print("streams:",allcols)
