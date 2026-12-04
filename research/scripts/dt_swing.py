exec(open("dt_test.py").read().split('print("=== A/B')[0])
import warnings; warnings.filterwarnings("ignore")
spy=pd.read_pickle("ext/dt/close.pkl")["SPY"]
print("=== F: earnings-style gap drift (gap>5% on volume>3x 50d avg; enter at that day's close), 2014-2026, return minus SPY ===")
vr=V/V.rolling(50).mean().shift(1)
for grp in ["sp500","sp400","sp600"]:
    cols=[s for s in stk if G[s]==grp]
    for hold in [5,20,60]:
        fwd=(C[cols].shift(-hold)/C[cols]-1).sub(spy.shift(-hold)/spy-1,axis=0)
        row=[]
        for side,m in [("UP",(gap[cols]>0.05)&(vr[cols]>3)),("DOWN",(gap[cols]<-0.05)&(vr[cols]>3))]:
            x=fwd.where(m)["2014":"2026-10"].stack()
            a=x[x.index.get_level_values(0)<"2020"]; b=x[x.index.get_level_values(0)>="2020"]
            row.append(f"{side}: 14-19 {a.mean():+.2%} (n{len(a)}) 20-26 {b.mean():+.2%} (n{len(b)})")
        base=fwd["2014":"2026-10"].stack().mean()
        print(f"{grp} hold {hold:2d}d  "+"  |  ".join(row)+f"  | all-stock avg {base:+.2%}",flush=True)
print("=== E: RSI(2) dip buying on index ETFs (buy close when RSI2<10 and price>200d avg; sell when close>5d avg) ===")
Cl=pd.read_pickle("ext/dt/close.pkl")
for s in ["SPY","QQQ","IWM"]:
    p=Cl[s].dropna(); r=p.pct_change()
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); rsi=100-100/(1+up/dn)
    pos=pd.Series(0.0,index=p.index); inn=False
    ma200=p.rolling(200).mean(); ma5=p.rolling(5).mean()
    for i,t in enumerate(p.index):
        if not inn and rsi[t]<10 and p[t]>ma200[t]: inn=True
        elif inn and p[t]>ma5[t]: inn=False
        pos[t]=1.0 if inn else 0.0
    strat=pos.shift(1)*r-pos.diff().abs()*0.0002
    for a,b in [("2000","2012"),("2013","2026")]:
        x=strat[a:b]; bh=r[a:b]; yrs=len(x)/252
        tin=pos[a:b].mean()
        cg=(1+x).prod()**(1/yrs)-1; bg=(1+bh).prod()**(1/yrs)-1
        eq=(1+x).cumprod(); dd=(1-eq/eq.cummax()).max()
        print(f"{s} {a}-{b}: RSI2 {cg:5.1%}/yr DD{dd:3.0%}, in market {tin:4.0%} of days (per-year-in-market {(1+cg)**(1/max(tin,1e-9))-1:5.1%}); buy&hold {bg:5.1%}",flush=True)
