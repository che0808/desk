"""Batch 155 (user's idea: booms like Bitcoin's may happen in other fields). A 'boom catcher' sleeve that needs no foresight:
each month-end pick the top-K assets by 12-month return from a broad universe that existed at the time (49 US industries since 1926,
12 foreign stock indices since 1970-97 in local currency + 2.5%/yr dividends; Brazil and Mexico excluded for hyperinflation), and hold
each at 1/K with the BTC sleeve's trend rule (share of 20/50/100-day averages the price is above, checked daily); rest in T-bills;
0.1% cost per unit traded.
Pre-registered: worth adopting (in place of or beside the BTC sleeve) only if it beats the same daily exposure in the US market in >=4 of 5
eras AND, as the 25% sleeve of C's long-history account (1950-2026), it raises the 10-year median vs a T-bill sleeve with the worst drop
no more than 2 points deeper. Run from research/: python3 scripts/b155.py"""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
I=pd.read_pickle("ext/49_Industry_Portfolios_daily.pkl"); I.index=pd.to_datetime(I.index)
U={f"US {c}":I[c] for c in I.columns}
for s in ["N225","FTSE","GDAXI","HSI","GSPTSE","FCHI","SSMI","AEX","STOXX50E","AXJO","KS11","TWII"]:
    p=pd.read_pickle(f"ext/intl/{s}.pkl"); p.index=pd.to_datetime(p.index); r=p.pct_change(); r=r.where(r.abs()<0.25)+0.025/252; U[s]=r
R=pd.DataFrame(U).reindex(idx)            # NaN where an asset did not exist yet (or market closed)
Rf=R.fillna(0.0); PX=(1+Rf).cumprod().where(R.notna().cumsum()>0)
TR=sum((PX>PX.rolling(n,min_periods=n).mean()).astype(float) for n in (20,50,100))/3
TRs=TR.shift(1).fillna(0.0).values; Rv=Rf.values; ok=R.notna().cumsum().values
mk=mkt.reindex(idx).fillna(0).values; rfv=rf.reindex(idx).fillna(0).values
me=np.where(idx.to_series().groupby(idx.to_period("M")).transform("max").values==idx.values)[0]
def sleeve(K):
    n=len(idx); out=np.zeros(n); expo=np.zeros(n); hold=[]; prev=np.zeros(R.shape[1]); picks={}
    mset=set(me)
    for i in range(1,n):
        w=np.zeros(R.shape[1])
        for j in hold: w[j]=TRs[i,j]/K
        out[i]=(w*Rv[i]).sum()+(1-w.sum())*rfv[i]-np.abs(w-prev).sum()*0.001; expo[i]=w.sum(); prev=w
        if i in mset and i>260:
            live=[j for j in range(R.shape[1]) if ok[i,j]>=260]
            m=np.prod(1+Rv[i-251:i+1,live],axis=0)-1; hold=[live[j] for j in np.argsort(-m)[:K]]
            picks[idx[i]]=[R.columns[j] for j in hold]
    return pd.Series(out,index=idx),pd.Series(expo,index=idx),picks
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
def cg(r): e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
SL={}
for K in (1,3):
    s,x,pk=sleeve(K); SL[K]=s; bench=pd.Series(x.values*mk+(1-x.values)*rfv,index=idx)
    print(f"=== boom sleeve, top-{K}: CAGR/worst drop vs same-exposure US market (avg exposure)")
    for a,b in E+[("1950","2026")]:
        c,d=cg(s[a:b]); cb,db=cg(bench[a:b]); t=rf[a:b].mean()*252
        print(f"   {a}-{b}: sleeve {c:6.1%}/DD{d:3.0%}  same-exposure market {cb:6.1%}/DD{db:3.0%}  T-bills {t:5.1%}  exposure {x[a:b].mean():.0%}")
    if K==1:
        P=pd.Series({d:v[0] for d,v in pk.items()}); yrs=P.groupby(P.index.year//5*5).agg(lambda v:", ".join(f"{k} ({c})" for k,c in v.value_counts().head(3).items()))
        print("   most-held asset by 5-year block:"); [print(f"     {y}-{y+4}: {t}") for y,t in yrs["1950":].items()] if False else [print(f"     {y}-{y+4}: {t}") for y,t in yrs.items() if y>=1950]
# whole account: C 55/25/20 and B 60/25/15, sleeve = boom sleeve vs T-bills (+0 / +10)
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
    print(f"=== {nm} whole account 1950-2026 by sleeve: CAGR / worst drop / 10y median / worst 10y")
    for lab,sl in [("T-bills",rf),("T-bills+10%",rf+0.10/252),("boom top-1",SL[1]),("boom top-3",SL[3])]:
        r=acct(core,sl,RES[L],w); c,d=cg(r); a10=roll(r,10)
        print(f"   {lab:12s} {c:6.1%} / DD{d:3.0%} / {np.median(a10):5.1%} / {a10.min():+5.1%}",flush=True)
