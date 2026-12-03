exec(open("scripts/crash.py").read().split("def evalcfg")[0])
import itertools
def tr4(**kw):
    eqs=[(1+sim(reb=[min(n-2,max(261,i+o)) for i in me],**kw)).cumprod() for o in (-15,-10,-5,0)]
    return (sum(eqs)/4).pct_change().fillna(0)
rows={}
for L_,cap,brk in itertools.product([1.0,1.25,1.5,1.75,2.0],[None,2.0,2.5,3.0,3.5],[None,(10,0.20)]):
    t=tr4(Dm=D2,embm=emb2,lev=L_,effcap=cap,brk=brk)
    a=met(t,"2002","2026-11"); b=met(t,"2002","2013"); c=met(t,"2014","2026-11")
    rows[(L_,cap,brk is not None)]=t
    print(f"lev {L_:4} cap {str(cap):4} brk {brk is not None!s:5} | 02-26 {a[0]:5.1%} DD {a[1]:3.0%} ratio {a[0]/a[1]:.2f} | 02-13 {b[0]:5.1%} | 14-26 {c[0]:5.1%}",flush=True)
pd.to_pickle(rows,"ext/ratio_rows.pkl")
