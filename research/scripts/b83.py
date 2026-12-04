"""Batch 83: unemployment-trend filter ("growth-trend timing") on top of the oil filter. Out of stocks when the unemployment rate
(published with a 1-month lag) is above its 12-month average AND the market is below its 10-month average. Tested on the US market
(Fama-French, with dividends) 1950-2026 and on the real B and C cores 2000-26. Usage (from research/): python3 scripts/b83.py"""
import numpy as np, pandas as pd
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=ff["RF"]; mk=ff["Mkt-RF"]+ff["RF"]
rd=lambda f:pd.to_numeric(pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0],errors="coerce")
un=rd("ext/fred_UNRATE.csv"); wti=rd("ext/fred_WTISPLC.csv")
me=lambda s:s.resample("ME").last()
un=me(un); wti=me(wti).ffill()
M=(1+mk).resample("ME").prod()-1; RF=(1+rf).resample("ME").prod()-1; P=(1+M).cumprod()
un_hot=(un>un.rolling(12).mean()).shift(2)            # month M value usable for month M+2 holdings
px_low=(P<P.rolling(10).mean()).shift(1)
oil=(np.log(wti).diff(12)>np.log(1.25)).shift(3)      # 2-month publication lag + decision for the next month
ix=M.index[(M.index>="1950-01-01")]
d=pd.DataFrame({"m":M,"rf":RF,"un":un_hot.reindex(M.index),"px":px_low.reindex(M.index),"oil":oil.reindex(M.index)}).loc[ix].fillna(False)
def run(out): r=np.where(out,d.rf,d.m); return pd.Series(r,index=d.index)
def met(r,a,b):
    x=r[a:b]; e=(1+x).cumprod(); return f"{e.iloc[-1]**(12/len(x))-1:5.1%}/DD{(1-e/e.cummax()).max():3.0%}"
V={"market buy & hold":run(np.zeros(len(d),bool)),"oil filter (current)":run(d.oil.astype(bool)),
   "oil + unemployment-trend":run((d.oil|(d.un&d.px)).astype(bool)),"oil + 10-month trend alone":run((d.oil|d.px).astype(bool))}
print("US market with dividends, monthly")
for k,r in V.items():
    out={"oil filter (current)":d.oil,"oil + unemployment-trend":d.oil|(d.un&d.px),"oil + 10-month trend alone":d.oil|d.px}.get(k,pd.Series(False,index=d.index))
    yrs=r.groupby(r.index.year).apply(lambda v:(1+v).prod()-1)
    print(f"  {k:28s} 1950-74 {met(r,'1950','1974')}  1975-99 {met(r,'1975','1999')}  2000-26 {met(r,'2000','2026')}  out {out.astype(bool).mean():4.0%}  "
          f"1974 {yrs[1974]:+.0%} 2001 {yrs[2001]:+.0%} 2002 {yrs[2002]:+.0%} 2008 {yrs[2008]:+.0%} 2022 {yrs[2022]:+.0%}")
# real cores, daily
gt=(d.un&d.px).astype(bool)
for nm,f,k in [("B core","ext/b33_simple.pkl","12m equal (current)"),("C core","ext/b48_core.pkl","BOOST 3x legs cap 2.5")]:
    c=pd.read_pickle(f)[k].dropna(); g=gt.reindex(c.index.to_period("M").to_timestamp("M")).fillna(False).values
    c2=pd.Series(np.where(g,rf.reindex(c.index).ffill().values,c.values),index=c.index)
    sw=np.abs(np.diff(g.astype(int))).sum()
    for lbl,x in [("current",c),("+ unemployment-trend",c2)]:
        y=x.groupby(x.index.year).apply(lambda v:(1+v).prod()-1)
        e=lambda a,b:(lambda z:f"{(1+z).prod()**(252/len(z))-1:5.1%}/DD{(1-(1+z).cumprod()/(1+z).cumprod().cummax()).max():3.0%}")(x[a:b])
        print(f"{nm} {lbl:22s} 2000-13 {e('2000','2013')}  2014-26 {e('2014','2026')}  2000-26 {e('2000','2026')}  2001 {y[2001]:+.0%} 2008 {y[2008]:+.0%} 2020 {y[2020]:+.0%} 2022 {y[2022]:+.0%}" + (f"  switches {sw}" if lbl!='current' else ""))
print("months flagged since 2000:", ", ".join(sorted({t.strftime('%Y') for t in gt[gt].index if t.year>=2000})))
