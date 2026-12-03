import pandas as pd, numpy as np, io, contextlib, sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,".")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("ultimate.py").read().split("start=M.index.get_loc")[0])
N2=pd.read_pickle("ext/new_streams.pkl")
o=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill().shift(2)
spike=((np.log(o).diff(12))>np.log(1.25)).shift(1)
def machine(Mp):
    out={}
    dates=Mp.index
    prev=None
    for i in range(3,len(dates)-1):
        t=dates[i]; live=[c for c in Mp.columns if Mp[c].iloc[i-2:i+1].notna().all()]
        if len(live)<5: continue
        m3=(1+Mp[live].iloc[i-2:i+1]).prod()-1; top=m3.nlargest(5).index
        w=pd.Series(0.5/len(live),index=live); w[top]+=0.1
        nx=Mp.iloc[i+1][w.index].fillna(Mc.iloc[i+1] if False else 0)
        out[dates[i+1]]=(w*nx).sum()-0.001*(0 if prev is None else w.subtract(prev,fill_value=0).abs().sum()); prev=w
    r=pd.Series(out)
    # vol target 30%, 12m, max 2x; then oil: 1.5x calm / cash on spike
    Ls=[]; res=[]
    for i,t in enumerate(r.index):
        h=r.iloc[max(0,i-12):i]; L=1 if len(h)<4 else min(2,0.30/(h.std()*12**.5))
        bc=Mc.reindex([t]).fillna(0.003).iloc[0]; x=L*r.iloc[i]-(L-1)*(bc+0.005/12)
        sp=bool(spike.reindex([t]).fillna(False).iloc[0])
        y=bc if sp else 1.5*x-0.5*(bc+0.005/12)
        res.append((x,y))
    return pd.DataFrame(res,index=r.index,columns=["machine","machine+oil 1.5x"])
def st(r,a,b):
    x=r[a:b].dropna(); c=(1+x).cumprod(); return f"{c.iloc[-1]**(12/len(x))-1:6.1%} DD{(1-c/c.cummax()).max():4.0%}"
A=machine(M); B=machine(M.join(N2,how="left"))
Bsel=machine(M.join(N2[["Industry ETF momentum top-3 (6m) + trend","Commodity trend (12m TSMOM)","Credit/bond trend (12m TSMOM)"]],how="left"))
for nm,X in [("old pool (31)",A),("old + all 7 new (38)",B),("old + 3 best-diversifying new",Bsel)]:
    for c in X: print(f"{nm:34s} {c:18s} 2008-13 {st(X[c],'2008','2013')}  2014-26 {st(X[c],'2014','2026-11')}")
