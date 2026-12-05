"""Batch 128: does the C core's top-5 re-pick depend on the rebalance day, and do 4 weekly tranches (live rule) beat 1 monthly re-pick?
Long proxy 1929-2026 (batch 22/51: 12-month top-5 of the trend pool at 10% each + S&P/Nasdaq 200-day legs at 3x, 25% each, oil filter,
-25%/20-day breaker). Re-pick every 21 trading days with start offset 0..20 days; 1 tranche (whole top-5 book at once) vs 4 tranches
(a quarter of the book re-picked every ~5 days, rotating). Pre-registered: switch the live rule to 1 monthly re-pick only if its median
over offsets is >= the 4-tranche median in every era AND its worst-offset drawdown is no more than 2 points deeper. Otherwise keep 4 tranches.
Run from research/: python3 scripts/b128.py"""
import numpy as np, pandas as pd
src=open("scripts/b51.py").read().split('    E=[("1929"')[0].split('if PART=="proxy":\n')[1]
src="\n".join(l[4:] if l.startswith("    ") else l for l in src.split("\n"))
exec(src)
s3=leg(spx,3,3); q3=leg(ndq,3,3).where(ndq.notna()).fillna(s3); LS=s3.fillna(rf).values; LQ=q3.fillna(pd.Series(LS,index=idx)).values
V=Pdf.values; n=len(idx); RF=rf.values; NV=np.nan_to_num(V)
def runT(off,ntr):
    W=[np.zeros(V.shape[1]) for _ in range(ntr)]; out=np.zeros(n); eq=1.0; hist=[1.0]; halted=False
    for i in range(1,n):
        w=sum(W); r=(w*NV[i]).sum()+0.25*LS[i]+0.25*LQ[i]+(0.5-w.sum())*RF[i]
        if halted or spike[i]: r=RF[i]
        out[i]=r; eq*=1+r; hist.append(eq)
        if not halted and eq/max(hist[-21:])-1<-0.25: halted=True
        if i>260 and (i-off)%21==0: halted=False
        for k in range(ntr):
            if i>260 and (i-off-k*21//ntr)%21==0:
                live=[j for j in range(V.shape[1]) if not np.isnan(V[i-251:i+1,j]).any()]
                m=np.prod(1+V[i-251:i+1,live],axis=0)-1; top=[live[j] for j in np.argsort(-m)[:5]]
                new=np.zeros(V.shape[1]); new[top]=0.1/ntr; out[i]-=np.abs(new-W[k]).sum()*0.001; W[k]=new
    return pd.Series(out,index=idx)
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1929","2026")]
for ntr in [1,4]:
    R={off:runT(off,ntr) for off in range(0,21,2)}
    print(f"--- {ntr} tranche(s), 11 start offsets ---")
    for a,b in E:
        M=[met(R[o][a:b]) for o in R]; c=[x[0] for x in M]; d=[x[1] for x in M]
        print(f"{a}-{b}: CAGR median {np.median(c):6.2%}  range {min(c):6.2%}..{max(c):6.2%}   maxDD median {np.median(d):4.0%} worst {max(d):4.0%}",flush=True)
