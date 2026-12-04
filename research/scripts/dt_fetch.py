import json, time, urllib.request, pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"Mozilla/5.0"}
def get(sym):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=946684800&period2={int(time.time())}&interval=1d&events=split"
    for i in range(4):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30))["chart"]["result"][0]; break
        except Exception as e:
            if i==3: return sym,None
            time.sleep(2**i)
    if "timestamp" not in d: return sym,None
    q=d["indicators"]["quote"][0]; idx=pd.to_datetime(d["timestamp"],unit="s").normalize()
    df=pd.DataFrame({k:q[k] for k in ["open","high","low","close","volume"]},index=idx,dtype=float)
    return sym,df[~df.index.duplicated(keep="last")]
U={}
for g in ["sp500","sp400","sp600"]:
    for s in pd.read_csv(f"ext/dt/{g}.csv").iloc[:,0]: U.setdefault(s,g)
U.update({s:"etf" for s in ["SPY","QQQ","IWM"]})
out={}
with ThreadPoolExecutor(8) as ex:
    for k,(s,df) in enumerate(ex.map(get,list(U))):
        if df is not None and len(df)>250: out[s]=df
        if k%200==0: print(k,len(out),flush=True)
for f in ["open","high","low","close","volume"]:
    pd.DataFrame({s:d[f] for s,d in out.items()}).sort_index().to_pickle(f"ext/dt/{f}.pkl")
pd.Series(U).to_pickle("ext/dt/group.pkl"); print("done",len(out))
