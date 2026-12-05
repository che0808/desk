"""Batch 98: a mid/small-cap trend leg (Fama-French size portfolios, 2x with the 200-day filter) beside the S&P and Nasdaq legs.
SIMPLE proxy 1929-2026. Variants: QQQ leg = 50% Nasdaq + 50% mid-cap; QQQ leg = mid-cap. Pre-registered: better in all five eras
without a deeper drop. Caveat: small-cap index returns pre-1990 have stale-price autocorrelation that flatters trend rules, so the
smallest-size result is shown only for reference. Usage (from research/): python3 scripts/b98.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
exec(src)
ME=pd.read_pickle("ext/Portfolios_Formed_on_ME_daily.pkl").reindex(idx)
legQ0=legQ.copy()
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
print(f"{'SIMPLE proxy':40s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
for nm,lq in [("current (S&P + Nasdaq legs)",legQ0),
              ("QQQ leg = 50% Nasdaq + 50% mid-cap (Med 40)",0.5*legQ0+0.5*trend_stream(ME["Med 40"],200).fillna(rf)),
              ("QQQ leg = mid-cap (Med 40)",trend_stream(ME["Med 40"],200).fillna(rf)),
              ("(ref) QQQ leg = 50% Nasdaq + 50% small (Lo 30)",0.5*legQ0+0.5*trend_stream(ME["Lo 30"],200).fillna(rf))]:
    legQ=lq; r=run("simple")
    print(f"{nm:40s}"+"".join(f"{met(r[a:b])[0]:9.1%}/DD{met(r[a:b])[1]:3.0%} " for a,b in E),flush=True)
