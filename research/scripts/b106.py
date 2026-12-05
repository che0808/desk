"""Batch 106: execution honesty check for the BTC sleeve. The backtest switches BTC exposure on any calendar day (7-day crypto prices),
but IBIT/FBTC only trade on NYSE days. Rebuild the sleeve so exposure can only change at a NYSE close (weekend/holiday moves ride on the
position held), with (a) MAs on 7-day prices sampled at the NYSE close, (b) MAs counted in NYSE days. Pre-registered: no adoption;
if the realistic version costs >1 point/yr in the whole account, the PLAYBOOK's expectations get corrected. Usage: python3 b106.py"""
_b=open("b50.py").read(); exec(_b.split("cC=pd.read_pickle")[0])
exec(open("b77.py").read().split("phi=preh(idx)")[0].split("exec(open(\"b52.py\")")[0]) if False else None
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
adj=btc-base
def nyse_sleeve(p,mode):
    pi=p.reindex(idx,method="ffill")                     # BTC price at each NYSE close (UTC-day close as proxy)
    if mode=="cal": w=(sum((p>p.rolling(n).mean()).astype(float) for n in (20,50,100))/3).reindex(idx,method="ffill")
    else: w=sum((pi>pi.rolling(n).mean()).astype(float) for n in (20,50,100))/3
    r=pi.pct_change().fillna(0); e=w.shift(1).fillna(0); c=cash
    return e*r+(1-e)*c-e.diff().abs().fillna(0)*0.001   # same cost as the backtested sleeve
V=[("as backtested (7-day switching)",base),("NYSE-day switching, 7-day MAs",nyse_sleeve(bp,"cal")),("NYSE-day switching, NYSE-day MAs",nyse_sleeve(bp,"nyse"))]
for nm,s in V:
    s=s+adj
    a=m2(s,"2015","2020"); b=m2(s,"2021","2026-11")
    print(f"BTC sleeve {nm:34s} 2015-20 {a[0]:6.1%}/DD{a[1]:3.0%}  2021-26 {b[0]:6.1%}/DD{b[1]:3.0%}",flush=True)
    for vn,core in [("B",cB),("C",cC)]:
        rr,_=mixr([core,s,dip_res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"   {vn}: 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
# weekend share of BTC's moves
lr=np.log(bp).diff().dropna()["2015":]; wk=lr.index.dayofweek>=5
print(f"share of BTC days on weekends {wk.mean():.0%}; mean daily move weekend {lr[wk].mean()*1e4:+.1f}bp vs weekday {lr[~wk].mean()*1e4:+.1f}bp; abs move weekend {lr[wk].abs().mean():.2%} vs weekday {lr[~wk].abs().mean():.2%}")
