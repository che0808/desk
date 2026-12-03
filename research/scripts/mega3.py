import numpy as np, pandas as pd
exec(open("mega2.py").read().split('rng=np.random.default_rng(7)')[0])
base=Rv[:,mi]
def levsys(onmask,l1,l2):
    L=np.where(onmask,l1,l2); return L*base-(L-1)*(cv+np.where(L>1,0.005/12,0)),L
def rep(nm,r,L=None):
    s=pd.Series(r,index=Mx.index); f=lambda m:f"{np.expm1(np.log1p(s[m]).sum()*12/m.sum()):.1%}"
    c=(1+s).cumprod(); dd=(1-c/c.cummax())
    print(f"{nm:55s} train {f(tr)} test {f(te)} | maxDD train {dd[tr].max():.0%} test {dd[te].max():.0%}"+(f" | avg lev {L.mean():.2f}" if L is not None else ""))
    return s
for L in [1,1.5,2,2.5]:
    rep(f"MACHINE constant {L}x",*levsys(np.ones(T,bool),L,L))
# exhaustive over all rules x lev pairs, pick on train
Ls=[0,.5,1,1.5,2,2.5]; best=[]
for j in range(S.shape[1]):
    for l1 in Ls:
        for l2 in Ls:
            if l1<=l2: continue
            r,L=levsys(S[:,j],l1,l2)
            # require train DD <= 60% to avoid ruin-chasing
            c=np.cumprod(1+r[tr]); dd=(1-c/np.maximum.accumulate(c)).max()
            best.append((np.expm1(np.log1p(r[tr]).sum()*12/tr.sum()),np.expm1(np.log1p(r[te]).sum()*12/te.sum()),dd,j,l1,l2))
B=pd.DataFrame(best,columns=["tr","te","ddtr","j","l1","l2"])
print(f"\nexhaustive: {len(B):,} leverage-switch systems")
for cap in [1.0,0.6,0.45]:
    b=B[B.ddtr<=cap].sort_values("tr",ascending=False)
    print(f" train-DD cap {cap:.0%}: top1 train {b.tr.iloc[0]:.1%} -> test {b.te.iloc[0]:.1%} [{RN[int(b.j.iloc[0])]} on {b.l1.iloc[0]}x off {b.l2.iloc[0]}x]; top100 test avg {b.te.iloc[:100].mean():.1%}; top1000 {b.te.iloc[:1000].mean():.1%}")
b=B.sort_values("tr",ascending=False).iloc[0]
r,L=levsys(S[:,int(b.j)],b.l1,b.l2); s=rep("TOP PICK: "+RN[int(b.j)],r,L)
print("  % months 'on':",f"{S[:,int(b.j)].mean():.0%}","train",f"{S[tr,int(b.j)].mean():.0%}","test",f"{S[te,int(b.j)].mean():.0%}")
y=(1+s).groupby(s.index.year).prod()-1; print("  yearly:"," ".join(f"{k%100:02d}:{v:+.0%}" for k,v in y.items()))
# robustness: neighbouring thresholds of the same variable
var=RN[int(b.j)].rsplit(" ",1)[0][:-2]
print("  same variable, other thresholds/directions:")
for k,nm in enumerate(RN):
    if nm.startswith(var+" "):
        r,_=levsys(S[:,k],b.l1,b.l2); print(f"    {nm}: test {np.expm1(np.log1p(r[te]).sum()*12/te.sum()):.1%}")
B.to_pickle("ext/levswitch.pkl")
