import pandas as pd, numpy as np, sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"scripts")
from lt_engine import cash
L=pd.read_csv("data/strategy_library.csv",index_col=0,parse_dates=True)
T=pd.read_csv("data/lt_returns.csv",index_col=0,parse_dates=True)
for c in ["SPY2x + 200d trend","SPY3x + 200d trend","QQQ2x + 200d trend","QQQ3x + 200d trend"]: L[c]=T[c]
L["Sector mom+filter 2x"]=2*L["Sector momentum top-3 + SPY 200d filter"]-(cash+0.005/252)
D=L.loc["1999-09":"2026-11"]; cs=cash.reindex(D.index).fillna(0)
o=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill().shift(2)
spm=((np.log(o).diff(12))>np.log(1.25))          # known at month end m -> applies to month m+1
spd=spm.reindex(D.index,method="ffill").fillna(False).values
Dv=D.values; csv=cs.values; dates=D.index; n=len(dates)
avail=~np.isnan(Dv)
def machine(step=21,offset=0,k=5,lb=63,ew=0.5,lev=1.5,vt=0.30,vlb=252,dip=None,drop=(),cost=0.001,rebal_dates=None):
    cols=[i for i,c in enumerate(D.columns) if c not in drop]
    reb=set(range(offset+260,n,step)) if rebal_dates is None else set(rebal_dates)
    w=np.zeros(Dv.shape[1]); out=np.zeros(n); raw=np.zeros(n); Lc=1.0; eq=1.0; peak=1.0; turn=np.zeros(n)
    for i in range(1,n):
        if i in reb:
            live=[j for j in cols if avail[i-lb:i,j].all()]
            if len(live)>=5:
                m=np.prod(1+Dv[i-lb:i,live],axis=0)-1
                top=[live[j] for j in np.argsort(-m)[:k]]
                nw=np.zeros_like(w); nw[live]=ew/len(live); nw[top]+= (1-ew)/k
                turn[i]=np.abs(nw-w).sum(); w=nw
                h=raw[max(1,i-vlb):i]; s=h.std()*np.sqrt(252)
                Lc=min(2.0,vt/s) if s>0 and i>vlb else 1.0
        r=np.nansum(w*np.nan_to_num(Dv[i]))+(1-w.sum())*csv[i]-turn[i]*cost
        raw[i]=r
        Lv=Lc*r-(Lc-1)*(csv[i]+0.005/252)
        if spd[i]: x=csv[i]
        else:
            LL=lev
            if dip is not None and eq/peak-1<-dip[0]: LL=dip[1]
            x=LL*Lv-(LL-1)*(csv[i]+0.005/252)
        out[i]=x; eq*=1+x; peak=max(peak,eq)
    return pd.Series(out,index=dates),pd.Series(turn,index=dates)
def met(s,a,b):
    x=s[a:b]; c=(1+x).cumprod(); return c.iloc[-1]**(252/len(x))-1,(1-c/c.cummax()).max()
def fmt(s): a=met(s,"2002","2013"); b=met(s,"2014","2026-11"); return f"02-13 {a[0]:5.1%}/{a[1]:3.0%}  14-26 {b[0]:5.1%}/{b[1]:3.0%}"
