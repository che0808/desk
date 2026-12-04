"""Batch 79: does the pre-holiday effect (batch 77) hold abroad? Each of 14 foreign indices, using its own trading calendar
(a session followed by a weekday gap = pre-holiday). Edge = mean return on pre-holiday days minus mean of all other days. Usage: python3 b79.py"""
import numpy as np, pandas as pd
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
def preh(ix):
    d=ix.values.astype("datetime64[D]"); nx=np.r_[d[1:],d[-1]]
    return pd.Series(np.busday_count(d,nx)>1,index=ix)
rows=[]
for s in IDX:
    p=pd.read_pickle(f"/home/user/desk/research/ext/intl/{s}.pkl"); p=p[p.index.dayofweek<5]
    q=p.pct_change().dropna(); q=q[q.abs()<0.25]
    gap=q.index.to_series().diff().dt.days
    f=preh(q.index); f=f&(gap.shift(-1)<=7)     # ignore data gaps longer than a week
    f.iloc[-1]=False
    for a,b in [("1990","2009"),("2010","2026")]:
        m=(q.index>=a)&(q.index<=b+"-12-31")
        if (m&f).sum()<20: continue
        rows.append((s,a,(q[m&f].mean()-q[m&~f].mean())*1e4,(m&f).sum(),(q[m&f]>0).mean()))
R=pd.DataFrame(rows,columns=["idx","from","edge","n","up"])
for a in ["1990","2010"]:
    z=R[R["from"]==a]
    print(f"{a}+: pre-holiday edge positive in {(z.edge>0).sum()} of {len(z)}, median {z.edge.median():+.1f} bp, mean {z.edge.mean():+.1f} bp, avg n {z.n.mean():.0f}, avg up-share {z.up.mean():.0%}")
    print("   "+" ".join(f"{i}:{e:+.0f}({n})" for i,e,n in zip(z.idx,z.edge,z.n)))
