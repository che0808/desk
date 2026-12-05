"""Batch 152: does the system do worse after EXPENSIVE starts? Shiller CAPE quintile at the start of each 10-year (and 5-year) window
vs the long-history account model's return (B and C, 1950-2026, BTC-like sleeve at T-bills, no haircut) and the S&P 500 (with dividends).
CAPE today is in the priciest quintile, so this sets expectations. Information only. Run from research/: python3 scripts/b152.py"""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
exec(open("scripts/cape.py").read().split("sig_c")[0])
capem=cape.copy(); capem.index=pd.to_datetime(capem.index).to_period("M")
print("CAPE latest in file:", round(cape.dropna().iloc[-1],1), "at", cape.dropna().index[-1])
q=pd.qcut(capem.dropna()["1950":],5,labels=["cheapest","2","3","4","priciest"])
cut=capem.dropna()["1950":].quantile(0.8); print(f"priciest-quintile threshold (1950+): CAPE > {cut:.1f}")
sp=spx["1950":"2026-11"].fillna(0)
for nm,L,w in [("C",3,(0.55,0.25,0.20)),("B",2,(0.60,0.25,0.15))]:
    s=leg(spx,L,L); qq=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=qq.fillna(legS)
    core=run("simple")["1929":"2026-11"]; r=acctw(core,0.0,RES[L],w)["1950":]
    for Y in (5,10):
        mo=r.index.to_period("M"); starts=sorted(set(mo))[:-12*Y]; rows=[]
        for m in starts:
            a=r[mo>=m].iloc[:252*Y]; b=sp[sp.index.to_period("M")>=m].iloc[:252*Y]
            if len(a)<252*Y-5 or m not in q.index: continue
            rows.append((q[m],(1+a).prod()**(1/Y)-1,(1+b).prod()**(1/Y)-1))
        D=pd.DataFrame(rows,columns=["q","sys","spx"]); g=D.groupby("q",observed=True)
        print(f"{nm} {Y}-year windows by starting CAPE quintile (median CAGR system / S&P; worst system):")
        for k,x in g: print(f"   {k:9s} n={len(x):3d}  system {x.sys.median():5.1%}  S&P {x.spx.median():5.1%}  worst system {x.sys.min():+5.1%}  system beat S&P {(x.sys>x.spx).mean():.0%}")
