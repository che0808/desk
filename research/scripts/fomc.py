import pandas as pd, numpy as np
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=F["Mkt-RF"]  # excess return
d=pd.to_datetime(pd.read_csv("ext/fomc/dates.txt",header=None,dtype=str)[0],format="%Y%m%d")
idx=mk.index; pos=idx.searchsorted(d); pos=pos[(pos<len(idx))&(idx[np.minimum(pos,len(idx)-1)].isin(d))]
day0=idx[pos]; dm1=idx[pos-1]; dp1=idx[np.minimum(pos+1,len(idx)-1)]
def stat(days,a,b):
    x=mk[days]; x=x[a:b]; allx=mk[a:b]
    t=(x.mean()-allx.mean())/(x.std()/np.sqrt(len(x)))
    return f"n={len(x):3d} avg {x.mean()*1e4:6.1f} bp vs normal day {allx.mean()*1e4:4.1f} bp (t={t:4.1f}), up {(x>0).mean():.0%}"
for nm,days in [("day BEFORE announcement",dm1),("announcement DAY",day0),("day AFTER",dp1)]:
    print(nm)
    for a,b in [("1994","2010"),("2011","2018"),("2019","2026")]: print(f"   {a}-{b}: {stat(days,a,b)}")
# fold into the machine? estimate: hold 1x S&P only on announcement days (else T-bills): annual excess
for a,b in [("1994","2010"),("2011","2026")]:
    x=mk[day0][a:b]; yrs=int(b)-int(a)+1; print(f"announcement-day-only S&P {a}-{b}: {((1+x).prod()**(1/yrs)-1):.1%}/yr extra over T-bills, using {len(x)/yrs:.0f} days/yr")
