"""Batch 60: while the oil filter has the core in cash, hold energy stocks (with their own 200-day trend filter) instead of T-bills.
Proxy 1946-2026 (FF 10-industry 'Enrgy' + FRED WTI spike flag): run from research/: python3 scripts/b60.py proxy
Real 2002-26 (XLE/2x XLE, cores B and C): scratchpad: python3 b60.py real"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART=="proxy":
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
    src=src.replace("        if halted or spike[i]: r = rf.iloc[i]","        if halted: r = rf.iloc[i]\n        elif spike[i]: r = OIL.iloc[i]")
    assert "OIL.iloc" in src
    exec(src)
    en=IND["Enrgy"].reindex(idx)
    def trend(r,L):
        r=r.fillna(0); px=(1+r).cumprod(); on=(px>px.rolling(200).mean()).shift(1).fillna(False)
        x=L*r-(L-1)*(rf+0.004/252)-(0.0095/252 if L>1 else 0)
        return pd.Series(np.where(on,x,rf),index=r.index)-on.astype(int).diff().abs().fillna(0)*0.001
    E=[("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1950","2026")]
    print(f"spike days share 1950-2026: {pd.Series(spike,index=idx)['1950':].mean():.0%}")
    sp=pd.Series(spike,index=idx)
    for a,b in E[:-1]:
        m=sp[a:b]
        print(f"  {a}-{b}: during spikes, energy {en[a:b][m].mean()*252:+.1%}/yr, market {mkt.reindex(idx)[a:b][m].mean()*252:+.1%}/yr, T-bills {rf[a:b][m].mean()*252:+.1%}/yr  ({m.mean():.0%} of days)")
    print(f"\n{'SIMPLE proxy':34s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
    for nm,OIL in [("cash during spikes (current)",rf),("energy 1x + trend during spikes",trend(en,1)),("energy 2x + trend during spikes",trend(en,2)),("energy 1x, no trend filter",en.fillna(0))]:
        r=run("simple"); out=[]
        for a,b in E:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{nm:34s}"+"".join(f"{c:>15s}" for c in out),flush=True)
else:
    _b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
    o=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill().shift(2)
    spm=((np.log(o).diff(12))>np.log(1.25)); sp=spm.reindex(idx,method="ffill").fillna(False).astype(bool)
    xle=F["XLE"]["adj"]; xr=xle.pct_change().reindex(idx).fillna(0)
    on=(xle>xle.rolling(200).mean()).astype(float).shift(1).reindex(idx).fillna(0)
    c=cash
    E1=on*xr+(1-on)*c-on.diff().abs().fillna(0)*0.0005
    E2=on*(2*xr-(c+0.004/252)-0.0095/252)+(1-on)*c-on.diff().abs().fillna(0)*0.001
    cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
    cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
    print(f"spike days 2015-26: {sp['2015':].mean():.0%}; core B return on spike days {cB[sp].mean()*252:+.1%}/yr (should be ~T-bills)")
    for vn,core in [("B",cB),("C",cC)]:
        for nm,alt in [("cash during spikes (current)",None),("XLE 1x + trend during spikes",E1),("2x XLE (DIG) + trend during spikes",E2)]:
            cc=core if alt is None else core.where(~sp,alt)
            rr,_=mixr([cc,btc,dip_res],[0.6,0.25,0.15],"band5")
            x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
            print(f"{vn}: {nm:36s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
        for nm,alt in [("core alone, XLE 1x+trend",E1),("core alone, 2x XLE+trend",E2)]:
            cc=core.where(~sp,alt); a=m2(core,"2002","2013") if False else None
        y0=core.index[0]
