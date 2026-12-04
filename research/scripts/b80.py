"""Batch 80: overnight drift. Hold UPRO (C) / SSO (B) with the idle dip reserve from each close to the next open.
Checks: SPY/QQQ/IWM/DIA/MDY + sectors overnight vs intraday 1994-2009 and 2010-26; then whole account with 2bp and 4bp per side.
Usage (scratchpad): python3 b80.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
def onid(sym):
    d=F[sym]; k=d["adj"]/d["close"]; o=d["open"]*k; c=d["adj"]
    on=(o/c.shift(1)-1); intra=(c/o-1); return on.dropna(), intra.dropna()
print("Overnight vs intraday, bp/day (1x ETF)")
for s in ["SPY","QQQ","IWM","DIA","MDY","XLK","XLF","XLE","XLV","XLY","XLP","XLI","XLU","XLB","EFA","GLD","TLT"]:
    on,it=onid(s); out=[]
    for a,b in [("1994","2009"),("2010","2026")]:
        x=on[a:b]; y=it[a:b]
        if len(x)<500: out.append("   n/a          "); continue
        out.append(f"{a}-{b}: ON {x.mean()*1e4:+5.1f} ID {y.mean()*1e4:+5.1f}")
    print(f"  {s:5s} "+"   ".join(out))
on_s,_=onid("SPY"); onU,_=onid("UPRO"); onS,_=onid("SSO")
print(f"UPRO overnight 2010-26 {onU['2010':].mean()*1e4:+.1f} bp vs 3x SPY overnight {3*on_s['2010':].mean()*1e4:+.1f}")
phi=preh(idx)&(idx<idx[-1])
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); onf=(onU if f3 else onS).reindex(idx).fillna(0)
    rows=[("current reserve",cash+ex)]
    for cst in [0.0002,0.0004]:
        pos=(1-u).shift(1).fillna(0)        # idle yesterday at the close -> held overnight into today's open
        rows.append((f"+ overnight, {cst*1e4:.0f}bp/side",cash+ex+pos*(onf-cash)-pos*2*cst))
    for nm,res in rows:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:22s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
