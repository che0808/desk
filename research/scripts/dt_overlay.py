import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
TB={2014:0.03,2015:0.05,2016:0.32,2017:0.93,2018:1.94,2019:2.06,2020:0.37,2021:0.05,2022:2.02,2023:5.07,2024:4.97,2025:4.2,2026:3.7}
core=pd.read_pickle("ext/core_new.pkl")
idx=core["2014":].index
cs=pd.Series([TB.get(d.year,3.7)/100/252 for d in idx],index=idx)
Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True)
def trendsleeve(p,wins=(20,50,100)):
    p=p.dropna(); r=p.pct_change(); c=cs.reindex(p.index).ffill().fillna(0.0001)
    w=sum((p>p.rolling(k).mean()).astype(float) for k in wins)/len(wins)
    x=(1+(w.shift(1)*r+(1-w.shift(1))*c-w.diff().abs()*0.002)).cumprod()
    return x.reindex(idx,method="ffill").pct_change().fillna(0)
btc=trendsleeve(Y["BTC-USD"])
def mix(core,sl,w=0.3):
    a_,b_=1-w,w; out=[]
    for t in idx:
        a_*=1+core[t]; b_*=1+sl[t]; tot=a_+b_; out.append(tot)
        if (t+pd.offsets.BDay(1)).month!=t.month: a_,b_=tot*(1-w),tot*w
    return pd.Series(out,index=idx).pct_change().fillna(0)
base=mix(core,btc)
Cl=pd.read_pickle("ext/dt/close.pkl")
def rsi2(s,lo=10):
    p=Cl[s].dropna(); r=p.pct_change()
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); rsi=100-100/(1+up/dn)
    ma200=p.rolling(200).mean(); ma5=p.rolling(5).mean(); pos=[]; inn=False
    for t in p.index:
        if not inn and rsi[t]<lo and p[t]>ma200[t]: inn=True
        elif inn and p[t]>ma5[t]: inn=False
        pos.append(1.0 if inn else 0.0)
    pos=pd.Series(pos,index=p.index)
    # excess over cash, financed on margin at T-bill+0.5%
    ex=pos.shift(1)*(r-cs.reindex(p.index).ffill().fillna(0)-0.005/252)-pos.diff().abs()*0.0002
    return ex.reindex(idx).fillna(0), pos.reindex(idx).fillna(0)
def met(r,a,b):
    x=r[a:b]; y=len(x)/252; eq=(1+x).cumprod(); return (1+x).prod()**(1/y)-1,(1-eq/eq.cummax()).max()
def rep(nm,r):
    A=met(r,"2015","2020"); B=met(r,"2021","2026-11"); Cc=met(r,"2015","2026-11")
    print(f"{nm:46s} 15-20 {A[0]:5.1%}/DD{A[1]:3.0%}  21-26 {B[0]:5.1%}/DD{B[1]:3.0%}  all {Cc[0]:5.1%}/DD{Cc[1]:3.0%} ratio {Cc[0]/Cc[1]:.2f}",flush=True)
rep("chosen (70 core / 30 BTC trend)",base)
for s in ["SPY","QQQ"]:
    ex,pos=rsi2(s)
    for k in [0.5,1.0,1.5]:
        rep(f"+ RSI2 {s} dip overlay {k:.1f}x of account",base+k*ex)
exS,_=rsi2("SPY"); exQ,_=rsi2("QQQ")
for k in [0.5,1.0]:
    rep(f"+ RSI2 SPY and QQQ each {k:.1f}x",base+k*exS+k*exQ)
for lo in [5,20]:
    ex,_=rsi2("SPY",lo); rep(f"+ RSI2 SPY 1.0x, threshold {lo}",base+ex)
# random-timing null: same number of in-market days, random blocks
rng=np.random.default_rng(0); ex,pos=rsi2("SPY"); spyx=(Cl["SPY"].pct_change().reindex(idx).fillna(0)-cs-0.005/252)
res=[]
for i in range(200):
    sh=np.roll(pos.values,rng.integers(50,len(pos)-50)); res.append(met(base+pd.Series(sh,index=idx)*spyx,"2015","2026-11")[0])
print(f"null (same overlay with shuffled timing, 200 runs): median {np.median(res):.1%}, 95th pct {np.percentile(res,95):.1%}")
