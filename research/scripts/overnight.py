import json, urllib.request, time, pandas as pd, numpy as np
def get(s):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=0&period2={int(time.time())}&interval=1d"
    d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=40))["chart"]["result"][0]
    q=d["indicators"]["quote"][0]; idx=pd.to_datetime(d["timestamp"],unit="s").normalize()
    return pd.DataFrame({"o":q["open"],"c":q["close"]},index=idx).dropna()
for s in ["SPY","QQQ","IWM"]:
    x=get(s); x=x[(x.o>0)&(x.c>0)]
    on=x.o/x.c.shift(1)-1; intra=x.c/x.o-1
    on=on[(on.abs()<0.15)]; intra=intra[intra.abs()<0.15]   # drop split artifacts
    print(s)
    for a,b in [("1993","2009"),("2010","2017"),("2018","2026")]:
        o=on[a:b]; i=intra[a:b]; y=len(o)/252
        if len(o)<200: continue
        g=lambda r:(1+r).prod()**(1/y)-1
        cost=0.0002   # 1bp each way (spread) for an ETF this liquid -> 2bp per round trip per day
        print(f"  {a}-{b}: overnight-only {g(o):6.1%}/yr  after 2bp/day costs {g(o-cost):6.1%}  | daytime-only {g(i):6.1%}/yr | buy&hold {g((1+o)*(1+i)-1):6.1%}")
