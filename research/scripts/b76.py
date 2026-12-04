"""Batch 76: hold idle cash (dip reserve when no trade, BTC sleeve's cash part, core during oil-filter months) in SHY (1-3y Treasuries)
instead of T-bills. Real 2015-26 whole account for B and C; pre-2000 check of the 2-year Treasury over T-bill return from FRED DGS2/DTB3.
Usage (scratchpad): python3 b76.py"""
exec(open("b72.py").read().split("FX={}")[0])
# --- pre-2000 check: 2y note total return (yield carry - duration x yield change) vs T-bills, 1976-2026
y2=pd.to_numeric(pd.read_csv("ext/fred_DGS2.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()/100
tb=pd.to_numeric(pd.read_csv("ext/fred_DTB3.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()/100
j=y2.index.intersection(tb.index); y2=y2[j]; tb=tb[j]
gap=y2.index.to_series().diff().dt.days.fillna(1)
r2=y2.shift(1)*gap/365-1.9*y2.diff(); rb=tb.shift(1)*gap/365
ex=(r2-rb).dropna(); yr=ex.groupby(ex.index.year).sum()
o=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill().shift(2)
spm=((np.log(o).diff(12))>np.log(1.25))
sk=spm.reindex(ex.index,method="ffill").fillna(False).astype(bool)
print("2y Treasury minus T-bills, % per year:")
print("  ".join(f"{k}:{v:+.1%}" for k,v in yr.items()))
for a,b in [("1976","1999"),("2000","2026")]:
    x=ex[a:b]; s=sk[a:b]; n=len(x)/252
    print(f"{a}-{b}: avg {x.sum()/n:+.2%}/yr, worst year {yr[int(a):int(b)].min():+.1%}, years <-1%: {(yr[int(a):int(b)]<-0.01).sum()} of {len(yr[int(a):int(b)])}; "
          f"during oil-spike months {x[s].mean()*252:+.2%}/yr ({s.mean():.0%} of days), outside {x[~s].mean()*252:+.2%}/yr")
# --- real SHY vs cash
shy=yb("SHY").pct_change().reindex(idx).fillna(0)
xs=(shy-cash)
print("SHY minus cash by year:","  ".join(f"{k}:{v:+.1%}" for k,v in xs.groupby(idx.year).sum().items()))
sp=spm.reindex(idx,method="ffill").fillna(False).astype(bool).astype(float)
bp=F["BTC-USD"]["adj"]; bw=(sum((bp>bp.rolling(n).mean()).astype(float) for n in (20,50,100))/3).shift(1).reindex(idx).ffill().fillna(0)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    exr,u=us_reserve(f3)
    res0=cash+exr; res1=res0+(1-u)*xs
    btc1=btc+(1-bw)*xs; core1=core+sp*xs
    for nm,parts in [("T-bills (current)",[core,btc,res0]),("SHY in dip reserve",[core,btc,res1]),("SHY reserve+BTC cash",[core,btc1,res1]),("SHY everywhere idle",[core1,btc1,res1])]:
        rr,_=mixr(parts,[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        cy=rr.groupby(idx.year).apply(lambda v:(1+v).prod()-1)
        if nm.startswith("T-"): base=cy
        print(f"{vn}: {nm:24s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}  worst yr vs base {(cy-base).min():+.1%}",flush=True)
