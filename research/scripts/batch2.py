exec(open("scripts/crash.py").read().split("def evalcfg")[0])
Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True).reindex(D.index)
yr=Y.pct_change(fill_method=None)
def trend10(sym):   # 10-month SMA, checked at month end, else T-bills
    p=Y[sym]; pm=p.resample("ME").last(); sig=(pm>pm.rolling(10).mean()).astype(float); sig[pm.rolling(10).count()<10]=np.nan
    s=sig.reindex(D.index,method="ffill").shift(1)
    r=s*yr[sym]+(1-s)*cs-s.diff().abs()*0.001; r[s.isna()|yr[sym].isna()]=np.nan; return r
NEW={}
for s in ["IJS","IJJ","RSP","VIG","MTUM","PDP","USMV","QUAL"]:
    NEW[f"{s} + 10m trend"]=trend10(s)
NEW["IJS small value buy&hold"]=yr["IJS"]
def tranche(Dm,embm,lev=1.0):
    tr=[(1+sim(Dm,embm,lev=lev,reb=[min(n-2,max(261,i+o)) for i in me])).cumprod() for o in (-15,-10,-5,0)]
    t=(sum(tr)/4).pct_change().fillna(0); return t
def rep(nm,t):
    a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); print(f"{nm:46s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}",flush=True); return t
base=rep("BASE: 2x funds, 1.0x, 4 tranches",tranche(D2,emb2))
for k,v in NEW.items():
    a=met(v.dropna(),"2002","2013") if v["2002":"2013"].notna().sum()>500 else (np.nan,np.nan); b=met(v.dropna(),"2014","2026-11")
    print(f"   stream alone: {k:28s} 02-13 {a[0]:6.1%}  14-26 {b[0]:5.1%}")
Dn=D2.join(pd.DataFrame(NEW)); en=dict(emb2); en.update({k:1 for k in NEW}); cols_backup=cols
cols=list(Dn.columns); rep("BASE + all 9 new factor streams",tranche(Dn,en))
sv=["IJS + 10m trend","IJJ + 10m trend","IJS small value buy&hold"]
Ds=D2.join(pd.DataFrame({k:NEW[k] for k in sv})); es=dict(emb2); es.update({k:1 for k in sv}); cols=list(Ds.columns)
rep("BASE + small/mid value streams only",tranche(Ds,es))
cols=cols_backup
pd.to_pickle(base,"ext/base_2x_tranche.pkl")
# ---- Bitcoin trend sleeve ----
btc=Y["BTC-USD"].ffill(); br=btc.pct_change(fill_method=None)
w=sum((btc>btc.rolling(k).mean()).astype(float) for k in (20,50,100))/3
bt=(w.shift(1)*br+(1-w.shift(1))*cs-w.diff().abs()*0.002)["2015":]
print("\nBTC trend alone 2015-26:",f"{met(bt,'2015','2026-11')[0]:.1%}/DD{met(bt,'2015','2026-11')[1]:.0%}","| BTC buy&hold",f"{met(br['2015':].fillna(0),'2015','2026-11')[0]:.1%}/DD{met(br['2015':].fillna(0),'2015','2026-11')[1]:.0%}")
for wb in [0,0.05,0.10,0.15,0.20]:
    mix=(1-wb)*base["2015":]+wb*bt.reindex(base["2015":].index).fillna(0)   # rebalanced daily approx
    a=met(mix,"2015","2019"); b=met(mix,"2020","2026-11"); c=met(mix,"2015","2026-11")
    print(f"  machine {1-wb:.0%} + BTC trend {wb:.0%}: 2015-19 {a[0]:5.1%}/DD{a[1]:3.0%}  2020-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}")
