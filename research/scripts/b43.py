"""Batch 43: independent check of the BTC sleeve rule (exposure = average of [price > 20/50/100-day MA], next day, 0.1% per unit switched)
on volatile assets it was never tuned on. Benchmarks: buy & hold, and buy & hold scaled to the same volatility (rest in T-bills).
Null: the same exposure series shifted to random times (200 draws). Futures (=F) are continuous front-month prices with roll jumps -> ETFs
preferred where they exist; crypto list = large coins as of early 2018 (includes ones that later faded, to limit survivorship)."""
import json, urllib.request, os, numpy as np, pandas as pd
A={"GLD":"gold ETF","SLV":"silver ETF","USO":"oil ETF","UNG":"nat gas ETF","CPER":"copper ETF","GC=F":"gold futures","SI=F":"silver futures",
   "HG=F":"copper futures","^HSI":"Hong Kong","^KS11":"Korea","^BVSP":"Brazil",
   "ETH-USD":"ETH","XRP-USD":"XRP","LTC-USD":"LTC","BCH-USD":"BCH","ADA-USD":"ADA","XLM-USD":"XLM","EOS-USD":"EOS","TRX-USD":"TRX"}
def yb(sym):
    f=f"ext/intl/b43_{sym.replace('^','').replace('=','_')}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=0&period2=1796000000&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    adj=(d["indicators"].get("adjclose") or [{}])[0].get("adjclose") or d["indicators"]["quote"][0]["close"]
    s=pd.Series(adj,index=pd.to_datetime(d["timestamp"],unit="s").normalize()).dropna(); s=s[s>0]; s=s[~s.index.duplicated(keep="last")]
    pd.to_pickle(s,f); return s
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=ff["RF"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/(365 if CRYPTO else 252); return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
rng=np.random.default_rng(11); rows=[]
for sym,nm in A.items():
    CRYPTO=sym.endswith("-USD")
    try: p=yb(sym)
    except Exception as ex: print(nm,"failed",ex); continue
    p=p[:"2026-11"]; r=p.pct_change(); r[r.abs()>(0.6 if CRYPTO else 0.3)]=np.nan; r=r.fillna(0)
    per=365 if CRYPTO else 252
    c=(rf.reindex(p.index).ffill().fillna(0.0001)*(252/per))
    w=sum((p>p.rolling(n).mean()).astype(float) for n in (20,50,100))/3
    x=pd.DataFrame({"r":r,"w":w.shift(1),"c":c}).iloc[101:]
    tr=x.w*x.r+(1-x.w)*x.c-x.w.diff().abs().fillna(0)*0.001
    k=tr.std()/x.r.std(); same=x.c+k*(x.r-x.c)
    a,b,h=met(tr),met(same),met(x.r)
    half=x.index[len(x)//2]
    d1=met(tr[:half])[0]-met(same[:half])[0]; d2=met(tr[half:])[0]-met(same[half:])[0]
    nn=[]
    for _ in range(200):
        ws=np.roll(x.w.values,int(rng.integers(60,len(x)-60))); t2=ws*x.r.values+(1-ws)*x.c.values; nn.append(met(pd.Series(t2))[0])
    rows.append(dict(asset=nm,start=x.index[0].year,bh=h[0],bh_dd=h[1],trend=a[0],trend_dd=a[1],same_risk=b[0],same_dd=b[1],
                     extra=a[0]-b[0],first_half=d1,second_half=d2,beats_null=np.mean(np.array(nn)<a[0]),avg_exposure=x.w.mean()))
T=pd.DataFrame(rows).set_index("asset"); pd.set_option("display.width",230)
f={c:"{:+.1%}".format for c in ["bh","bh_dd","trend","trend_dd","same_risk","same_dd","extra","first_half","second_half"]}; f.update({"beats_null":"{:.0%}".format,"avg_exposure":"{:.0%}".format})
print(T.to_string(formatters=f))
for grp,mask in [("commodities (ETFs)",T.index.str.contains("ETF")),("commodities (futures)",T.index.str.contains("futures")),
                 ("stock indices",T.index.isin(["Hong Kong","Korea","Brazil"])),("crypto ex-BTC",~T.index.str.contains("ETF|futures|Hong|Korea|Brazil"))]:
    g=T[mask]
    if len(g): print(f"{grp:22s} n={len(g)}: trend beats same-risk B&H {np.mean(g.extra>0):.0%}, both halves {np.mean((g.first_half>0)&(g.second_half>0)):.0%}, smaller DD {np.mean(g.trend_dd<g.same_dd):.0%}, median extra {g.extra.median():+.1%}/yr, median null pct {g.beats_null.median():.0%}")
