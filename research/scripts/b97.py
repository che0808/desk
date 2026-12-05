"""Batch 97: calendar trades (turn-of-month + pre-holiday) in Nasdaq funds (TQQQ/QLD) instead of S&P funds (UPRO/SSO).
Check: Nasdaq Composite vs S&P daily edge on calendar days vs random days by era 1972-2026; then the whole account 2015-26.
Pre-registered: switch only if Nasdaq beats S&P on calendar days in every era (excess over that index's own other days) and in both account halves.
Usage (scratchpad): python3 b97.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
nq=pd.read_pickle("/home/user/desk/research/ext/old/IXIC.pkl")["close"]; nq=nq[nq.index.dayofweek<5]
for nm,p in [("S&P",g["1972":]),("Nasdaq",nq["1972":])]:
    rr_=p.pct_change().dropna(); f=(tom_flag(rr_.index)|preh(rr_.index))
    print(f"{nm}: calendar-day edge vs other days (bp/day): "+"  ".join(f"{a}-{b} {(rr_[a:b][f[a:b]].mean()-rr_[a:b][~f[a:b]].mean())*1e4:+5.1f} (cal {rr_[a:b][f[a:b]].mean()*1e4:+5.1f})" for a,b in [("1972","1989"),("1990","2009"),("2010","2026")]))
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3)
    for fn in (["UPRO","TQQQ"] if f3 else ["SSO","QLD"]):
        fund=F[fn]["adj"].pct_change().reindex(idx).fillna(0)
        pos=fl.astype(float)*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: calendar trades in {fn:5s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
