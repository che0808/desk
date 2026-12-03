import zipfile, glob, io, pandas as pd, numpy as np
rows=[]
for f in glob.glob("ext/bnd/*.zip"):
    c=f.split("/")[-1].split("USDT")[0]
    with zipfile.ZipFile(f) as z:
        d=pd.read_csv(z.open(z.namelist()[0]),header=None)
    if d.iloc[0,0]=="open_time" or isinstance(d.iloc[0,0],str): d=d.iloc[1:].astype(float)
    t=d[0].astype("int64"); t=np.where(t>1e14,t//1000,t)
    rows.append(pd.DataFrame({"c":c,"t":pd.to_datetime(t,unit="ms").normalize(),"px":d[4].astype(float),"qv":d[7].astype(float)}))
D=pd.concat(rows).drop_duplicates(["c","t"])
P=D.pivot(index="t",columns="c",values="px").sort_index()
V=D.pivot(index="t",columns="c",values="qv").sort_index()
r=P.pct_change(fill_method=None)
# delisted coins: last price then gone -> treat final as held to last day (no fake recovery)
W=P.resample("W-SUN").last().index
btc=P["BTC"]; ma=btc.rolling(50).mean()
def run(look=28,k=5,filt=True,minvol=1e6,cost=0.001,start="2018-06-01"):
    eq=[];prev=pd.Series(dtype=float);dates=[]
    for i in range(len(W)-1):
        t0,t1=W[i],W[i+1]
        if t0<pd.Timestamp(start): continue
        hist=P.loc[:t0]
        if len(hist)<look+1: continue
        mom=hist.iloc[-1]/hist.iloc[-1-look]-1
        vol=V.loc[:t0].iloc[-30:].mean()
        ok=mom.dropna().index.intersection(vol[vol>minvol].index)
        ok=[c for c in ok if hist[c].iloc[-90:].notna().sum()>=60]
        w=pd.Series(dtype=float)
        if (not filt or btc.loc[:t0].iloc[-1]>ma.loc[:t0].iloc[-1]) and len(ok)>=k:
            top=mom[ok].nlargest(k).index; w=pd.Series(1/k,index=top)
        seg=r.loc[t0:t1].iloc[1:]
        pr=(seg[w.index].fillna(-0.0).add(1).prod()-1) if len(w) else pd.Series(dtype=float)
        # coin that vanished mid-week: assume -100%? conservative: if no prices after, use -90%
        for c in w.index:
            if P[c].loc[t0:t1].iloc[1:].notna().sum()==0: pr[c]=-0.9
        ret=(w*pr).sum() if len(w) else 0.0
        to=w.subtract(prev,fill_value=0).abs().sum()
        eq.append(ret-to*cost); prev=w; dates.append(t1)
    return pd.Series(eq,index=dates)
def st(s,a,b):
    x=s[a:b]; n=len(x)/52; e=(1+x).prod()
    c=(1+x).cumprod(); dd=(1-c/c.cummax()).max()
    return f"{e**(1/n)-1:7.1%} dd{dd:5.0%}"
res={}
for look in [7,14,28,56]:
  for k in [3,5,10]:
    for filt in [True,False]:
        s=run(look,k,filt); res[(look,k,filt)]=s
        print(look,k,"filt" if filt else "raw ","train18-21",st(s,"2018","2021"),"test22-26",st(s,"2022","2026"))
ew=r[[c for c in P.columns]].loc["2018-06":].mean(axis=1)
bh=(1+r["BTC"].loc["2018-06":]).resample("W-SUN").prod()-1
print("BTC hold train",st(bh,"2018","2021"),"test",st(bh,"2022","2026"))
pd.to_pickle(res,"ext/xmom_res.pkl")
