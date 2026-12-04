"""Batch 81: when the BTC trend sleeve is out of bitcoin, put its idle cash into the core (B or C core) or into SPY 200-day trend,
instead of T-bills. Usage (scratchpad): python3 b81.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
bp=F["BTC-USD"]["adj"]; bw=(sum((bp>bp.rolling(n).mean()).astype(float) for n in (20,50,100))/3).shift(1).reindex(idx).ffill().fillna(0)
spy=F["SPY"]["adj"]; sr=spy.pct_change().reindex(idx).fillna(0); st=(spy>spy.rolling(200).mean()).astype(float).shift(1).reindex(idx).fillna(0)
spyt=st*sr+(1-st)*cash-st.diff().abs().fillna(0)*0.0002
print(f"share of days BTC sleeve fully out: {(bw==0).mean():.0%}, avg cash share {(1-bw).mean():.0%}")
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=reserve(f3); res=cash+ex
    for nm,alt in [("current (T-bills)",cash),("idle BTC cash in the core",core),("idle BTC cash in SPY 200d trend",spyt)]:
        b2=btc+(1-bw)*(alt-cash)
        for lbl,bb in [("",b2)]:
            rr,_=mixr([core,bb,res],[0.6,0.25,0.15],"band5")
            x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
            bf=bb.copy(); bf[idx>="2021"]=(cash-0.20/252)[idx>="2021"]*bw[idx>="2021"]+(1-bw[idx>="2021"])*alt[idx>="2021"]
            rf_,_=mixr([core,bf,res],[0.6,0.25,0.15],"band5"); f=m2(rf_,"2021","2026-11")
            print(f"{vn}: {nm:32s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}  | BTC-fade 2021-26 {f[0]:5.1%}/DD{f[1]:3.0%}",flush=True)
