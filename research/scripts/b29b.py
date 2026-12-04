"""Batch 29b: what should the dip reserve (15% of account) hold while idle? (2007-2026; trio needs SSO/QLD)."""
exec(open("b12b.py").read().split('def rep(')[0])
A=pd.read_pickle("ext/b21a.pkl"); core=A["SIMPLE k5 10%/25% (adopted)"].reindex(idx).fillna(0)
# deployed fraction of the reserve each day (same sizing as trio_gated: each rule 0.5x exposure, cap 0.5x, = whole reserve)
ex=[]
for (a,s),(p,pos) in TP.items(): ex.append(gate(pos,p).shift(1))
e=(pd.concat(ex,axis=1).fillna(0)*0.5).sum(axis=1).reindex(idx).fillna(0); dfrac=np.minimum(1,e/0.5)
px=lambda s: F[s]["adj"].pct_change().reindex(idx).fillna(0)
spy=px("SPY"); ief=px("IEF") if "IEF" in F else None
ma=F["SPY"]["adj"].rolling(200).mean().reindex(idx).ffill(); trend=(F["SPY"]["adj"].reindex(idx).ffill()>ma).shift(1).fillna(False)
idle={"T-bills (current)":cash,"SPY 1x + 200d trend":np.where(trend,spy,cash),"SPY buy&hold":spy}
if ief is not None: idle["IEF (7-10y Treasuries)"]=ief
print(f"reserve deployed on {(dfrac>0).mean():.0%} of days, average {dfrac.mean():.0%}")
def rep(nm,r):
    out=[nm]
    for a_,b_ in [("2008","2014"),("2015","2020"),("2021","2026-11"),("2008","2026-11")]:
        x=m2(r,a_,b_); out.append(f"{x[0]:5.1%}/DD{x[1]:3.0%}")
    yr=(1+r["2008":"2026-11"]).groupby(r["2008":"2026-11"].index.year).prod()-1
    print(f"{out[0]:34s} 08-14 {out[1]}  15-20 {out[2]}  21-26 {out[3]}  08-26 {out[4]}  worst yr {yr.min():+.0%}",flush=True)
for nm,ir in idle.items():
    ir=pd.Series(ir,index=idx).astype(float)
    res=dip_res+(1-dfrac)*(ir-cash)-pd.Series(np.abs(np.diff(np.r_[0,dfrac.values])),index=idx)*0.0004*(nm!="T-bills (current)")
    rep("idle in "+nm,mix3([core,btc,res],[0.6,0.25,0.15]))
rep("REF: 75/25 core/BTC, no dip reserve",mix3([core,btc],[0.75,0.25]))
