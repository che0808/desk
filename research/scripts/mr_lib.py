import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
F=pd.read_pickle("ext/etf/ohlc.pkl")
VIX=F["^VIX"]["close"]; VIX3=F["^VIX3M"]["close"]
def rsi(p,n=2):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=1/n).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/n).mean(); return 100-100/(1+up/dn)
def stateful(entry,exitc):
    e=entry.values; x=exitc.values; pos=np.zeros(len(e)); inn=False
    for i in range(len(e)):
        if not inn and e[i]: inn=True
        elif inn and x[i]: inn=False
        pos[i]=inn
    return pd.Series(pos,index=entry.index)
def holdn(entry,n):
    e=entry.values.astype(bool); pos=np.zeros(len(e)); left=0
    for i in range(len(e)):
        if e[i]: left=n
        pos[i]=left>0; left=max(left-1,0)
    return pd.Series(pos,index=entry.index)
def signals(s):
    d=F[s].dropna(subset=["close"]); p=d["adj"] if "adj" in d else d["close"]; c=d["close"]; h=d["high"]; l=d["low"]
    ma200=p.rolling(200).mean(); ma5=p.rolling(5).mean(); up=p>ma200; r2=rsi(p)
    ibs=((c-l)/(h-l)).where(h>l)
    bb=p.rolling(20).mean()-2*p.rolling(20).std()
    dn3=(p.diff()<0).rolling(3).sum()==3
    v=VIX.reindex(p.index).ffill(); v3=VIX3.reindex(p.index).ffill()
    S={
     "RSI2<10 & uptrend, exit >5d avg":stateful((r2<10)&up,p>ma5),
     "RSI2<10 no trend filter":stateful(r2<10,p>ma5),
     "RSI2<5 & uptrend":stateful((r2<5)&up,p>ma5),
     "IBS<0.2 hold 1d":(ibs<0.2).astype(float),
     "IBS<0.2 & uptrend hold 1d":((ibs<0.2)&up).astype(float),
     "3 down closes & uptrend, exit >5d avg":stateful(dn3&up,p>ma5),
     "below lower Bollinger & uptrend, exit >5d":stateful((p<bb)&up,p>ma5),
     "10-day low close & uptrend, exit >5d":stateful((p<=p.rolling(10).min())&up,p>ma5),
     "VIX >20% above 10d avg, hold 5d":holdn(v>1.2*v.rolling(10).mean(),5),
     "Monday down -> hold Tuesday":((p.index.dayofweek==0)&(p.diff()<0)).astype(float),
     "VIX backwardation (VIX>VIX3M) hold":(v>v3).astype(float),
     "RSI2<10 & IBS<0.2 & uptrend":stateful((r2<10)&(ibs<0.2)&up,p>ma5),
     "week down >3% & uptrend, hold 5d":holdn((p/p.shift(5)-1<-0.03)&up,5),
     "RSI2 or IBS combo & uptrend":stateful(((r2<10)|(ibs<0.15))&up,p>ma5),
    }
    return p,S
def evaluate(p,pos,split="2013",cost=0.0002):
    r=p.pct_change(); out=[]
    for a,b in [(None,str(int(split)-1)),(split,None)]:
        rr=r[a:b]; ps=pos.shift(1)[a:b].fillna(0)
        inn=rr[ps>0]; tim=(ps>0).mean()
        if len(inn)<30: out.append(None); continue
        sw=pos.diff().abs()[a:b].sum()/ (len(rr)/252)
        ex=inn.mean()-rr.mean(); t=ex/inn.std()*np.sqrt(len(inn))
        net=(ps*rr-pos.diff().abs()[a:b].fillna(0)*cost/2)
        out.append(dict(tim=tim,ann_in=inn.mean()*252-cost/2*sw/max(tim,1e-9)/252*252,ex_bp=ex*1e4,t=t,n=len(inn)))
    return out
