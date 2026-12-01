import numpy as np, glob, csv, datetime as dt, math
CUT=int(dt.datetime(2025,11,1,tzinfo=dt.timezone.utc).timestamp())
def p(*x): print(*x,flush=True)
def readcsv(pattern,cols,tcol=0,tdiv=1000):
    rows=[]
    for f in sorted(glob.glob(pattern)):
        with open(f) as fh:
            for r in csv.reader(fh):
                if not r or not r[tcol][:1].isdigit(): continue
                try: rows.append([float(r[tcol])/tdiv if tdiv else 0]+[float(r[c]) for c in cols])
                except: pass
    a=np.array(rows); return a[np.argsort(a[:,0])]
for sym in ("BTCUSDT","ETHUSDT"):
    p(f"\n===== {sym} futures signals -> next 15 / 60 minutes (year 1 discover, year 2 check)")
    # metrics (5-min): time string -> epoch
    mr=[]
    for f in sorted(glob.glob(f"fut/{sym}-metrics-*.csv")):
        for r in csv.reader(open(f)):
            if not r or not r[0][:1].isdigit(): continue
            try: t=int(dt.datetime.fromisoformat(r[0]).replace(tzinfo=dt.timezone.utc).timestamp()); mr.append([t]+[float(x) if x else np.nan for x in r[2:8]])
            except: pass
    M=np.array(mr); M=M[np.argsort(M[:,0])]; M=M[M[:,0]%300==0]; M[:,0]+=600  # only usable 10 min after the stamp (Binance changed stamping in Aug 2025)
    t=M[:,0].astype(np.int64); oi=M[:,2]; toplsr_acc=M[:,3]; toplsr_pos=M[:,4]; lsr=M[:,5]; taker=M[:,6]
    perp=readcsv(f"fut/{sym}-perp-*.csv",[4,5,9]); prem=readcsv(f"fut/{sym}-premium-*.csv",[4]); fund=readcsv(f"fut/{sym}-funding-*.csv",[2])
    pt=perp[:,0].astype(np.int64); pc=perp[:,1]; pv=perp[:,2]; ptb=perp[:,3]
    idx=np.searchsorted(pt,t)            # perp minute at metric time
    ok=(idx>=60)&(idx<len(pt)-61); t,oi,toplsr_acc,toplsr_pos,lsr,taker,idx=t[ok],oi[ok],toplsr_acc[ok],toplsr_pos[ok],lsr[ok],taker[ok],idx[ok]
    px=pc[idx-1]
    fut15=np.log(pc[idx+14]/px); fut60=np.log(pc[idx+59]/px)
    cv=np.concatenate([[0],np.cumsum(pv)]); ctb=np.concatenate([[0],np.cumsum(ptb)])
    def tbshare(n): return (ctb[idx]-ctb[idx-n])/np.maximum(cv[idx]-cv[idx-n],1e-9)-0.5
    pi=np.searchsorted(prem[:,0].astype(np.int64),t)-1; basis=prem[np.clip(pi,0,len(prem)-1),1]
    fi=np.searchsorted(fund[:,0],t)-1; funding=fund[np.clip(fi,0,len(fund)-1),1]
    lag=lambda a,k:np.concatenate([np.full(k,np.nan),a[:-k]])
    ret15=np.log(px/pc[idx-16]); ret60=np.log(px/pc[idx-61])
    F={"open interest change 5m":np.log(oi/lag(oi,1)),"open interest change 1h":np.log(oi/lag(oi,12)),
       "top traders long/short (accounts)":np.log(toplsr_acc),"top traders long/short (positions)":np.log(toplsr_pos),"all traders long/short":np.log(lsr),
       "change in all-traders long/short 1h":np.log(lsr/lag(lsr,12)),"taker buy/sell ratio 5m":np.log(taker),"taker buy share 15m (perp)":tbshare(15),
       "basis (perp premium)":basis,"basis change 1h":basis-lag(basis,12),"funding rate":funding,
       "OI up while price down 1h":np.log(oi/lag(oi,12))*np.sign(-ret60),"price move last 15m":ret15,"price move last 1h":ret60}
    y1=t<CUT
    for name,x in F.items():
        good=np.isfinite(x)
        out=[]
        for H,fr in (("15m",fut15),("60m",fut60)):
            q_lo,q_hi=np.nanquantile(x[good&y1],[0.05,0.95])
            res=[]
            for lab,msk in (("y1",y1),("y2",~y1)):
                g=good&msk; c=np.corrcoef(x[g],fr[g])[0,1]
                hi_=fr[g&(x>=q_hi)]; lo_=fr[g&(x<=q_lo)]
                res.append((c,np.mean(hi_>0),np.mean(lo_>0)))
            out.append(f"{H}: corr {res[0][0]:+.3f}/{res[1][0]:+.3f}, top5% up {res[0][1]:.0%}/{res[1][1]:.0%}, bottom5% up {res[0][2]:.0%}/{res[1][2]:.0%}")
        p(f"  {name:36} | "+" | ".join(out))
    # combined model: logistic on all features, fit y1, test y2
    X=np.column_stack([np.nan_to_num((v-np.nanmean(v[y1]))/np.nanstd(v[y1])) for v in F.values()]); X=np.clip(X,-5,5)
    for H,fr in (("15m",fut15),("60m",fut60)):
        y=(fr>0).astype(float); Xa=np.column_stack([np.ones(len(X)),X]); w=np.zeros(Xa.shape[1])
        for _ in range(30):
            pr=1/(1+np.exp(-np.clip(Xa[y1]@w,-30,30))); g=Xa[y1].T@(pr-y[y1]); Hh=(Xa[y1]*(pr*(1-pr))[:,None]).T@Xa[y1]+1.0*np.eye(len(w)); w-=np.linalg.solve(Hh,g)
        pt2=1/(1+np.exp(-np.clip(Xa[~y1]@w,-30,30))); yy=y[~y1]
        acc=np.mean((pt2>0.5)==(yy==1)); conf=np.abs(pt2-0.5)>=np.quantile(np.abs(pt2-0.5),0.9)
        ll=-np.mean(yy*np.log(pt2)+(1-yy)*np.log(1-pt2)); base=-np.mean(yy*np.log(yy.mean())+(1-yy)*np.log(1-yy.mean()))
        p(f"  ALL FUTURES SIGNALS COMBINED -> {H} direction, year 2: right {acc:.1%} of the time (most confident 10%: {np.mean((pt2[conf]>0.5)==(yy[conf]==1)):.1%}); log-loss {ll:.4f} vs coin-flip {base:.4f}")
