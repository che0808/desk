import json, time, urllib.request, pandas as pd
UA={"User-Agent":"Mozilla/5.0"}
syms=["SPY","QQQ","IWM","DIA","MDY","XLK","XLF","XLE","XLV","XLY","XLP","XLI","XLU","XLB","TLT","IEF","GLD","SLV","EFA","EEM","VNQ","SMH","^VIX","^VIX3M","BTC-USD","ETH-USD","HYG","LQD","UUP","USO"]
F={}
for s in syms:
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=631152000&period2={int(time.time())}&interval=1d"
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30))["chart"]["result"][0]
        q=d["indicators"]["quote"][0]; idx=pd.to_datetime(d["timestamp"],unit="s").normalize()
        df=pd.DataFrame({k:q[k] for k in ["open","high","low","close","volume"]},index=idx,dtype=float)
        adj=d["indicators"].get("adjclose",[{}])[0].get("adjclose")
        if adj: df["adj"]=adj
        F[s]=df[~df.index.duplicated(keep="last")]; print(s,len(df),df.index[0].date())
    except Exception as e: print(s,"fail",e)
pd.to_pickle(F,"ext/etf/ohlc.pkl")
