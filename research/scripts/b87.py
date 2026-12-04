"""Batch 87 (2x version of batch 86): pre-2000 robustness of Version C's dip reserve on its own: 3x S&P (simulated from Fama-French total market, T-bill financing,
0.95% fee) traded by rule A (RSI2) and rule C (Monday down) with the 3-year off-switch, plus the optional calendar trades (TOM, pre-holiday),
vs the same reserve in T-bills. 1950-2026 by era. Usage (scratchpad): python3 b86.py"""
import numpy as np, pandas as pd
exec(open("b72.py").read().split("cB=pd.read_pickle")[0].split("_b=open")[0])
exec("def gate"+open("b11.py").read().split("def gate")[1].split("def trio_gated")[0])
exec("def rsi2"+open("b72.py").read().split("def rsi2")[1].split("cB=pd.read_pickle")[0])
exec("def tom_flag"+open("b52.py").read().split("def tom_flag")[1].split("g=pd.read_pickle")[0])
exec("def preh"+open("b77.py").read().split("def preh")[1].split("ph=preh")[0])
g=pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]["1945":]; g=g[g.index.dayofweek<5]
ff=pd.read_pickle("/home/user/desk/research/ext/F-F_Research_Data_Factors_daily.pkl"); mk=(ff["Mkt-RF"]+ff["RF"]).reindex(g.index).fillna(0); rf=ff["RF"].reindex(g.index).ffill().fillna(0)
f3=2*mk-rf-0.0095/252        # simulated 2x fund (SSO)
A=gate(ruleA(g),g); C=gate(ruleC(g),g)
e=(A+C).clip(upper=1).shift(1).fillna(0)                  # dip exposure (fraction of reserve) on day t
cal=(tom_flag(g.index)|preh(g.index)).astype(float)
cal=pd.Series(np.where(e>0,0,cal),index=g.index)          # calendar trades only when idle
res={"T-bills":rf,"dip rules A+C (2x)":rf+e*(f3-rf)-e.diff().abs().fillna(0)*0.0004,
     "dip rules + calendar trades (2x)":rf+(e+cal)*(f3-rf)-(e+cal).diff().abs().fillna(0)*0.0004,
     "calendar trades only (2x)":rf+pd.Series(np.where(True,tom_flag(g.index)|preh(g.index),0),index=g.index).astype(float)*(f3-rf)}
def met(x):
    q=(1+x).cumprod(); return f"{q.iloc[-1]**(252/len(x))-1:6.1%}/DD{(1-q/q.cummax()).max():3.0%}"
print(f"Reserve on its own (15% of the account). Days in a dip trade: {(e>0).mean():.0%}; calendar days used: {(cal>0).mean():.0%}")
for nm,x in res.items():
    print(f"  {nm:34s} "+"  ".join(f"{a}-{b} {met(x[a:b])}" for a,b in [("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]))
# same-exposure benchmark: calendar flags shuffled to random days within each year (200 draws)
flag=(tom_flag(g.index)|preh(g.index)).astype(float).values; yrs=g.index.year.values; rng=np.random.default_rng(0)
eras=[("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]
def cg(x,a,b):
    z=x[a:b]; return (1+z).prod()**(252/len(z))-1
act=[cg(res["calendar trades only (2x)"],a,b) for a,b in eras]; sims=[]
for _ in range(200):
    fl=flag.copy()
    for y in np.unique(yrs):
        m=yrs==y; fl[m]=rng.permutation(fl[m])
    x=rf+pd.Series(fl,index=g.index)*(f3-rf); sims.append([cg(x,a,b) for a,b in eras])
sims=np.array(sims)
print("Calendar trades only vs the same number of random days (2x):")
for i,(a,b) in enumerate(eras):
    print(f"  {a}-{b}: actual {act[i]:6.1%}  random median {np.median(sims[:,i]):6.1%}  beats {np.mean(act[i]>sims[:,i]):.0%} of random draws")
