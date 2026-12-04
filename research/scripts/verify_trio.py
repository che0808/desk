# Independent re-implementation of the three dip rules (fresh code; Wilder RSI; explicit trade lists)
import json, pandas as pd, numpy as np
def broker(sym):
    d=[x for x in json.load(open("ext/broker/spyqqq_split.json"))["data"]["results"] if x["symbol"]==sym][0]["bars"]
    df=pd.DataFrame(d); df.index=pd.to_datetime(df.begins_at).dt.tz_localize(None).dt.normalize()
    return df[["open_price","high_price","low_price","close_price"]].astype(float).set_axis(["o","h","l","c"],axis=1)
def yahoo(sym):
    f=pd.read_pickle("ext/etf/ohlc.pkl")[sym]; return f[["open","high","low","close"]].set_axis(["o","h","l","c"],axis=1)["2008":]
def wilder_rsi(c,n=2):
    ch=c.diff(); g=ch.clip(lower=0); l=-ch.clip(upper=0)
    ag=g.ewm(alpha=1/n,adjust=False).mean(); al=l.ewm(alpha=1/n,adjust=False).mean()
    return 100-100/(1+ag/al)
def trades_A(df):
    c=df.c; r=wilder_rsi(c); m200=c.rolling(200).mean(); m5=c.rolling(5).mean(); T=[]; entry=None
    for i in range(200,len(c)):
        if entry is None and r.iloc[i]<10 and c.iloc[i]>m200.iloc[i]: entry=i
        elif entry is not None and c.iloc[i]>m5.iloc[i]: T.append((c.index[entry],c.index[i],c.iloc[i]/c.iloc[entry]-1,i-entry)); entry=None
    return pd.DataFrame(T,columns=["in","out","ret","days"])
def trades_B(df):
    ibs=(df.c-df.l)/(df.h-df.l); T=[]
    for i in range(len(df)-1):
        if df.h.iloc[i]>df.l.iloc[i] and ibs.iloc[i]<0.2: T.append((df.index[i],df.index[i+1],df.c.iloc[i+1]/df.c.iloc[i]-1,1))
    return pd.DataFrame(T,columns=["in","out","ret","days"])
def trades_C(df):
    T=[]
    for i in range(1,len(df)-1):
        if df.index[i].dayofweek==0 and df.c.iloc[i]<df.c.iloc[i-1]: T.append((df.index[i],df.index[i+1],df.c.iloc[i+1]/df.c.iloc[i]-1,1))
    return pd.DataFrame(T,columns=["in","out","ret","days"])
def summ(T,label,allret):
    out=[]
    for a,b in [("2008","2016"),("2017","2026")]:
        t=T[(T["in"]>=a)&(T["in"]<str(int(b)+1))]
        base=allret[a:b].mean()*1e4
        out.append(f"{len(t):4d} trades, avg {t.ret.mean()*1e4:+5.0f}bp ({t.ret.mean()/t.days.mean()*1e4:+4.0f}bp/day vs {base:+.0f} avg day), win {(t.ret>0).mean():.0%}, t={t.ret.mean()/t.ret.std()*np.sqrt(len(t)):.1f}")
    print(f"{label:22s} 2008-16: {out[0]} | 2017-26: {out[1]}")
for src,fn in [("BROKER",broker),("YAHOO",yahoo)]:
    for sym,rules in [("SPY",[("A RSI2",trades_A),("C Mon-down",trades_C)]),("QQQ",[("B IBS<0.2",trades_B)])]:
        df=fn(sym).dropna(); allret=df.c.pct_change()
        for nm,f in rules: summ(f(df),f"{src} {sym} {nm}",allret)
# agreement of trade dates between sources
for sym,f in [("SPY",trades_A),("QQQ",trades_B),("SPY",trades_C)]:
    a=set(f(broker(sym).dropna())["in"]); b=set(f(yahoo(sym).dropna())["in"])
    print(f"{sym} {f.__name__}: broker {len(a)} vs yahoo {len(b)} entries, same dates {len(a&b)} ({len(a&b)/max(len(a),1):.0%})")
# price agreement
for sym in ["SPY","QQQ"]:
    x=broker(sym).c.pct_change(); y=yahoo(sym).c.pct_change(); j=pd.concat([x,y],axis=1).dropna()
    print(f"{sym} daily return corr broker vs yahoo {j.corr().iloc[0,1]:.5f}, mean abs diff {(j.iloc[:,0]-j.iloc[:,1]).abs().mean()*1e4:.2f}bp")
