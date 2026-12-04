"""Batch 93: how often to re-pick the core (monthly vs every 2 months vs quarterly) on the b22 SIMPLE proxy (12-month lookback), 1929-2026.
Pre-registered: change only if a slower schedule is no worse than 0.3 pts/yr in every era (it saves trades). Usage (from research/): python3 scripts/b93.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
src=src.replace("if me.iloc[i] and i > 260:","if me.iloc[i] and i > 260 and idx[i].month % FREQ == 0:")
assert "FREQ" in src
exec(src)
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
print(f"{'SIMPLE proxy (oil on)':28s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
for FREQ,nm in [(1,"monthly (current)"),(2,"every 2 months"),(3,"quarterly")]:
    r=run("simple"); print(f"{nm:28s}"+"".join(f"{met(r[a:b])[0]:9.1%}/DD{met(r[a:b])[1]:3.0%} " for a,b in E),flush=True)
