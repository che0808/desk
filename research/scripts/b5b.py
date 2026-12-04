exec(open("b4.py").read().split('print("=== 1.')[0])
core_full=pd.read_pickle("ext/core_new.pkl"); ci=core_full.index
cfull=cf.reindex(ci).ffill()
def rd(s): x=pd.read_csv(f"ext/b5/{s}.csv",index_col=0,parse_dates=True).iloc[:,0]; return pd.to_numeric(x,errors="coerce").dropna()
W=rd("WALCL")/1000; T=rd("WTREGEN"); RR=rd("RRPONTSYD")
NL=(W.resample("W-WED").last()-T.resample("W-WED").last()-RR.resample("W-WED").mean().fillna(0)).dropna()
def filt(series,on,cost=0.002):
    on=on.reindex(series.index,method="ffill").fillna(1).shift(1).fillna(1)
    c=cfull.reindex(series.index).ffill()
    return series*on+c*(1-on)-on.diff().abs().fillna(0)*cost, on.mean()
def m3(r,a,b): return m2(r,a,b)
if 0: print("=== Net liquidity (Fed balance sheet - TGA - RRP), 1-week publication lag ===")
for wk in ([] if 1 else [4]):
    on=(NL.diff(wk)>0).shift(1)  # known a week later
    on.index=on.index+pd.Timedelta(days=2)
    f,tin=filt(core_full,on)
    a=m3(f,"2003","2014"); b=m3(f,"2015","2026-11"); a0=m3(core_full,"2003","2014"); b0=m3(core_full,"2015","2026-11")
    print(f"  core, hold only when NL rising over {wk:2d}w (in {tin:.0%}): 03-14 {a[0]:5.1%}/DD{a[1]:3.0%} (base {a0[0]:.1%}/{a0[1]:.0%})  15-26 {b[0]:5.1%}/DD{b[1]:3.0%} (base {b0[0]:.1%}/{b0[1]:.0%})")
    on2=on.reindex(idx,method="ffill").fillna(1)
    bf,_=filt(btc,on); r=mix(core_full.reindex(idx).fillna(0),bf,0.3)
    show(f"  chosen with BTC sleeve gated by NL {wk}w",r-base,pd.Series(0.0,index=idx),n=5)
print("=== BTC funding rate (Binance perp, from 2019-09) ===")
fu=pd.read_csv("ext/b5/btc_funding.csv"); fu["t"]=pd.to_datetime(fu.fundingTime,unit="ms"); fr=fu.set_index("t").fundingRate.astype(float).resample("D").sum()
bp=F["BTC-USD"]["adj"]; br=bp.pct_change()
for win in [7,30]:
    avg=fr.rolling(win).mean()*365
    for th in [0.10,0.20,0.30]:
        crowded=(avg>th).reindex(bp.index).fillna(False)
        for a,b in [("2019-10","2022"),("2023","2026-11")]:
            x=br[a:b]; cr=crowded.shift(1)[a:b]
            pass
        x1=br["2019-10":"2022"]; c1=crowded.shift(1,fill_value=False).astype(bool)["2019-10":"2022"]; x2=br["2023":"2026-11"]; c2=crowded.shift(1,fill_value=False).astype(bool)["2023":"2026-11"]
        print(f"  {win}d funding >{th:.0%}/yr (crowded {c1.mean():.0%}/{c2.mean():.0%} of days): BTC next-day avg when crowded {x1[c1].mean()*365:+.0%}/yr vs not {x1[~c1].mean()*365:+.0%}/yr (19-22) | {x2[c2].mean()*365:+.0%} vs {x2[~c2].mean()*365:+.0%} (23-26)")
    neg=(fr.rolling(win).mean()<0).reindex(bp.index).fillna(False).shift(1,fill_value=False).astype(bool)
    print(f"  {win}d funding NEGATIVE (fear): next-day avg {br['2019-10':'2022'][neg['2019-10':'2022']].mean()*365:+.0%}/yr (19-22, {neg['2019-10':'2022'].mean():.0%} of days) | {br['2023':][neg['2023':]].mean()*365:+.0%}/yr (23-26, {neg['2023':].mean():.0%})")
print("=== VIX backwardation (VIX > VIX3M) -> core to cash next day ===")
on=~(VIX>VIX3)
for lag in [1]:
    f,tin=filt(core_full,on.astype(float))
    for a,b in [("2007","2014"),("2015","2026-11")]:
        x=m3(f,a,b); y=m3(core_full,a,b); print(f"  {a}-{b}: gated {x[0]:5.1%}/DD{x[1]:3.0%} vs core {y[0]:5.1%}/DD{y[1]:3.0%} (in market {tin:.0%})")
