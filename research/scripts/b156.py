"""Batch 156 (user: 'we need better'): the boom catcher of batch 155 with a wider universe, so it can catch the kinds of booms it missed
after 2014: + 5 commodities (gold, silver, copper futures from 2000; USO 2006; UNG 2007) + 16 cryptocurrencies from Coin Metrics
(BTC 2010, LTC, XRP, DOGE, ETH, XLM, XMR, DASH, ETC, NEO, ZEC, BCH, ADA, EOS, TRX, LUNA - including coins that later collapsed).
Each eligible after 260 days of history. Top-3 by 12-month return, BTC-sleeve trend rule; 0.1% per unit traded (0.5% for crypto).
Compared with the current plan's sleeve (T-bills until 2011, then the BTC trend sleeve).
Pre-registered: the expanded boom catcher (or 50/50 with the BTC trend sleeve) replaces the BTC sleeve only if, in C's whole account,
2014-26 CAGR is within 1 point of the current plan or better, the worst drop since 2014 is no more than 2 points deeper, and
1950-2013 keeps batch 155's record. Run from research/: python3 scripts/b156.py   (sensitivity: CCOST=0.01 / 0.02 crypto cost per unit traded; COINS=btc,eth)"""
import numpy as np, pandas as pd, json, os
COINS=os.environ.get("COINS","btc,eth,ltc,xrp,doge,bch,xlm,ada,eos,trx,xmr,dash,etc,neo,zec,luna").split(","); CCOST=float(os.environ.get("CCOST","0.005"))
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
I=pd.read_pickle("ext/49_Industry_Portfolios_daily.pkl"); I.index=pd.to_datetime(I.index)
U={f"US {c}":I[c] for c in I.columns}; COST={}
for s in ["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII"]:
    p=pd.read_pickle(f"ext/intl/{s}.pkl"); p.index=pd.to_datetime(p.index); r=p.pct_change(); U[s]=r.where(r.abs()<0.25)+0.025/252
def px(f):
    p=pd.read_pickle(f); p=p["close"] if isinstance(p,pd.DataFrame) and "close" in p else (p.iloc[:,0] if isinstance(p,pd.DataFrame) else p)
    p.index=pd.to_datetime(p.index).tz_localize(None).normalize(); return p[~p.index.duplicated()].dropna()
for s in ["GC_F","SI_F","HG_F","USO","UNG"]:
    U[s]=px(f"ext/intl/b43_{s}.pkl").reindex(idx).ffill().pct_change().where(lambda r:r.abs()<0.3)
CR={}
for a in COINS:
    d=json.load(open(f"ext/cm/{a}.json"))["data"]; p=pd.Series({pd.Timestamp(x["time"][:10]):float(x["PriceUSD"]) for x in d}).sort_index()
    CR[a]=p; U["crypto "+a]=p.reindex(idx.union(p.index)).ffill().reindex(idx).pct_change().where(lambda r:r.abs()<0.9)
R=pd.DataFrame(U).reindex(idx); cost=np.array([CCOST if c.startswith("crypto") else 0.001 for c in R.columns])
Rf=R.fillna(0.0); PXd=(1+Rf).cumprod().where(R.notna().cumsum()>0)
TR=sum((PXd>PXd.rolling(n,min_periods=n).mean()).astype(float) for n in (20,50,100))/3
TRs=TR.shift(1).fillna(0.0).values; Rv=Rf.values; ok=R.notna().cumsum().values
rfv=rf.reindex(idx).fillna(0).values; mset=set(np.where(idx.to_series().groupby(idx.to_period("M")).transform("max").values==idx.values)[0])
def sleeve(K):
    n=len(idx); out=np.zeros(n); hold=[]; prev=np.zeros(R.shape[1]); picks={}
    for i in range(1,n):
        w=np.zeros(R.shape[1])
        for j in hold: w[j]=TRs[i,j]/K
        out[i]=(w*Rv[i]).sum()+(1-w.sum())*rfv[i]-(np.abs(w-prev)*cost).sum(); prev=w
        if i in mset and i>260:
            live=[j for j in range(R.shape[1]) if ok[i,j]>=260]
            m=np.prod(1+Rv[i-251:i+1,live],axis=0)-1; hold=[live[j] for j in np.argsort(-m)[:K]]; picks[idx[i]]=[R.columns[j] for j in hold]
    return pd.Series(out,index=idx),picks
# current plan's sleeve: BTC trend (20/50/100 on BTC, daily, 0.05% per switch) from 2011, T-bills before
b=CR["btc"].reindex(idx.union(CR["btc"].index)).ffill(); sc=(sum((b>b.rolling(n).mean()).astype(float) for n in (20,50,100))/3).reindex(idx).shift(1).fillna(0)
br=b.reindex(idx).pct_change().fillna(0); btcs=(sc*br+(1-sc)*rf.reindex(idx).fillna(0)-sc.diff().abs().fillna(0)*0.0005)
cur=btcs.where(idx>=pd.Timestamp("2011-01-01"),rf.reindex(idx).fillna(0))
def cg(r): e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
P=[("1950","1974"),("1975","1999"),("2000","2013"),("2011","2013"),("2014","2019"),("2020","2026"),("2014","2026")]
SL={}
for K in (1,3,5):
    s,pk=sleeve(K); SL[K]=s
    print(f"boom top-{K} sleeve: "+"  ".join(f"{a}-{b_[2:]} {cg(s[a:b_])[0]:6.1%}/DD{cg(s[a:b_])[1]:3.0%}" for a,b_ in P),flush=True)
    if K==3:
        pp=pd.Series({d:"/".join(v) for d,v in pk.items()})["2012":]; yy=pp.groupby(pp.index.year).agg(lambda v:pd.Series("/".join(v).split("/")).value_counts().head(4).to_dict())
        for y,t in yy.items(): print(f"   {y}: {t}")
print("current BTC sleeve:  "+"  ".join(f"{a}-{b_[2:]} {cg(cur[a:b_])[0]:6.1%}/DD{cg(cur[a:b_])[1]:3.0%}" for a,b_ in P))
def acct(core,sl,res,w):
    ix=core["1950":].index; df=pd.DataFrame({"c":core.reindex(ix).fillna(0),"s":sl.reindex(ix).fillna(0),"r":res.reindex(ix).fillna(0)}); m=df.index.to_period("M").values
    out=[];vals=np.array(w,float)
    for i,row in enumerate(df.values):
        if i>0 and m[i]!=m[i-1]: vals=vals.sum()*np.array(w)
        t0=vals.sum(); vals=vals*(1+row); out.append(vals.sum()/t0-1)
    return pd.Series(out,index=ix)
for nm,L,w in [("C",3,(0.55,0.25,0.20)),("B",2,(0.60,0.25,0.15))]:
    s_=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s_); legS=s_.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]
    print(f"=== {nm} whole account (long-history model), sleeve choice: CAGR/worst drop by period")
    for lab,sl in [("current (T-bills, BTC from 2011)",cur),("boom top-3 (expanded)",SL[3]),("50/50 current + boom top-3",0.5*cur+0.5*SL[3]),("boom top-1 (expanded)",SL[1])]:
        r=acct(core,sl,RES[L],w)
        print(f"   {lab:34s}"+"  ".join(f"{a}-{b_[2:]} {cg(r[a:b_])[0]:6.1%}/DD{cg(r[a:b_])[1]:3.0%}" for a,b_ in [("1950","2013"),("2014","2019"),("2020","2026"),("2014","2026"),("1950","2026")]),flush=True)
