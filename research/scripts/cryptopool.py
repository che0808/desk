import pandas as pd, numpy as np, zipfile, glob, io, contextlib, warnings; warnings.filterwarnings("ignore")
exec(open("pool2.py").read().split("A=machine(M)")[0])
def coin(c):
    px=[]
    for z in sorted(glob.glob(f"ext/bnd/{c}USDT-1d-*.zip")):
        d=pd.read_csv(zipfile.ZipFile(z).open(zipfile.ZipFile(z).namelist()[0]),header=None)
        if isinstance(d.iloc[0,0],str): d=d.iloc[1:].astype(float)
        t=d[0].astype("int64"); t=np.where(t>1e14,t//1000,t); px.append(pd.Series(d[4].astype(float).values,index=pd.to_datetime(t,unit="ms").normalize()))
    s=pd.concat(px).sort_index(); return s[~s.index.duplicated()]
cs=pd.Series(0.03/365,index=pd.date_range("2017-01-01","2026-12-31"))
def trend_stream(coins):
    rets=[]
    for c in coins:
        p=coin(c); r=p.pct_change(); w=sum((p>p.rolling(n).mean()).astype(float) for n in (20,50,100))/3
        x=w.shift(1)*r+(1-w.shift(1))*cs.reindex(r.index).fillna(0)-w.diff().abs()*0.002
        x[p.rolling(100).count()<100]=np.nan; rets.append(x)
    d=pd.concat(rets,axis=1).mean(1); return (1+d).resample("ME").prod(min_count=20)-1
CS={"BTC trend (Binance)":trend_stream(["BTC"]),"BTC+ETH trend":trend_stream(["BTC","ETH"]),"BTC+ETH+SOL+BNB+XRP trend":trend_stream(["BTC","ETH","SOL","BNB","XRP"])}
for k,v in CS.items(): print(f"{k:28s} 2018-21 {st(v,'2018','2021')}  2022-26 {st(v,'2022','2026-11')}")
base=machine(M)
print(f"{'machine (current pool)':40s} 2018-21 {st(base['machine+oil 1.5x'],'2018','2021')}  2022-26 {st(base['machine+oil 1.5x'],'2022','2026-11')}")
for k,v in CS.items():
    Mp=M.drop(columns=["Bitcoin (GBTC) trend"]).join(v.rename(k),how="left")
    X=machine(Mp)["machine+oil 1.5x"]
    print(f"{'swap GBTC trend -> '+k:40s} 2018-21 {st(X,'2018','2021')}  2022-26 {st(X,'2022','2026-11')}")
    Mp2=M.join(v.rename(k),how="left"); X=machine(Mp2)["machine+oil 1.5x"]
    print(f"{'add '+k:40s} 2018-21 {st(X,'2018','2021')}  2022-26 {st(X,'2022','2026-11')}")
