"""Batch 42: the three dip rules on 14 international indices (fixed rules, no tuning).
 A: RSI(2)<10 and close > 200-day avg -> buy at close, sell at first close above the 5-day avg.
 B: IBS=(close-low)/(high-low) < 0.2 -> buy at close, sell next close.
 C: Monday (local) and index down on the day -> buy at close, sell Tuesday close.
Edge = mean return on held days minus the market's mean daily return in the same period, after 5bp per side; t-stat; and the
share of 200 circularly-shifted position series (same trades, random timing) that the real rule beats. Price indices (no dividends)."""
import json, urllib.request, os, numpy as np, pandas as pd
IDX={"^N225":"Japan","^FTSE":"UK","^GDAXI":"Germany","^HSI":"Hong Kong","^GSPTSE":"Canada","^FCHI":"France","^SSMI":"Switzerland",
     "^AEX":"Netherlands","^STOXX50E":"Euro Stoxx 50","^AXJO":"Australia","^KS11":"Korea","^TWII":"Taiwan","^BVSP":"Brazil","^MXX":"Mexico"}
def ohlc(sym):
    f=f"ext/intl/ohlc_{sym.strip('^')}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=0&period2=1796000000&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    tz=d["meta"].get("exchangeTimezoneName","UTC"); q=d["indicators"]["quote"][0]
    ix=pd.to_datetime(d["timestamp"],unit="s",utc=True).tz_convert(tz).tz_localize(None).normalize()
    x=pd.DataFrame({k:q[k] for k in ["open","high","low","close"]},index=ix).dropna(subset=["close"]); x=x[~x.index.duplicated(keep="last")]
    pd.to_pickle(x,f); return x
def rsi2(p):
    d=p.diff(); up=d.clip(lower=0).ewm(alpha=.5,adjust=False).mean(); dn=(-d.clip(upper=0)).ewm(alpha=.5,adjust=False).mean(); return 100-100/(1+up/dn)
def posA(p):
    r=rsi2(p).values; m200=p.rolling(200).mean().values; m5=p.rolling(5).mean().values; v=p.values; pos=np.zeros(len(p)); s=0
    for i in range(len(p)):
        if s==0 and r[i]<10 and v[i]>m200[i]: s=1
        elif s==1 and v[i]>m5[i]: s=0
        pos[i]=s
    return pd.Series(pos,index=p.index)
rng=np.random.default_rng(5)
def edge(ret,pos,a,b):
    x=pd.DataFrame({"r":ret,"h":pos.shift(1)}).dropna()[a:b]
    if len(x)<500 or x.h.sum()<20: return None
    held=x.h>0; cost=pos.diff().abs().reindex(x.index).fillna(0)*0.0005
    rr=x.r*x.h-cost; ex=rr[held].mean()-x.r.mean()
    t=ex/(x.r[held].std()/np.sqrt(held.sum()))
    nn=[]
    for _ in range(200):
        hs=np.roll(x.h.values,int(rng.integers(50,len(x)-50))); nn.append((x.r.values*hs)[hs>0].mean()-x.r.mean())
    return ex*1e4, t, np.mean(np.array(nn)<ex), int(held.sum())
rows=[]
for sym,nm in IDX.items():
    o=ohlc(sym); o=o[:"2026-11"]; p=o.close; ret=p.pct_change(); ret[ret.abs()>0.25]=np.nan
    okhl=(o.high>o.low)&(o.high>=o.close)&(o.low<=o.close)
    ibs=((o.close-o.low)/(o.high-o.low)).where(okhl)
    P={"A RSI2 dip":posA(p),"B IBS<0.2":(ibs<0.2).astype(float).where(ibs.notna(),0.0),
       "C Monday-down":pd.Series(((p.index.dayofweek==0)&(p.diff()<0)).astype(float),index=p.index)}
    for rule,pos in P.items():
        for a,b in [("1970","1999"),("2000","2009"),("2010","2026")]:
            e=edge(ret,pos,a,b)
            if e: rows.append(dict(market=nm,rule=rule,period=f"{a}-{b[2:]}",bp_per_day=e[0],t=e[1],beats_null=e[2],days=e[3]))
T=pd.DataFrame(rows); pd.set_option("display.width",220)
S=T.groupby(["rule","period"]).agg(markets=("market","count"),positive=("bp_per_day",lambda v:np.mean(v>0)),median_bp=("bp_per_day","median"),
    t_gt_2=("t",lambda v:np.mean(v>2)),median_null_pct=("beats_null","median"))
print("Excess return per held day vs the market's average day (basis points, after 5bp/side), across markets:")
print(S.to_string(formatters={"positive":"{:.0%}".format,"median_bp":"{:+.1f}".format,"t_gt_2":"{:.0%}".format,"median_null_pct":"{:.0%}".format}))
print("\nPer market, 2010-26:")
print(T[T.period=="2010-26"].pivot(index="market",columns="rule",values="bp_per_day").round(1).to_string())
T.to_csv("ext/b42_rows.csv",index=False)
