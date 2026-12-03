import numpy as np, pandas as pd
exec(open("infl.py").read().split('print("Inflation-shock')[0])
on=~shock("oil",mi_idx); win=0; n=0
print(f"{'strategy':48s} plain  w/ oil filter (to cash on spike)  DD plain -> filtered")
for j,nm in enumerate(SN):
    r=Rv[:,j]; rf_=np.where(on,r,cv)
    if np.std(r)==0: continue
    a,b=g(r),g(rf_); n+=1; win+= b>a
    print(f"{nm[:48]:48s} {a:6.1%} {b:8.1%}   {ddf(r):4.0%} -> {ddf(rf_):4.0%}")
print(f"oil filter raised return in {win}/{n} strategies")
