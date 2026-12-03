import pandas as pd, numpy as np, sys
sys.path.insert(0,"scripts")
exec(open("scripts/ultimate.py").read().split("R={k:evalw")[0].split("W={}")[0])
R=pd.read_pickle("ext/ultimate_R.pkl")
base,mom=R["EW all"],R["top5 by 3m"]; m=0.5*base+0.5*mom
def vt(r,v,mx,lb):
    o=[];Ls=[]
    for i,t in enumerate(r.index):
        h=r.iloc[max(0,i-lb):i]; L_=1 if len(h)<min(4,lb) else min(mx,v/(h.std()*12**.5)); Ls.append(L_)
        bc=Mc.loc[t]; o.append(L_*r.iloc[i]-(L_-1)*(bc+0.005/12) if L_>1 else L_*r.iloc[i]+(1-L_)*bc)
    return pd.Series(o,index=r.index),pd.Series(Ls,index=r.index)
print("vol-target robustness on machine (CAGR, DD, worst half, avg lev, % months lev>2)")
for v in [0.25,0.3]:
  for mx in [2.0,2.5]:
    for lb in [3,6,12]:
        r,Ls=vt(m,v,mx,lb); a=stats(r,"2002-02","2026-11"); h=min(stats(r,"2002-02","2013-12")[0],stats(r,"2014-01","2026-11")[0])
        print(f"tgt{v:.0%} max{mx} lb{lb:2d}: {a[0]:.1%} dd{a[1]:.0%} worsthalf {h:.1%} avgL {Ls.mean():.2f} >2x {(Ls>2).mean():.0%}")
r30,L30=vt(m,0.3,2.0,6)
ens=0.5*r30+0.5*R["Kelly 60m cap2"]
for nm,r in [("Machine vt30 max2",r30),("Ensemble machine-vt30 + Kelly60 cap2",ens)]:
    a=stats(r,"2002-02","2026-11"); print(nm,f"{a[0]:.1%} dd{a[1]:.0%} sharpe{a[2]:.2f}")
    y=(1+r).groupby(r.index.year).prod()-1; print("  yearly:"," ".join(f"{k%100:02d}:{v:+.0%}" for k,v in y.items()))
    print("  $10k ->",f"${10000*(1+r['2002-02':]).prod():,.0f}", " years>=40%:",(y>=0.4).sum(),"/",len(y)," losing years:",(y<0).sum())
s=R["SPY"]; print("SPY $10k ->",f"${10000*(1+s['2002-02':]).prod():,.0f}")
pd.to_pickle({"vt30":r30,"ens":ens,"L30":L30},"ext/ult2.pkl")
