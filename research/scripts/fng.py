import pandas as pd, numpy as np, zipfile, glob
f=pd.read_csv("ext/news/fng.csv",skiprows=4,header=None,names=["d","v","c"],on_bad_lines="skip")
f=f[f.d.str.match(r"\d\d-\d\d-\d{4}",na=False)]; f.index=pd.to_datetime(f.d,format="%d-%m-%Y"); fg=pd.to_numeric(f.v).sort_index()
px=[]
for z in sorted(glob.glob("ext/bnd/BTCUSDT-1d-*.zip")):
    d=pd.read_csv(zipfile.ZipFile(z).open(zipfile.ZipFile(z).namelist()[0]),header=None)
    if isinstance(d.iloc[0,0],str): d=d.iloc[1:].astype(float)
    t=d[0].astype("int64"); t=np.where(t>1e14,t//1000,t); px.append(pd.Series(d[4].astype(float).values,index=pd.to_datetime(t,unit="ms").normalize()))
btc=pd.concat(px).sort_index(); btc=btc[~btc.index.duplicated()]
r=btc.pct_change(); idx=fg.index.intersection(r.index); fg=fg.reindex(r.index).ffill()
def st(x):
    x=x.dropna(); c=(1+x).cumprod(); return f"{c.iloc[-1]**(365/len(x))-1:7.1%} DD{(1-c/c.cummax()).max():4.0%}"
def run(pos,cost=0.001):
    pos=pos.shift(1).fillna(0); return pos*r-pos.diff().abs().fillna(0)*cost
trend=sum((btc>btc.rolling(n).mean()).astype(float) for n in (20,50,100))/3
S={"BTC buy&hold":pd.Series(1.0,index=r.index),"BTC trend (20/50/100 MA)":trend}
for th in [20,25,30,40]:  S[f"contrarian: hold only when F&G <= {th} (fear)"]=(fg.rolling(7).mean()<=th).astype(float)
for th in [50,60,70]:     S[f"momentum: hold only when F&G >= {th} (greed)"]=(fg.rolling(7).mean()>=th).astype(float)
for th in [80,90]:        S[f"trend but exit when F&G >= {th} (extreme greed)"]=trend*(fg.rolling(7).mean()<th)
for th in [20,25]:        S[f"trend OR F&G <= {th} (buy extreme fear)"]=np.maximum(trend,(fg.rolling(7).mean()<=th).astype(float))
print(f"{'rule':52s}   train 2018-02..2021   test 2022..2026-11")
for k,p in S.items():
    x=run(p); print(f"{k:52s} {st(x['2018-02':'2021'])}   {st(x['2022':'2026-11'])}")
print("F&G now:",int(fg.iloc[-1]),"7d avg",round(fg.rolling(7).mean().iloc[-1]),"| BTC trend score now",round(trend.iloc[-1],2))
