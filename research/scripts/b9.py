import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
cm=pd.read_pickle("ext/cm/btc.pkl"); p=cm.PriceUSD.dropna(); r=p.pct_change()
TBF={2010:0.14,2011:0.05,2012:0.09,2013:0.06,2014:0.03,2015:0.05,2016:0.32,2017:0.93,2018:1.94,2019:2.06,2020:0.37,2021:0.05,2022:2.02,2023:5.07,2024:4.97,2025:4.2,2026:3.7}
c=pd.Series([TBF[d.year]/100/365 for d in p.index],index=p.index)
def trendw(wins=(20,50,100)): return sum((p>p.rolling(k).mean()).astype(float) for k in wins)/len(wins)
def sleeve(w,cost):
    w=w.clip(0,None).fillna(0); return w.shift(1)*r+(1-w.shift(1)).clip(lower=0)*c-(w.shift(1)-1).clip(lower=0)*(c+0.03/365)-w.diff().abs()*cost
def st(x,a,b):
    x=x[a:b].dropna(); y=len(x)/365; e=(1+x).cumprod(); return (1+x).prod()**(1/y)-1,(1-e/e.cummax()).max()
eras=[("2011","2014"),("2015","2018"),("2019","2022"),("2023","2026-11")]
def rep(nm,x):
    print(f"{nm:52s} "+"  ".join(f"{a[2:4]}-{b[2:4]} {st(x,a,b)[0]:+6.0%}/DD{st(x,a,b)[1]:3.0%}" for a,b in eras),flush=True)
w0=trendw()
print("=== 1. BTC trend sleeve (20/50/100d) in an untouched era, cost 0.5%/side early, 0.2% later ===")
cost=pd.Series(np.where(p.index<"2015",0.005,0.002),index=p.index)
rep("buy & hold BTC",r)
rep("trend sleeve (chosen rule)",sleeve(w0,cost))
print("=== 2. on-chain filters on the sleeve (thresholds from 2011-2018 only) ===")
mv=cm.CapMVRVCur.reindex(p.index).ffill()
tr=mv[:"2018"]
for q in [0.8,0.9]:
    hi=tr.quantile(q); rep(f"sleeve, cash when MVRV > {hi:.2f} (train {q:.0%} pct)",sleeve(w0.where(mv.shift(0)<=hi,0),cost))
for lo in [1.0]:
    rep(f"sleeve + full BTC whenever MVRV < {lo}",sleeve(np.maximum(w0,(mv<lo).astype(float)),cost))
    rep(f"sleeve + extra 0.5x when MVRV < {lo}",sleeve(w0+0.5*(mv<lo),cost))
aa=cm.AdrActCnt.reindex(p.index).ffill().rolling(30).mean()
rep("sleeve x (active addresses 30d > 365d avg)",sleeve(w0*(aa>aa.rolling(365).mean()),cost))
rep("sleeve, half size when addresses falling",sleeve(w0*np.where(aa>aa.rolling(365).mean(),1,0.5),cost))
hr=cm.HashRate.reindex(p.index).ffill(); rib=hr.rolling(30).mean()>hr.rolling(60).mean()
rep("sleeve x hash-ribbon healthy (30d>60d)",sleeve(w0*rib,cost))
rep("sleeve, full BTC 60d after hash-ribbon recovery",sleeve(np.maximum(w0,(rib&~rib.shift(1).fillna(True)).astype(float).replace(0,np.nan).ffill(limit=60).fillna(0)),cost))
print(f"\nCurrent: MVRV {mv.iloc[-1]:.2f}, trend score {w0.iloc[-1]:.2f}, addresses {'rising' if aa.iloc[-1]>aa.rolling(365).mean().iloc[-1] else 'falling'}, hash ribbon {'healthy' if rib.iloc[-1] else 'capitulation'}")
pd.to_pickle(dict(mv=mv,w0=w0),"ext/cm/b9.pkl")
