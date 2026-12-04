"""Batch 78: pre-FOMC drift (Lucca-Moench 2015): hold UPRO/SSO with the idle dip reserve from the close before a scheduled FOMC
announcement to the close of announcement day. Independent checks: S&P 1996-2010 vs 2011-26, and 14 foreign indices on FOMC days
(they close before the 2pm ET announcement). FOMC dates from federalreserve.gov minutes links (data/fomc_dates.txt). Usage: python3 b78.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
fd=pd.to_datetime(open("/home/user/desk/research/data/fomc_dates.txt").read().split())
fom=pd.Series(r.index.isin(fd),index=r.index)
print("S&P daily mean (bp): FOMC day / day before / other days")
for a,b in [("1996","2003"),("2004","2010"),("2011","2018"),("2019","2026")]:
    x=r[a:b]; f=fom[a:b]; fb=f.shift(-1,fill_value=False)
    print(f"  {a}-{b}: FOMC day {x[f].mean()*1e4:+5.1f} (n={f.sum()}, {(x[f]>0).mean():.0%} up)  day before {x[fb].mean()*1e4:+5.1f}  other {x[~f&~fb].mean()*1e4:+5.1f}")
IDX=["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII","BVSP","MXX"]
rows=[]
for s in IDX:
    p=pd.read_pickle(f"/home/user/desk/research/ext/intl/{s}.pkl"); q=p.pct_change().dropna(); q=q[q.abs()<0.25]["1996":]
    f=q.index.isin(fd)
    for a,b in [("1996","2010"),("2011","2026")]:
        m=(q.index>=a)&(q.index<=b+"-12-31")
        rows.append((s,a,q[m&f].mean()*1e4,q[m&~f].mean()*1e4,(m&f).sum()))
R=pd.DataFrame(rows,columns=["idx","from","fomc","other","n"])
for a in ["1996","2011"]:
    z=R[R["from"]==a]; print(f"Foreign indices from {a}: FOMC-day minus other {(z.fomc-z.other).mean():+.1f} bp avg, positive in {(z.fomc>z.other).sum()} of {len(z)}  "+" ".join(f"{i}:{u-o:+.0f}" for i,u,o in zip(z.idx,z.fomc,z.other)))
phi=preh(idx)&(idx<idx[-1]); fmi=pd.Series(idx.isin(fd),index=idx)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    rows=[("current reserve",cash+ex)]
    for nm,flag in [("+ FOMC day",fmi),("+ TOM + pre-holiday",tfi|phi),("+ TOM + pre-hol + FOMC",tfi|phi|fmi)]:
        pos=flag.astype(float)*(1-u)
        rows.append((nm,cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004))
    for nm,res in rows:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:24s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
