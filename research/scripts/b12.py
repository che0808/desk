SPREAD=0.03; MAXTOT=9.9
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_nm.py"))
import pandas as pd
res={}
for mt,lev,cap in [(9.9,1.5,2.5),(1.0,1.5,2.5),(1.0,2.0,9.9),(1.0,3.0,9.9)]:
    MAXTOT=mt
    t=tr4(lev=lev,effcap=cap,brk=(20,0.25),oil_now=True); res[(mt,lev,cap)]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"core: max account exposure {mt}x (no margin if 1.0), lev {lev}, fund-exposure cap {cap}: 02-13 {a[0]:5.1%}/DD{a[1]:3.0%} 14-26 {b[0]:5.1%}/DD{b[1]:3.0%} all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
pd.to_pickle(res,"ext/b12_core.pkl")
