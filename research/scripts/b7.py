exec(open("b6.py").read().split('print("=== baseline')[0])
import warnings; warnings.filterwarnings("ignore")
def tstat(x): return x.mean()/x.std()*np.sqrt(len(x)) if len(x)>2 else np.nan
print("=== 5. Independent early era 1993-2007 (rules fixed, never fit on these years) ===")
for a,rule in [("SPY","RSI2<10 & uptrend, exit >5d avg"),("SPY","Monday down -> hold Tuesday"),("QQQ","IBS<0.2 hold 1d"),("SPY","IBS<0.2 hold 1d"),("DIA","IBS<0.2 hold 1d"),("MDY","IBS<0.2 hold 1d")]:
    p,S=signals(a); pos=S[rule]; r=p.pct_change(); ps=pos.shift(1)>0
    for x,y in [("1993","2007")]:
        rr=r[x:y]; inn=rr[ps[x:y]]
        print(f"  {a} {rule:34s} {x}-{y}: {len(inn):4d} days in, {inn.mean()*1e4:+5.1f}bp/day vs {rr.mean()*1e4:+4.1f} avg, excess t={tstat(inn-rr.mean()):.1f}")
print("=== 1. Overlap with the core: trio performance on days the core is losing ===")
core=M[0.03].reindex(idx).fillna(0); ov,e=build(vehicle=True)
cdd=(1+core).cumprod(); dd=1-cdd/cdd.cummax()
for lab,m in [("core drawdown <10%",dd<0.10),("core drawdown 10-20%",(dd>=0.10)&(dd<0.20)),("core drawdown >=20%",dd>=0.20)]:
    print(f"  {lab:24s}: {m.mean():.0%} of days, trio add-on avg {ov[m].mean()*252:+.1%}/yr-equivalent, core {core[m].mean()*252:+.1%}")
print(f"  daily correlation trio vs core: {ov[e>0].corr(core[e>0]):.2f} (on trio days)")
print("=== 2. Calendar events on SPY (train 1993-2012 / test 2013-2026) ===")
p=F["SPY"]["adj"]; r=p.pct_change(); D=p.index
bd=pd.bdate_range(D[0],D[-1]); hol=bd.difference(D)
pre_hol=pd.Series(False,index=D)
for h in hol:
    prev=D[D<h]
    if len(prev): pre_hol[prev[-1]]=True
nfp=pd.Series(False,index=D)  # jobs report = first Friday of month (approximation)
for per,g in pd.Series(D,index=D).groupby(D.to_period("M")):
    fr=g[g.dt.dayofweek==4]
    if len(fr): nfp[fr.iloc[0]]=True
pre_nfp=nfp.shift(-1,fill_value=False)
for lab,m in [("pre-holiday day",pre_hol),("jobs-report Friday",nfp),("day before jobs report",pre_nfp)]:
    out=[]
    for x,y in [("1993","2012"),("2013","2026")]:
        rr=r[x:y]; mm=m[x:y]; out.append(f"{rr[mm].mean()*1e4:+5.1f}bp vs {rr.mean()*1e4:+4.1f} (n={mm.sum()}, t={tstat(rr[mm]-rr.mean()):.1f})")
    print(f"  {lab:24s} train {out[0]} | test {out[1]}")
print("=== 3. IBS on other tech-heavy ETFs (robustness only) ===")
R=pd.read_pickle("ext/mr_scan.pkl")
print(R[R.sig.eq("IBS<0.2 hold 1d")&R.asset.isin(["QQQ","XLK","SMH","SPY","IWM","DIA"])][["asset","ex_tr","t_tr","ex_te","t_te"]].round(1).to_string(index=False))
print("=== 4. BTC day-of-week (train 2015-20 / test 2021-26) ===")
b_=F["BTC-USD"]["adj"].pct_change()
for x,y in [("2015","2020"),("2021","2026")]:
    g=b_[x:y].groupby(b_[x:y].index.dayofweek).agg(["mean","std","count"])
    print(f"  {x}-{y}: "+" ".join(f"{['Mo','Tu','We','Th','Fr','Sa','Su'][i]} {g.loc[i,'mean']*1e4:+.0f}bp(t={g.loc[i,'mean']/g.loc[i,'std']*np.sqrt(g.loc[i,'count']):.1f})" for i in g.index))
