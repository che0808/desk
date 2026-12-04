exec(open("b4.py").read().split('print("=== 1.')[0])
R=pd.read_pickle("ext/mr_scan.pkl"); print(R[R.asset.isin(["BTC-USD","ETH-USD"])&R.sig.str.contains("RSI2<10 &|3 down")][["asset","sig","t_tr","t_te","ex_tr","ex_te"]].round(2).to_string(index=False))
trio=[("SPY","RSI2<10 & uptrend, exit >5d avg"),("QQQ","IBS<0.2 hold 1d"),("SPY","Monday down -> hold Tuesday")]
tov,te=ovl(trio,0.5,0.5)
p,S=signals("BTC-USD"); bov,be=ovp(S["RSI2<10 & uptrend, exit >5d avg"],p,0.25,cost=0.004)
base0=base
for nm,ov,e in [("trio only",tov,te),("trio + BTC RSI2 0.25x",tov+bov,te+be)]:
    A=m2(base0+ov,"2015","2020"); B=m2(base0+ov,"2021","2026-11"); C=m2(base0+ov,"2015","2026-11")
    yr=(1+base0+ov).groupby(idx.year).prod()-1
    print(f"{nm:28s} 15-20 {A[0]:5.1%}/DD{A[1]:3.0%} 21-26 {B[0]:5.1%}/DD{B[1]:3.0%} all {C[0]:5.1%}/DD{C[1]:3.0%} ratio {C[0]/C[1]:.2f} | "+" ".join(f"{y%100}:{v:+.0%}" for y,v in yr.items()))
