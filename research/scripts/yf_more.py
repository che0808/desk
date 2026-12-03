import json, urllib.request, time, pandas as pd
from concurrent.futures import ThreadPoolExecutor
syms="SSO QLD UBT UPRO TQQQ TMF IJS VBR IWN VIOV SLYV DFSV IJJ VOE MTUM PDP SPMO QMOM USMV SPLV QUAL VLUE VIG MOAT RSP BTC-USD ETH-USD".split()
def get(s):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=0&period2={int(time.time())}&interval=1d&events=div%2Csplit"
    for i in range(4):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=40))["chart"]["result"][0]; break
        except Exception:
            if i==3: return s,None
            time.sleep(2**i)
    idx=pd.to_datetime(d["timestamp"],unit="s").normalize()
    return s,pd.Series(d["indicators"]["adjclose"][0]["adjclose"],index=idx,dtype=float).dropna()
with ThreadPoolExecutor(8) as ex: res=dict(ex.map(get,syms))
ok={k:v[~v.index.duplicated()] for k,v in res.items() if v is not None}
pd.DataFrame(ok).to_csv("ext/yf/more.csv"); print(" ".join(f"{k}:{v.index[0].date()}" for k,v in ok.items())); print("failed",[s for s in syms if s not in ok])
