"""Batch 85: option-expiration week (Mon-Fri of the week with the 3rd Friday) with the idle dip reserve, on top of the C calendar trades.
Check: S&P daily since 1950 (index options listed 1983; the pre-1983 period is a placebo). Usage (scratchpad): python3 b85.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
def opex(ix):
    ix=pd.DatetimeIndex(ix); s=pd.Series(ix,index=ix)
    fri3=ix.to_period("M").to_timestamp()+pd.offsets.WeekOfMonth(week=2,weekday=4)   # 3rd Friday of each day's month
    wk_start=fri3-pd.Timedelta(days=4)
    return pd.Series((ix>=wk_start)&(ix<=fri3),index=ix)
ox=opex(r.index); ox_after=pd.Series(np.r_[np.zeros(5,bool),ox.values[:-5]],index=r.index)&~ox
print("S&P daily mean (bp): option-expiration week / the week after / other days")
for a,b in [("1950","1982"),("1983","1999"),("2000","2013"),("2014","2026")]:
    x=r[a:b]; f=ox[a:b]; w=ox_after[a:b]
    print(f"  {a}-{b}: opex week {x[f].mean()*1e4:+5.1f} ({f.mean():.0%} of days, {(x[f]>0).mean():.0%} up)  week after {x[w].mean()*1e4:+5.1f}  other {x[~f&~w].mean()*1e4:+5.1f}")
phi=preh(idx)&(idx<idx[-1]); oxi=opex(idx)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    rows=[("current reserve",cash+ex)]
    for nm,flag in [("+ opex week",oxi),("+ TOM + pre-holiday",tfi|phi),("+ TOM + pre-hol + opex",tfi|phi|oxi)]:
        pos=flag.astype(float)*(1-u)
        rows.append((nm,cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004))
    for nm,res in rows:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:24s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
