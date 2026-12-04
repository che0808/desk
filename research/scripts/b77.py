"""Batch 77: pre-holiday trades with the idle dip reserve (hold the 2x/3x S&P fund for the last trading day before a US market holiday),
alone and on top of the turn-of-month trade. Pre-2000 check on the S&P since 1928. Usage (scratchpad): python3 b77.py"""
exec(open("b52.py").read().split("# real reserve")[0])
def preh(ix):
    d=ix.values.astype("datetime64[D]"); nx=np.r_[d[1:],d[-1]]
    return pd.Series(np.busday_count(d,nx)>1,index=ix)     # next session more than one weekday away -> holiday follows
ph=preh(r.index)
print("S&P daily mean return (bp): pre-holiday days vs other days")
for a,b in [("1928","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]:
    x=r[a:b]; f=ph[a:b]; u=up[a:b]; o_=~f&~tf[a:b]
    print(f"  {a}-{b}: pre-holiday {x[f].mean()*1e4:+5.1f} (n={f.sum()}, up-day share {(x[f]>0).mean():.0%})  non-TOM other {x[o_].mean()*1e4:+5.1f}  | pre-hol above 200d {x[f&u].mean()*1e4:+5.1f}  below {x[f&~u].mean()*1e4:+5.1f}")
exec(open("b52.py").read().split("# real reserve")[1].split("for vn,core")[0])
phi=preh(idx)&(idx<idx[-1])
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    rows=[("current reserve",cash+ex)]
    for nm,flag in [("+ pre-holiday",phi),("+ TOM (C option)",tfi),("+ TOM + pre-holiday",tfi|phi)]:
        pos=flag.astype(float)*(1-u)
        rows.append((nm,cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004))
    for nm,res in rows:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:22s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
