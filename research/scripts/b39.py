"""Batch 39: honesty audit. Deflated Sharpe ratio (Bailey & Lopez de Prado 2014) for the cores and the whole-account systems,
with the variance of Sharpe ratios across every core variant saved during this research (empirical trial dispersion).
Run in the scratchpad (needs ext/ pickles and b30/b28 harness)."""
import glob, numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0]); exec("def mixA"+_b.split("def mixA")[1].split("scen={")[0])
Mg=pd.read_pickle("ext/b33_margin.pkl"); Sg=pd.read_pickle("ext/b33_simple.pkl")
coreA=Mg["12m equal (current)"]; coreB=Sg["12m equal (current)"]
A_=mixA(coreA.reindex(idx).fillna(0),btc,True)[0]; B_,_=mixr([coreB.reindex(idx).fillna(0),btc,dip_res],[0.6,0.25,0.15],"band5")
# trial dispersion: every daily-return series of a core variant saved in ext/ (2002-26)
srs=[]
for f in glob.glob("ext/*.pkl"):
    try: o=pd.read_pickle(f)
    except Exception: continue
    items=o.items() if isinstance(o,dict) else []
    for k,v in items:
        if isinstance(v,pd.Series) and len(v["2002":"2026-11"])>5000 and 0<v["2002":].std()<0.05 and v["2002":].abs().max()<0.5:
            x=v["2002":"2026-11"].dropna(); srs.append(x.mean()/x.std())
srs=np.array(srs); print(f"core variants found: {len(srs)}; annual Sharpe mean {srs.mean()*np.sqrt(252):.2f}, sd {srs.std()*np.sqrt(252):.2f}")
EM=0.5772156649
def dsr(r,N,vsr):
    r=r.dropna(); T=len(r); sr=r.mean()/r.std(); g3=skew(r); g4=kurtosis(r,fisher=False)
    sr0=np.sqrt(vsr)*((1-EM)*norm.ppf(1-1/N)+EM*norm.ppf(1-1/(N*np.e)))
    z=(sr-sr0)*np.sqrt(T-1)/np.sqrt(1-g3*sr+(g4-1)/4*sr**2)
    return sr*np.sqrt(252), sr0*np.sqrt(252), norm.cdf(z)
v_emp=srs.var()
series={"Margin core 2002-26":coreA["2002":"2026-11"],"SIMPLE core 2002-26":coreB["2002":"2026-11"],
        "A whole account 2015-26":A_["2015":"2026-11"],"B whole account 2015-26":B_["2015":"2026-11"],
        "A whole account 2021-26":A_["2021":"2026-11"],"B whole account 2021-26":B_["2021":"2026-11"]}
NS=(10,100,1000,10000)
print("Probability the Sharpe is real after N independent skill-less tries (null spread = 1/sqrt(T)); expected best-of-N luck Sharpe in brackets")
print(f"{'series':26s}{'Sharpe':>7s}{'CAGR':>7s}{'vol':>6s}" + "".join(f"{'N='+str(n):>16s}" for n in NS) + "   luck-free return (N=1000)")
for nm,r in series.items():
    r=r.dropna(); T=len(r); vnull=1/T; row=[]
    for n in NS:
        s_,s0,p=dsr(r,n,vnull); row.append(f"{p:5.0%} ({s0:4.2f})")
    s_,s0,_=dsr(r,1000,vnull); vol=r.std()*np.sqrt(252); e=(1+r).prod()**(252/T)-1
    print(f"{nm:26s}{s_:7.2f}{e:7.1%}{vol:6.0%}"+"".join(f"{c:>16s}" for c in row)+f"   ~{e-s0*vol:5.1%}/yr")
print(f"(for scale: the {len(srs)} saved core variants have annual Sharpe sd {np.sqrt(v_emp*252):.2f} around {srs.mean()*np.sqrt(252):.2f}; they are highly correlated, so they count as far fewer independent tries)")
# --- the right bar: skill over the S&P 500 scaled to the same volatility (the equity premium is not skill) ---
Cl=pd.read_csv("/home/user/desk/research/data/long_close_fixed.csv",index_col=0,parse_dates=True)
spy=Cl["SPY"].pct_change()+0.018/252
TB={1999:4.7,2000:5.8,2001:3.4,2002:1.6,2003:1.0,2004:1.4,2005:3.2,2006:4.8,2007:4.4,2008:1.4,2009:0.15,2010:0.14,2011:0.05,2012:0.09,2013:0.06,2014:0.03,2015:0.05,2016:0.32,2017:0.93,2018:1.94,2019:2.06,2020:0.37,2021:0.05,2022:2.02,2023:5.07,2024:4.97,2025:4.2,2026:3.7}
cb=pd.Series([TB.get(d.year,3.7)/100/252 for d in Cl.index],index=Cl.index)
print("\nSkill over a same-risk S&P 500 (S&P levered or de-levered to the same volatility, financed at T-bills)")
print(f"{'series':26s}{'CAGR':>7s}{'same-risk SPY':>14s}{'active/yr':>10s}{'IR':>6s}" + "".join(f"{'N='+str(n):>9s}" for n in NS) + "   luck-free active (N=100 / 1000)")
for nm,r in series.items():
    r=r.dropna(); s_=spy.reindex(r.index).fillna(0); c_=cb.reindex(r.index).ffill().fillna(0)
    k=r.std()/s_.std(); bench=c_+k*(s_-c_); act=r-bench; T=len(act)
    e=(1+r).prod()**(252/T)-1; eb=(1+bench).prod()**(252/T)-1; ir=act.mean()/act.std()*np.sqrt(252)
    probs=[dsr(act,n,1/T)[2] for n in NS]; sa=act.std()*np.sqrt(252)
    lf=[(ir-dsr(act,n,1/T)[1])*sa for n in (100,1000)]
    print(f"{nm:26s}{e:7.1%}{eb:14.1%}{e-eb:10.1%}{ir:6.2f}"+"".join(f"{p:9.0%}" for p in probs)+f"   {lf[0]:+5.1%} / {lf[1]:+5.1%}  -> plan ~{eb+max(lf[1],0):5.1%} .. {eb+max(lf[0],0):5.1%}")
