"""Batch 154: do the dip rules work while the oil filter is on? Simulated dip reserve (batch 113 model: 3x/2x dip rules A and C with
the 3-year off-switch + calendar trades, Fama-French market) excess return over T-bills, inside vs outside oil spikes, by era.
Pre-registered: a 'pause dip trades during spikes' rule is only worth testing further if the in-spike excess is negative in at least
3 of 4 eras since 1950. Run from research/: python3 scripts/b154.py"""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
sp=pd.Series(spike,index=idx)
for L in (2,3):
    r=RES[L]; ex=(r-rf.reindex(r.index).fillna(0)); s=sp.reindex(r.index).fillna(False).astype(bool)
    print(f"=== dip reserve in {L}x funds: annualised excess over T-bills (share of days in spike)")
    for a,b in [("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]:
        e=ex[a:b]; k=s[a:b]
        print(f"   {a}-{b}: in spikes {e[k].mean()*252:+6.1%} ({k.mean():.0%} of days)   outside {e[~k].mean()*252:+6.1%}")
