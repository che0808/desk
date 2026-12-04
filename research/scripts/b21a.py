SPREAD=0.03; MAXTOT=1.0
import numpy as np
WFUN=None
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm_v7.py"))
exec(open("b21_common.py").read())
D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
res={}
def go(nm,f,boost=False,cap=2.0):
    global D2,emb2,WFUN
    D2=D2o.copy(); emb2=dict(emb2o)
    if boost:
        for c in others: D2[c]=lx(c,2); emb2[c]=2
        for c in spyqqq: D2[c]=lx(c,3); emb2[c]=3
        for c in three: D2[c]=D[c]; emb2[c]=3
    else:
        for c in liquid: D2[c]=lx(c,2); emb2[c]=2
    WFUN=f; t=tr4(lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True); res[nm]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"{nm:44s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
go("SIMPLE k5 10%/25% (adopted)",simple(5,0.10,0.25,iS,iQ))
go("SIMPLE k5 8%/30%",simple(5,0.08,0.30,iS,iQ))
go("SIMPLE k5 12%/20%",simple(5,0.12,0.20,iS,iQ))
go("SIMPLE k3 16.7%/25%",simple(3,0.5/3,0.25,iS,iQ))
go("SIMPLE k7 7.1%/25%",simple(7,0.5/7,0.25,iS,iQ))
go("SIMPLE + BOOST cap 2.5",simple(5,0.10,0.25,iS,iQ),boost=True,cap=2.5)
pd.to_pickle(res,"ext/b21a.pkl")
