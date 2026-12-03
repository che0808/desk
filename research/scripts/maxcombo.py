import pandas as pd, numpy as np, sys
sys.path.insert(0,"scripts"); from lt_engine import cash as cs
res=pd.read_pickle("ext/maxcagr.pkl"); Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True)
btc=Y["BTC-USD"].dropna(); br=btc.pct_change(); csb=cs.reindex(btc.index).ffill().fillna(0.0001)
w=sum((btc>btc.rolling(k).mean()).astype(float) for k in (20,50,100))/3
bt=(1+(w.shift(1)*br+(1-w.shift(1))*csb-w.diff().abs()*0.002)).cumprod()
def met(x,a,b):
    x=x[a:b]; c=(1+x).cumprod(); return c.iloc[-1]**(252/len(x))-1,(1-c/c.cummax()).max()
for key in [("2x funds",1.5),("2x funds",1.75)]:
    base=res[key]; btb=bt.reindex(base.index,method="ffill").pct_change().fillna(0)
    for wb in [0,0.1,0.2,0.3]:
        a_,b_=1-wb,wb; out=[]
        for t in base["2015":].index:
            a_*=1+base[t]; b_*=1+btb[t]; tot=a_+b_; out.append(tot)
            if (t+pd.offsets.BDay(1)).month!=t.month: a_,b_=tot*(1-wb),tot*wb
        m=pd.Series(out,index=base["2015":].index).pct_change().fillna(0)
        x=met(m,"2015","2026-11"); y=met(m,"2022","2026-11"); yr=(1+m).groupby(m.index.year).prod()-1
        print(f"{key[0]} @{key[1]}x + {wb:.0%} BTC trend: 2015-26 {x[0]:5.1%}/DD{x[1]:3.0%} | 2022-26 {y[0]:5.1%} | worst yr {yr.min():+.0%} best {yr.max():+.0%}")
