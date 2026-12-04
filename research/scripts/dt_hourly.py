import json, time, urllib.request, pandas as pd, numpy as np
UA={"User-Agent":"Mozilla/5.0"}
def get(sym,interval="1h",rng="730d"):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval={interval}&includePrePost=false"
    d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30))["chart"]["result"][0]
    q=d["indicators"]["quote"][0]
    idx=pd.to_datetime(d["timestamp"],unit="s",utc=True).tz_convert("America/New_York")
    return pd.DataFrame({k:q[k] for k in ["open","close"]},index=idx).dropna()
syms=["SPY","QQQ","IWM","DIA","XLK","XLF","XLE","SMH","TLT","GLD"]
res=[]
for s in syms:
    try: df=get(s); df.to_pickle(f"ext/dt1h/{s}.pkl")
    except Exception as e: print(s,"fail",e); continue
    df["date"]=df.index.date; df["hm"]=df.index.strftime("%H:%M")
    days=[]
    for d,g in df.groupby("date"):
        g=g.set_index("hm")
        if "09:30" not in g.index or "15:30" not in g.index: continue
        days.append(dict(date=d,o=g.loc["09:30","open"],c1=g.loc["09:30","close"],o_last=g.loc["15:30","open"],c=g.loc["15:30","close"]))
    D=pd.DataFrame(days).set_index("date"); D["pc"]=D["c"].shift(1)
    D["first"]=D["c1"]/D["pc"]-1          # overnight + first hour
    D["mid"]=D["o_last"]/D["c1"]-1
    D["last"]=D["c"]/D["o_last"]-1        # last half hour
    D=D.dropna()
    sig=np.sign(D["first"]); r=sig*D["last"]; cost=0.0002  # ~2bp round trip for liquid ETFs
    net=r-cost
    n=len(D); h=n//2
    t=lambda x: x.mean()/x.std()*np.sqrt(len(x))
    big=D["first"].abs()>D["first"].abs().quantile(0.7)
    print(f"{s}: days {n}  corr(first,last)={D['first'].corr(D['last']):+.3f}  follow-first gross {r.mean()*1e4:+.1f}bp/day t={t(r):+.1f}  "
          f"net {net.mean()*1e4:+.1f}bp  1st half {r.iloc[:h].mean()*1e4:+.1f}bp 2nd half {r.iloc[h:].mean()*1e4:+.1f}bp  "
          f"big-move days only {r[big].mean()*1e4:+.1f}bp (n={big.sum()}, t={t(r[big]):+.1f})  mid-day follow {(np.sign(D['first']+D['mid'])*D['last']).mean()*1e4:+.1f}bp",flush=True)
