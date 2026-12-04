"""Batch 84: hold gold instead of T-bills while the oil filter has the core in cash (oil spikes = inflation scares).
Pre-2000: monthly gold (datasets/gold-prices, London price) 1971-2026 during oil-filter months. Real: GLD in the B and C cores 2005-26.
Usage (from research/): python3 scripts/b84.py"""
import numpy as np, pandas as pd, json, urllib.request, os
g=pd.read_csv("ext/gold_monthly.csv",index_col=0); g.index=pd.to_datetime(g.index)+pd.offsets.MonthEnd(0); g=g.iloc[:,0]
rd=lambda f:pd.to_numeric(pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0],errors="coerce")
wti=rd("ext/fred_WTISPLC.csv").resample("ME").last().ffill()
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=ff["RF"]; RF=(1+rf).resample("ME").prod()-1
oil=(np.log(wti).diff(12)>np.log(1.25)).shift(3).fillna(False).astype(bool)
gr=g.pct_change(); gtr=(g>g.rolling(10).mean()).shift(1).fillna(False).astype(bool)
d=pd.DataFrame({"g":gr,"rf":RF,"oil":oil,"gup":gtr}).dropna()["1971-09":]; d["oil"]=d.oil.astype(bool); d["gup"]=d["gup"].astype(bool)
print("Gold minus T-bills, % per year, during oil-filter months vs other months")
for a,b in [("1971","1985"),("1986","1999"),("2000","2012"),("2013","2026")]:
    x=d[a:b]; s=x.oil
    e=(x.g-x.rf); et=np.where(x.gup,x.g-x.rf,0)
    print(f"  {a}-{b}: in spikes {e[s].mean()*12:+6.1%} ({s.sum()} months, gold beat T-bills in {(e[s]>0).mean():.0%})  | gold with 10m trend in spikes {pd.Series(et,index=x.index)[s].mean()*12:+6.1%}  | other months {e[~s].mean()*12:+6.1%}")
# spike episodes
ep=(d.oil!=d.oil.shift()).cumsum()[d.oil]
print("Episodes (gold total minus T-bills):", "  ".join(f"{x.index[0]:%Y-%m}..{x.index[-1]:%y-%m}:{(1+d.g[x.index]).prod()-(1+d.rf[x.index]).prod():+.0%}" for _,x in d[d.oil].groupby(ep)))
def yb(sym):
    f=f"ext/intl/etf_{sym}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    j=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=0&period2=1796000000&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    s=pd.Series(j["indicators"]["adjclose"][0]["adjclose"],index=pd.to_datetime(j["timestamp"],unit="s").normalize()).dropna(); s=s[~s.index.duplicated(keep="last")]; pd.to_pickle(s,f); return s
gld=yb("GLD"); gl=gld.pct_change()
for nm,f,k in [("B core","ext/b33_simple.pkl","12m equal (current)"),("C core","ext/b48_core.pkl","BOOST 3x legs cap 2.5")]:
    c=pd.read_pickle(f)[k].dropna()["2005":]; mo=c.index.to_period("M").to_timestamp("M")
    sp=oil.reindex(mo).fillna(False).values; gtd=gtr.reindex(mo).fillna(False).values
    cash=rf.reindex(c.index).ffill().values; glv=gl.reindex(c.index).fillna(0).values
    sw=lambda m:np.r_[0,np.abs(np.diff(m.astype(int)))]*0.0005
    V={"current (T-bills in spikes)":c,"gold in spikes":c+sp*(glv-cash)-sw(sp),"gold in spikes if gold > 10m avg":c+(sp&gtd)*(glv-cash)-sw(sp&gtd)}
    for lbl,x in V.items():
        x=pd.Series(np.asarray(x),index=c.index)
        e=lambda a,b:(lambda z:f"{(1+z).prod()**(252/len(z))-1:5.1%}/DD{(1-(1+z).cumprod()/(1+z).cumprod().cummax()).max():3.0%}")(x[a:b])
        y=x.groupby(x.index.year).apply(lambda v:(1+v).prod()-1)
        print(f"{nm} {lbl:34s} 2005-13 {e('2005','2013')}  2014-26 {e('2014','2026')}  2005-26 {e('2005','2026')}  2008 {y[2008]:+.0%} 2022 {y[2022]:+.0%}")
