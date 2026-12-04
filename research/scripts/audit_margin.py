SPREAD=0.005
exec(open("ideas_core.py").read().split("out={}")[0].replace("crash.py","crash_m.py"))
import pandas as pd
res={}
for sp in [0.005,0.015,0.03,0.05,0.08]:
    SPREAD=sp
    t=tr4(**{**base,"brk":(20,0.25)},oil_now=True); res[sp]=t
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
    print(f"core, margin T-bill+{sp:.1%}: 02-13 {a[0]:5.1%}/DD{a[1]:3.0%} 14-26 {b[0]:5.1%}/DD{b[1]:3.0%} all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
pd.to_pickle(res,"ext/audit_margin.pkl")
