"""Batch 113: refresh batch 53's 'odds of 20%+ a year' with the dip reserve as it now runs. Batch 53 gave the reserve a flat T-bills + 3%;
here it is simulated (batch 86 method): dip rules A + C with the 3-year off-switch, plus the calendar trades (turn-of-month, pre-holiday)
when idle, in a 3x (C) or 2x (B) total-market fund (Fama-French, T-bill financing, 0.95% fee, 4bp per side). Rule B (QQQ IBS) is left
out (no reliable pre-2000 data, and it failed before 2000). Windows start 1950 (the reserve needs a 200-day + 3-year warm-up from 1945).
Not a candidate: an expectations refresh. Pre-registered: the PLAYBOOK planning ranges change only if the 10-year median moves by more
than 2 points vs batch 53. Run from research/: python3 scripts/b113.py"""
import numpy as np, pandas as pd
src=open("scripts/b51.py").read().split('    E=[("1929"')[0].split('if PART=="proxy":\n')[1]
src="\n".join(l[4:] if l.startswith("    ") else l for l in src.split("\n"))
exec(src)
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100-100/(1+up/dn)
def ruleA(p):
    ent=((rsi2(p)<10)&(p>p.rolling(200).mean())).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and pv[i]>ma5[i]: inp=False
        elif not inp and ent[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index)
def ruleC(p): return pd.Series(((p.index.dayofweek==0)&(p.diff()<0)).astype(float),index=p.index)
def gate(pos,p,yrs=3):
    r=p.pct_change(); ex=(r-r.rolling(252).mean()).where(pos.shift(1)>0,0.0)
    return pos.where(ex.rolling(252*yrs,min_periods=252).sum().shift(1)>0,0.0)
def tom_flag(ix):
    s=pd.Series(1,index=ix); per=ix.to_period("M")
    return ((s.groupby(per).cumcount(ascending=False)==0)|(s.groupby(per).cumcount()<=2))
def preh(ix):
    d=ix.values.astype("datetime64[D]"); nx=np.r_[d[1:],d[-1]]; return pd.Series(np.busday_count(d,nx)>1,index=ix)
g=pd.read_pickle("ext/old/GSPC.pkl")["close"]["1945":]; g=g[g.index.dayofweek<5]
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=(ff["Mkt-RF"]+ff["RF"]).reindex(g.index).fillna(0); rfg=ff["RF"].reindex(g.index).ffill().fillna(0)
e=(gate(ruleA(g),g)+gate(ruleC(g),g)).clip(upper=1).shift(1).fillna(0)
cal=pd.Series(np.where(e>0,0,(tom_flag(g.index)|preh(g.index)).astype(float)),index=g.index)
x=e+cal
RES={L:rfg+x*((L*mk-(L-1)*rfg-0.0095/252)-rfg)-x.diff().abs().fillna(0)*0.0004 for L in (2,3)}
def roll(r,y):
    q=(1+r).cumprod(); n=252*y; c=(q.shift(-n)/q)**(1/y)-1; return c.dropna()
def acct(core,X,res):
    ix=core["1950":].index; core=core.reindex(ix).fillna(0)
    sl=rf.reindex(ix).fillna(0)+X/252; rs=res.reindex(ix).fillna(0) if res is not None else rf.reindex(ix).fillna(0)+0.03/252
    df=pd.DataFrame({"c":core,"s":sl,"r":rs}); m=df.index.to_period("M").values
    out=[];vals=np.array([0.6,0.25,0.15])
    for i,row in enumerate(df.values):
        if i>0 and m[i]!=m[i-1]: vals=vals.sum()*np.array([0.6,0.25,0.15])
        t0=vals.sum(); vals=vals*(1+row); out.append(vals.sum()/t0-1)
    return pd.Series(out,index=ix)
print(f"reserve alone 1950-2026 CAGR: 2x {(1+RES[2]['1950':]).prod()**(252/len(RES[2]['1950':]))-1:.1%}, 3x {(1+RES[3]['1950':]).prod()**(252/len(RES[3]['1950':]))-1:.1%}")
print(f"{'series (windows from 1950)':52s}{'5y med':>8s}{'5y>=20%':>8s}{'5y<0':>6s}{'worst5':>8s} |{'10y med':>8s}{'10y>=20%':>9s}{'worst10':>8s}")
for nm,L in [("B",2),("C",3)]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]
    for X in (0.0,0.10,0.20):
        for rl,res in [("reserve T-bills+3% (b53)",None),("reserve simulated",RES[L])]:
            r=acct(core,X,res); a=roll(r,5); b=roll(r,10)
            print(f"{nm} acct, BTC sleeve T-bills+{X:.0%}, {rl:26s}{a.median():8.1%}{(a>=0.2).mean():8.0%}{(a<0).mean():6.0%}{a.min():8.1%} |{b.median():8.1%}{(b>=0.2).mean():9.0%}{b.min():8.1%}",flush=True)
