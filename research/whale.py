import json, glob, math, sys, numpy as np
KIND=sys.argv[1]; FEE=0.003; DELAY=20
W={'15m':900,'1hb':3600,'5m':300}[KIND]; STEP={'15m':60,'1hb':120,'5m':30}[KIND]
M=[]
for f in sorted(glob.glob(f"/home/user/pm-btc/markets/{KIND}_*.json")):
    m=json.load(open(f))
    if m.get("missing") or "1" not in m["prices"] or len(m["trades"])<50: continue
    tr=np.array([(ts,1.0 if o=="Up" else 0.0,1.0 if s=="BUY" else 0.0,p,sz) for ts,o,s,p,sz in m["trades"]],float); tr=tr[np.argsort(tr[:,0])]
    M.append((m["start"],m["end"],m["prices"][m["outcomes"].index("Up")]=="1",tr))
allsz=np.concatenate([t[:,3]*t[:,4] for *_,t in M]); big=np.quantile(allsz,0.95); huge=np.quantile(allsz,0.99)
print(f"{KIND}: {len(M)} markets; trade size $: median {np.median(allsz):.0f}, top5% >= ${big:.0f}, top1% >= ${huge:.0f}")
starts=np.array([m[0] for m in M]); cut=np.quantile(starts,0.6)
rows=[]
for st,en,up,tr in M:
    ts=tr[:,0]; bull=np.where(tr[:,1]==tr[:,2],1.0,-1.0)   # BUY Up or SELL Down = bullish
    usd=tr[:,3]*tr[:,4]
    for t in range(st+STEP,en-60,STEP):
        j=np.searchsorted(ts,t,"right")
        if j==0: continue
        # price now = median of last 5 BUY-side implied Up prices in 30s
        k=np.searchsorted(ts,t-30); seg=tr[k:j]
        if len(seg)<2: continue
        upimp=np.where(seg[:,1]==1,seg[:,3],1-seg[:,3]); upimp=np.where(seg[:,2]==1,upimp,1-upimp) if False else upimp
        pr=float(np.median(np.where(seg[:,2]==1,np.where(seg[:,1]==1,seg[:,3],1-seg[:,3]),np.where(seg[:,1]==1,seg[:,3],1-seg[:,3]))))
        feats=[]
        for win in (60,180):
            a=np.searchsorted(ts,t-win); b_=bull[a:j]; u=usd[a:j]
            tot=u.sum()+1e-9; feats+= [ (b_*u).sum()/tot, (b_*u*(u>=big)).sum()/tot, math.log1p(tot) ]
        # entry price 20s later on each side (real buys)
        a2=np.searchsorted(ts,t+DELAY); b2=np.searchsorted(ts,t+DELAY+6,"right"); w2=tr[a2:b2]
        upbuy=w2[(w2[:,1]==1)&(w2[:,2]==1),3]; dnbuy=w2[(w2[:,1]==0)&(w2[:,2]==1),3]
        rows.append([st<cut,pr,float(up)]+feats+[upbuy.max() if len(upbuy) else np.nan, dnbuy.max() if len(dnbuy) else np.nan, st])
R=np.array(rows,float); tr_=R[:,0]==1; pr=np.clip(R[:,1],0.01,0.99); y=R[:,2]; X=R[:,3:9]
lg=np.log(pr/(1-pr))
def fit(Xm,yv,it=30):
    Xa=np.column_stack([np.ones(len(Xm)),Xm]); w=np.zeros(Xa.shape[1])
    for _ in range(it):
        p=1/(1+np.exp(-np.clip(Xa@w,-30,30))); g=Xa.T@(p-yv); H=(Xa*(p*(1-p))[:,None]).T@Xa+1e-4*np.eye(len(w)); w-=np.linalg.solve(H,g)
    return w
def pred(w,Xm): return 1/(1+np.exp(-np.clip(np.column_stack([np.ones(len(Xm)),Xm])@w,-30,30)))
ll=lambda p,yy:-np.mean(yy*np.log(np.clip(p,1e-4,1-1e-4))+(1-yy)*np.log(np.clip(1-p,1e-4,1-1e-4)))
w0=fit(lg[tr_,None],y[tr_]); w1=fit(np.column_stack([lg,X])[tr_],y[tr_])
print(f"  log-loss on last 40% of days: price only {ll(pred(w0,lg[~tr_,None]),y[~tr_]):.4f} | price + trade flow {ll(pred(w1,np.column_stack([lg,X])[~tr_]),y[~tr_]):.4f}  (lower = better)")
print("  flow weights (60s: $flow, whale flow, volume | 180s: same):", " ".join(f"{v:+.2f}" for v in w1[2:]))
# strict trading test: follow whale flow
for name,col,thr in (("$ flow last 60s",0,0.6),("whale flow last 60s",1,0.4),("$ flow last 3 min",3,0.5),("whale flow last 3 min",4,0.35)):
    for follow in (True,False):
        res=[]; seen=set()
        for i in range(len(R)):
            st=R[i,-1]
            if st in seen: continue
            v=X[i,col]
            if abs(v)<thr: continue
            side_up=(v>0)==follow
            price=pr[i] if side_up else 1-pr[i]
            if not (0.25<=price<=0.75): continue
            e=R[i,9] if side_up else R[i,10]
            if not np.isfinite(e) or e>price+0.02: continue
            seen.add(st); won=y[i]==1 if side_up else y[i]==0
            res.append(((1-e if won else -e)-FEE*e, R[i,0]))
        a=np.array(res)
        if len(a)<30: print(f"  {name:22} {'follow' if follow else 'fade  '}: only {len(a)} trades"); continue
        d1,d2=a[a[:,1]==1,0],a[a[:,1]==0,0]
        print(f"  {name:22} {'follow' if follow else 'fade  '} (|flow|>={thr}): {len(a)} trades | first 60% {100*d1.mean():+.2f}c | last 40% {100*d2.mean():+.2f}c | t={a[:,0].mean()/(a[:,0].std()/math.sqrt(len(a))):+.1f}")
