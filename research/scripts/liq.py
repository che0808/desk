import json, urllib.request, pandas as pd
UA={"User-Agent":"Mozilla/5.0"}
F2={"SSO":"SPY","QLD":"QQQ","UBT":"TLT","UST":"IEF","UGL":"GLD","EFO":"EFA","EET":"EEM","UWM":"IWM","URE":"VNQ","ROM":"XLK",
    "UYG":"XLF","UXI":"XLI","DIG":"XLE","UGE":"XLP","UCC":"XLY","RXL":"XLV","UPW":"XLU","UYM":"XLB","DBC":"DBC"}
rows=[]
for f,o in F2.items():
    for s in ([f,o] if f!=o else [f]):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=3mo&interval=1d",headers=UA),timeout=30))["chart"]["result"][0]
            q=d["indicators"]["quote"][0]; df=pd.DataFrame({"c":q["close"],"v":q["volume"],"h":q["high"],"l":q["low"]}).dropna()
            rows.append(dict(sym=s,role="2x" if s==f else "1x",pair=f,adv_musd=(df.c*df.v).median()/1e6,price=df.c.iloc[-1],zero_vol_days=int((df.v==0).sum())))
        except Exception as e: rows.append(dict(sym=s,role="?",pair=f,adv_musd=float("nan")))
T=pd.DataFrame(rows); print(T.round(2).to_string(index=False)); T.to_csv("ext/liq.csv",index=False)
