"""Batch 40: independent test of the core's two fixed ingredients on international indices never used in any search.
 (1) 2x index fund + 200-day trend (cash when below), vs buy & hold levered to the SAME volatility (financed at T-bills).
 (2) Strategy momentum: pool = each market's {B&H 1x, 1x+200d, 2x+200d}; hold top-5 by 12-month return (monthly), vs equal weight of the pool.
Yahoo price indices (no dividends): +2.5%/yr dividend approximation for every market. Cash/borrowing at the US T-bill rate (Fama-French RF),
2x fund = 2r - (T-bill+0.4%) - 0.95% fee, 0.1% cost per switch. No parameters were tuned: these are the US rules as adopted."""
import json, urllib.request, os, numpy as np, pandas as pd
IDX={"^N225":"Japan","^FTSE":"UK","^GDAXI":"Germany","^HSI":"Hong Kong","^GSPTSE":"Canada","^FCHI":"France","^SSMI":"Switzerland",
     "^AEX":"Netherlands","^STOXX50E":"Euro Stoxx 50","^AXJO":"Australia","^KS11":"Korea","^TWII":"Taiwan","^BVSP":"Brazil","^MXX":"Mexico"}
def yb(sym):
    f=f"ext/intl/{sym.strip('^')}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=0&period2=1796000000&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    s=pd.Series(d["indicators"]["quote"][0]["close"],index=pd.to_datetime(d["timestamp"],unit="s").normalize()).dropna()
    s=s[~s.index.duplicated(keep="last")]; pd.to_pickle(s,f); return s
ff=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); rf=ff["RF"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
rows=[]; pool={}
for sym,nm in IDX.items():
    try: p=yb(sym)
    except Exception as ex: print(nm,"failed",ex); continue
    r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]                      # drop obvious bad ticks
    gaps=(r.index.to_series().diff().dt.days>10).sum()
    c=rf.reindex(r.index).ffill().fillna(0.0001)
    r=r+0.025/252
    on=(p>p.rolling(200).mean()).reindex(r.index).shift(1).fillna(False).astype(bool)
    r2=2*r-(c+0.004/252)-0.0095/252
    tr2=pd.Series(np.where(on,r2,c),index=r.index)-on.astype(int).diff().abs().fillna(0)*0.001
    tr1=pd.Series(np.where(on,r,c),index=r.index)-on.astype(int).diff().abs().fillna(0)*0.0005
    x=pd.DataFrame({"bh":r,"tr1":tr1,"tr2":tr2,"c":c}).iloc[252:]
    x=x[x.index<"2026-12-01"]
    k=x.tr2.std()/x.bh.std(); same=x.c+k*(x.bh-x.c)                     # buy&hold at the trend strategy's volatility
    a=met(x.tr2); b=met(same); h=met(x.bh)
    half=x.index[len(x)//2]
    a1=met(x.tr2[:half]); b1=met(same[:half]); a2=met(x.tr2[half:]); b2=met(same[half:])
    rows.append(dict(market=nm,start=x.index[0].year,gaps=gaps,bh=h[0],bh_dd=h[1],tr2=a[0],tr2_dd=a[1],same=b[0],same_dd=b[1],
                     first_half=a1[0]-b1[0],second_half=a2[0]-b2[0],dd_better=a[1]<b[1]))
    pool[nm+" B&H"]=x.bh; pool[nm+" 1x+200d"]=x.tr1; pool[nm+" 2x+200d"]=x.tr2
T=pd.DataFrame(rows).set_index("market"); pd.set_option("display.width",220)
print("=== (1) 2x + 200-day trend vs buy & hold at the same volatility (each market from its own start) ===")
print(T.to_string(formatters={c:"{:+.1%}".format for c in ["bh","bh_dd","tr2","tr2_dd","same","same_dd","first_half","second_half"]}))
print(f"\nMarkets where 2x+trend beats same-risk B&H: return {np.mean(T.tr2>T.same):.0%}, drawdown {T.dd_better.mean():.0%}, "
      f"both halves of its own history {np.mean((T.first_half>0)&(T.second_half>0)):.0%}; median extra return {np.median(T.tr2-T.same):+.1%}/yr")
# (2) strategy momentum on the international pool
P=pd.DataFrame(pool); P=P[P.index>="1990-01-01"]
M=(1+P).resample("ME").prod(min_count=1)-1; cnt=P.notna().resample("ME").sum()
M=M.where(cnt>=15)
out={"EW pool":[],"top-5 by 12m":[],"top-5 by 3m":[]}; dts=[]
for i in range(12,len(M)-1):
    live=M.columns[M.iloc[i-11:i+1].notna().all()]
    if len(live)<10: continue
    nx=M.iloc[i+1][live].fillna(0)
    m12=(1+M.iloc[i-11:i+1][live]).prod()-1; m3=(1+M.iloc[i-2:i+1][live]).prod()-1
    out["EW pool"].append(nx.mean()); out["top-5 by 12m"].append(nx[m12.nlargest(5).index].mean()); out["top-5 by 3m"].append(nx[m3.nlargest(5).index].mean()); dts.append(M.index[i+1])
O=pd.DataFrame(out,index=dts)
def mm(r):
    e=(1+r).cumprod(); y=len(r)/12; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
print("\n=== (2) strategy momentum on the international pool (from 1991) ===")
for a,b in [("1991","2008"),("2009","2026"),("1991","2026")]:
    print(f"{a}-{b}: "+"  ".join(f"{k} {mm(O[k][a:b])[0]:5.1%}/DD{mm(O[k][a:b])[1]:3.0%}" for k in O))
print("\n=== (1b) common calendar periods: extra return of 2x+trend over same-risk B&H, and drawdown trend vs same-risk ===")
for a,b in [("1980","1999"),("2000","2009"),("2010","2026")]:
    ex=[];dd=[]
    for nm in T.index:
        t=pool[nm+" 2x+200d"][a:b]; h=pool[nm+" B&H"][a:b]
        if len(t)<252*5: continue
        c=rf.reindex(t.index).ffill().fillna(0.0001); k=t.std()/h.std(); s=c+k*(h-c)
        ex.append(met(t)[0]-met(s)[0]); dd.append(met(t)[1]-met(s)[1])
    print(f"{a}-{b}: {len(ex):2d} markets, trend beats same-risk B&H in {np.mean(np.array(ex)>0):.0%}, median extra {np.median(ex):+.1%}/yr, median drawdown difference {np.median(dd):+.0%} (negative = trend smaller)")
