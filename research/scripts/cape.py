import pandas as pd, numpy as np
d=pd.read_excel("ext/shiller/ie_data.xls",sheet_name="Data",skiprows=7)
d=d[pd.to_numeric(d["Date"],errors="coerce").notna()].copy()
d["t"]=pd.to_datetime(d["Date"].map(lambda x:f"{int(x)}-{int(round((x%1)*100)):02d}"))+pd.offsets.MonthEnd(0)
d=d.set_index("t"); P=d["P"].astype(float); D=d["D"].astype(float).ffill(); cape=pd.to_numeric(d["CAPE"],errors="coerce")
gs10=pd.to_numeric(d["Rate GS10"],errors="coerce")/100
r=(P+D/12).shift(-1)/P-1                     # next-month total return
cash=(gs10/12).shift(0)                      # use 10y yield/12 as safe-asset proxy
sig_c=cape.shift(1)                          # known with a lag
def st(x):
    x=x.dropna(); c=(1+x).cumprod(); return f"{(1+x).prod()**(12/len(x))-1:6.1%} DD{(1-c/c.cummax()).max():4.0%}"
eras=[("1881","1919"),("1920","1949"),("1950","1979"),("1980","2024")]
print("era           buy&hold      | CAPE>rolling-20y avg+1sd -> safe | CAPE > its expanding 80th pct -> safe | 10m trend")
ma=P.rolling(10).mean()
for a,b in eras:
    hi1=sig_c> (sig_c.rolling(240,min_periods=120).mean()+sig_c.rolling(240,min_periods=120).std())
    hi2=sig_c> sig_c.expanding(120).quantile(0.8)
    tr_=(P.shift(0)<ma)
    x1=pd.Series(np.where(hi1,cash,r),index=r.index); x2=pd.Series(np.where(hi2,cash,r),index=r.index); x3=pd.Series(np.where(tr_,cash,r),index=r.index)
    print(f"{a}-{b}   {st(r[a:b])}   | {st(x1[a:b])} out {hi1[a:b].mean():.0%} | {st(x2[a:b])} out {hi2[a:b].mean():.0%} | {st(x3[a:b])}")
# 10-year forward return vs starting CAPE (predictive power for long horizon)
f10=(P.shift(-120)/P)**(1/10)-1
q=pd.qcut(cape,5,labels=["cheapest","2","3","4","priciest"])
print("\nNext-10-year price return by starting CAPE quintile:"); print(f10.groupby(q).mean().map(lambda v:f"{v:.1%}").to_string())
print("CAPE now (latest in file):",round(cape.dropna().iloc[-1],1))
