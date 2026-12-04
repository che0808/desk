import json, urllib.request, pandas as pd, numpy as np
UA={"User-Agent":"Mozilla/5.0"}
for s in ["QQQ","SPY"]:
    out={}
    for itv,rng in [("1h","730d"),("5m","60d")]:
        d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range={rng}&interval={itv}",headers=UA),timeout=30))["chart"]["result"][0]
        q=d["indicators"]["quote"][0]; ix=pd.to_datetime(d["timestamp"],unit="s",utc=True).tz_convert("America/New_York")
        out[itv]=pd.DataFrame({k:q[k] for k in ["open","high","low","close"]},index=ix).dropna()
    for itv,cut in [("1h","15:30"),("5m","15:50")]:
        df=out[itv]; df["d"]=df.index.date; df["hm"]=df.index.strftime("%H:%M")
        rows=[]
        for day,g in df.groupby("d"):
            pre=g[g.hm<cut]; at=g[g.hm==cut]
            if len(pre)==0 or len(at)==0: continue
            hi=max(pre.high.max(),at.open.iloc[0]); lo=min(pre.low.min(),at.open.iloc[0]); px=at.open.iloc[0]
            rows.append(dict(d=day,ibs_early=(px-lo)/(hi-lo) if hi>lo else np.nan,ibs_full=(g.close.iloc[-1]-g.low.min())/(g.high.max()-g.low.min()),close=g.close.iloc[-1]))
        D=pd.DataFrame(rows).set_index("d"); D["nxt"]=D.close.shift(-1)/D.close-1; D=D.dropna()
        e=D.ibs_early<0.2; f=D.ibs_full<0.2
        print(f"{s} {itv} ({len(D)} days): signal agreement {(e==f).mean():.0%}; next-day return when early signal {D.nxt[e].mean()*1e4:+.1f}bp (n={e.sum()}), when full-day signal {D.nxt[f].mean()*1e4:+.1f}bp (n={f.sum()}), all days {D.nxt.mean()*1e4:+.1f}bp",flush=True)
