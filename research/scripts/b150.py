"""Batch 150: one-day crash stress. Replay Oct 1987 with the oil filter switched OFF (in the proxy it happened to have the core in
cash then), C (3x legs) and B (2x legs), core and whole account (55/25/20 resp. 60/25/15, BTC-like sleeve at T-bills, simulated dip
reserve as batch 113). Also: the worst single days of the oil-off account 1950-2026. Run from research/: python3 scripts/b150.py"""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
spike_on=spike.copy()
for nm,L,w in [("C",3,(0.55,0.25,0.20)),("B",2,(0.60,0.25,0.15))]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    for oil in (True,False):
        spike=spike_on.copy() if oil else np.zeros_like(spike_on)
        core=run("simple")["1929":"2026-11"]; acc=acctw(core,0.0,RES[L],w)
        win=slice("1987-10-09","1987-10-23")
        c=core[win]; a=acc[win]; res=RES[L].reindex(a.index).fillna(0)
        print(f"=== {nm}, oil filter {'ON' if oil else 'OFF'}: Oct 1987 day by day (S&P / core / dip reserve / account)")
        for d in a.index: print(f"   {d.date()}  S&P {spx[d]:+6.1%}  core {c[d]:+6.1%}  reserve {res[d]:+6.1%}  account {a[d]:+6.1%}")
        e=(1+a["1987-08-01":"1988-12-31"]).cumprod(); print(f"   Aug 1987 - Dec 1988: account worst drop {(1-e/e.cummax()).max():.0%}, Aug87->Dec88 {e.iloc[-1]-1:+.0%}")
        if not oil:
            wd=acc["1950":].nsmallest(5); print("   worst single account days 1950-2026 (oil off): "+", ".join(f"{d.date()} {v:+.0%}" for d,v in wd.items()))
