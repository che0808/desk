import sys, numpy as np, math
KIND=sys.argv[1]; sys.argv=["grid.py",KIND]
exec(open("/home/user/pm-btc/grid.py").read().split("FEATS = [")[0])
W=900 if KIND=="15m" else 3600
# BTC moves over the previous 15 and 60 minutes, normalised by 30-min 1s vol
def mv(t,w): return math.log(px(t)/px(t-w))/(vol(t)*math.sqrt(w))
samples=[]
for m in markets[::7]:
    for t in range(m["s"]+60,m["e"]-120,300): samples.append((mv(t,900),mv(t,3600)))
S=np.array(samples); q={(w,qq):np.quantile(S[:,i],qq) for i,w in enumerate((900,3600)) for qq in (0.05,0.10,0.90,0.95)}
print(KIND, "thresholds (sd):", {k:round(v,2) for k,v in q.items()})
for w in (900,3600):
  for tail in (0.05,0.10):
    for when,(a,b) in (("at window start",(60,61)),("first third",(60,W//3)),("any time",(60,W-120))):
      res=[]
      for m in markets:
        for t in range(m["s"]+a,m["s"]+b,60):
            x=mv(t,w)
            if x<=q[(w,tail)]: side="Up"
            elif x>=q[(w,1-tail)]: side="Down"
            else: continue
            seen=last_buy(m,side,t)
            if seen is None or not 0.25<=seen<=0.75: continue
            e=buy_px(m,side,t+DELAY)
            if e is None or e>seen+0.02: continue
            won=m["up"] if side=="Up" else not m["up"]; res.append(((1-e if won else -e)-FEE*e, m["s"]<cut, won)); break
      a_=np.array(res,float)
      if len(a_)<30: continue
      print(f"  after a big {w//60}-min move (top/bottom {int(tail*100)}%), {when:16}: bet the reversal -> {len(a_)} trades | first 60% {100*a_[a_[:,1]==1,0].mean():+.2f}c | last 40% {100*a_[a_[:,1]==0,0].mean():+.2f}c | all {100*a_[:,0].mean():+.2f}c won {a_[:,2].mean():.0%} t={a_[:,0].mean()/(a_[:,0].std()/math.sqrt(len(a_))):+.1f}")
