import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
exec(open("pool2.py").read().split("A=machine(M)")[0])
od=pd.to_numeric(pd.read_csv("ext/fred_DCOILWTICO.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
od=od[od>0]
odm=od.resample("ME").last(); ody=odm/odm.shift(12)-1            # known at month end
avg=od.rolling(21).mean().resample("ME").last(); avy=avg/avg.shift(12)-1
om=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill()
variants={"monthly WTI, 2-month lag (current)":(om/om.shift(12)-1).shift(2),
          "daily WTI at month end, no lag":ody,"1-month avg of daily WTI, no lag":avy}
r=machine(M)["machine"]   # vol-targeted machine before overlay
def apply(sig,th=0.25):
    sp=(sig>th).shift(1).reindex(r.index).fillna(False)
    bc=Mc.reindex(r.index).fillna(0.003)
    return pd.Series(np.where(sp,bc,1.5*r-0.5*(bc+0.005/12)),index=r.index),sp.mean()
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mk=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rfm=(1+F["RF"]).resample("ME").prod()-1
for nm,sig in variants.items():
    for th in [0.2,0.25,0.35]:
        x,f=apply(sig,th)
        sp=(sig>th).shift(1).reindex(mk["1987":"2001"].index).fillna(False)
        mm=pd.Series(np.where(sp,rfm["1987":"2001"],mk["1987":"2001"]),index=sp.index)
        print(f"{nm:38s} >{th:.0%}: machine 2008-13 {st(x,'2008','2013')} 2014-26 {st(x,'2014','2026-11')} | mkt 1987-2001 {st(mm,'1987','2001')} (B&H {st(mk,'1987','2001')})")
