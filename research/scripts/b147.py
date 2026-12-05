"""Batches 147-148 (planning aids, not candidates). Long-history account model (batch 129/139, 1950-2026, BTC-like sleeve at T-bills).
147: $10,000 start + $500 a month added (Roth-sized), 1-year block bootstrap, 2-pt/yr haircut: 10th/50th/90th percentile after 5/10/20 years,
     vs the same contributions into the S&P 500 (same bootstrap blocks).
148: drawdowns of 20%+ in the account: how long from peak to recovery, and the next 12 months' return after first reaching -20%."""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
rng=np.random.default_rng(147); N=10000; B=252
sp=spx["1950":"2026-11"].fillna(0)
for nm,L,w in [("C",3,(0.55,0.25,0.20)),("B",2,(0.60,0.25,0.15))]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]; r=acctw(core,0.0,RES[L],w)["1950":]
    x=(r-0.02/252).values; m=sp.reindex(r.index).fillna(0).values; n=len(x)
    # monthly growth factors per 21-day chunk inside 252-day blocks
    for Y in (5,10,20):
        A=np.empty(N); S=np.empty(N)
        for k in range(N):
            st=rng.integers(0,n-B,size=Y); va=10000.0; vs=10000.0
            for s0 in st:
                for mo in range(12):
                    a,b=s0+21*mo,s0+21*(mo+1)
                    va=va*np.prod(1+x[a:b])+500; vs=vs*np.prod(1+m[a:b])+500
            A[k]=va; S[k]=vs
        put=10000+500*12*Y; p=np.percentile(A,[10,50,90]); ps=np.percentile(S,[10,50,90])
        print(f"{nm} {Y:2d}y (you put in ${put:,}): system 10% ${p[0]:>10,.0f}  median ${p[1]:>10,.0f}  90% ${p[2]:>10,.0f} | S&P median ${ps[1]:>9,.0f} | system beats S&P in {(A>S).mean():.0%}",flush=True)
    # 148: drawdown episodes
    e=(1+r).cumprod(); pk=e.cummax(); ddn=e/pk-1
    eps=[]; i=0; v=ddn.values; ix=r.index
    while i<len(v):
        if v[i]<=-0.20:
            j=i
            while j>0 and v[j-1]<0: j-=1
            start=ix[j-1] if j>0 else ix[0]; k=i
            while k<len(v) and v[k]<0: k+=1
            rec=ix[k] if k<len(v) else None; low=v[j:k].min()
            nxt=e.iloc[min(i+252,len(e)-1)]/e.iloc[i]-1
            eps.append((start.date(),ix[i].date(),low,(rec-start).days/365 if rec is not None else None,nxt)); i=k
        i+=1
    print(f"{nm}: drawdowns of 20%+ since 1950: {len(eps)}")
    for st,h,low,yrs,nxt in eps: print(f"   peak {st}  hit -20% {h}  bottom {low:.0%}  peak-to-recovery {('%.1f yrs'%yrs) if yrs else 'not yet'}  next 12m after -20%: {nxt:+.0%}")
