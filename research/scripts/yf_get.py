import json, urllib.request, time, pandas as pd, sys
from concurrent.futures import ThreadPoolExecutor
syms="EWJ EWG EWU EWQ EWL EWP EWI EWN EWD EWC EWA EWH EWS EWT EWY EWZ EWW FXI INDA EZA ECH TUR RSX VGK EPP EWX USO UNG DBA DBC SLV GLD CPER DBB UUP FXE FXY FXB FXA FXC FXF HYG LQD TIP EMB MBB SHY IEF TLT BWX PFF MTUM USMV QUAL VLUE SIZE VNQ VNQI REM IBB SMH XBI ITB XHB KRE XOP GDX OIH XME KBE IYT".split()
def get(s):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=0&period2={int(time.time())}&interval=1d&events=div%2Csplit"
    for i in range(4):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=40))["chart"]["result"][0]; break
        except Exception as e:
            if i==3: return s,None
            time.sleep(2**i)
    idx=pd.to_datetime(d["timestamp"],unit="s").normalize()
    adj=d["indicators"].get("adjclose",[{}])[0].get("adjclose")   # dividend+split adjusted (total return)
    return s,pd.Series(adj,index=idx,dtype=float).dropna()
with ThreadPoolExecutor(8) as ex: res=dict(ex.map(get,syms))
ok={k:v[~v.index.duplicated()] for k,v in res.items() if v is not None and len(v)>250}
P=pd.DataFrame(ok); P.to_csv("ext/yf/adjclose.csv")
print(len(ok),"of",len(syms)); print(" ".join(f"{k}:{v.index[0].year}" for k,v in sorted(ok.items(),key=lambda x:x[1].index[0])))
print("failed:",[k for k in syms if k not in ok])
