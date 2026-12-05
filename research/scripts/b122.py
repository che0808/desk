"""Batch 122: while the oil filter has the core in cash, let that cash take the calendar trades (turn-of-month -1..+3 and the last
session before NYSE holidays) in the market at 1x or 3x, T-bills otherwise. SIMPLE proxy 1950-2026 (batch 60 hook; Fama-French market).
Pre-registered: adopt only if better in all 4 eras (1950-74, 1975-99, 2000-13, 2014-26) with no deeper worst drop in any era;
then a real 2015-26 check. Run from research/: python3 scripts/b122.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
src=src.replace("        if halted or spike[i]: r = rf.iloc[i]","        if halted: r = rf.iloc[i]\n        elif spike[i]: r = OIL.iloc[i]")
assert "OIL.iloc" in src
exec(src)
def tom_flag(ix):
    s=pd.Series(1,index=ix); per=ix.to_period("M")
    return ((s.groupby(per).cumcount(ascending=False)==0)|(s.groupby(per).cumcount()<=2))
def preh(ix):
    d=ix.values.astype("datetime64[D]"); nx=np.r_[d[1:],d[-1]]; return pd.Series(np.busday_count(d,nx)>1,index=ix)
fl=(tom_flag(idx)|preh(idx)).astype(float)
m=mkt.reindex(idx).fillna(0)
sp=pd.Series(spike,index=idx)
print(f"spike days 1950-2026: {sp['1950':].mean():.0%}; calendar days within spikes: {(fl[sp]>0).mean():.0%}")
for a,b in [("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]:
    mm=sp[a:b]; f=fl[a:b][mm]>0
    print(f"  {a}-{b}: in spikes, market on calendar days {m[a:b][mm][f].mean()*1e4:+.1f} bp/day vs other spike days {m[a:b][mm][~f].mean()*1e4:+.1f} (n={f.sum()})")
E=[("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1950","2026")]
print(f"\n{'SIMPLE proxy (2x legs)':40s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E))
for nm,OIL in [("cash during spikes (current)",rf),("calendar trades 1x in spikes",rf+fl*(m-rf)-fl.diff().abs().fillna(0)*0.0004),
               ("calendar trades 3x in spikes",rf+fl*((3*m-2*rf-0.0095/252)-rf)-fl.diff().abs().fillna(0)*0.0004)]:
    r=run("simple"); out=[]
    for a,b in E:
        e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
    print(f"{nm:40s}"+"".join(f"{c:>15s}" for c in out),flush=True)
