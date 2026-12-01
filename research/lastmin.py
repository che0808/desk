import json, glob, math, sys, numpy as np
KIND=sys.argv[1]; DELAY=int(sys.argv[2]) if len(sys.argv)>2 else 20; FEE=0.003
z=np.load("/home/user/btc-model/data/spot.npz"); T0=int(z["t0"]); C=z["c"].astype(float); N=len(C)
L=np.log(C); r=np.diff(L,prepend=L[0]); cr2=np.concatenate([[0],np.cumsum(r*r)]); cs=np.concatenate([[0],np.cumsum(C)])
ptb={int(k):v for k,v in json.load(open("ptb.json")).items()}
from math import erf
Phi=lambda x:0.5*(1+erf(x/math.sqrt(2)))
def avg60(e): i=e-T0; return (cs[i+1]-cs[i+1-60])/60
def var_coef(left):
    # variance multiplier (in units of sigma^2 per second) of the average of the unknown part of the last-60s window,
    # for a random walk starting now; returns (k_known, var_of_sum_of_unknown)/60^2 factor
    n=min(60,left); s=np.arange(left-n+1,left+1)    # future seconds whose prices enter the average
    V=np.minimum.outer(s,s).sum()                    # sum_i sum_j min(s_i,s_j)
    return 60-n, V/3600.0
VC={l:var_coef(l) for l in range(1,400)}
def model_up(td,end,tgt):
    left=end-td; i=td-T0
    sig2=(cr2[i+1]-cr2[i+1-1800])/1800              # per-second variance, last 30 min
    k,vc=VC[left]
    known=(cs[end-T0+1-60+k]-cs[end-T0+1-60])/60 if k>0 else 0.0   # (prices already inside the average)
    mean=known+(60-k)/60*C[i]
    sd=math.sqrt(max(vc,1e-9)*sig2)*C[i]
    off=offset(td)
    return Phi((mean*math.exp(off)-tgt)/max(sd*1.0,1e-9))
# USD/USDT offset: rolling median of (official - Binance avg) from earlier windows
OFF=sorted((t,math.log(v[0]/avg60(t))) for t,v in ptb.items() if v[0] and 300<t-T0<N-5)
OT=np.array([a for a,b in OFF]); OV=np.array([b for a,b in OFF])
def offset(t):
    j=np.searchsorted(OT,t-300); return float(np.median(OV[max(0,j-24):j])) if j>3 else float(np.median(OV[:24]))
W={'5m':300,'15m':900}[KIND]
rows=[]
for f in sorted(glob.glob(f"/home/user/pm-btc/markets/{KIND}_*.json")):
    m=json.load(open(f))
    if m.get("missing") or "1" not in m["prices"] or len(m["trades"])<30: continue
    st,en=m["start"],m["end"]
    if st-T0<2000 or en-T0>=N-5: continue
    tgt=ptb.get(st,[None])[0]
    if not tgt: tgt=avg60(st)*math.exp(offset(st))
    tr=sorted(m["trades"]); ts=np.array([x[0] for x in tr])
    up=m["prices"][m["outcomes"].index("Up")]=="1"
    for left in (120,90,75,60,50,40,30):
        td=en-left
        a=np.searchsorted(ts,td-20); b=np.searchsorted(ts,td,"right"); seg=tr[a:b]
        imp=[(x[3] if x[1]=="Up" else 1-x[3]) for x in seg if x[2]=="BUY"]
        if not imp: continue
        mk=float(np.median(imp)); pm=model_up(td,en,tgt)
        a2=np.searchsorted(ts,td+DELAY); b2=np.searchsorted(ts,td+DELAY+6,"right"); w2=tr[a2:b2]
        ub=[x[3] for x in w2 if x[1]=="Up" and x[2]=="BUY"]; db=[x[3] for x in w2 if x[1]=="Down" and x[2]=="BUY"]
        rows.append((st,left,mk,pm,float(up),max(ub) if ub else np.nan,max(db) if db else np.nan))
R=np.array(rows); y=R[:,4]
ll=lambda p,yy:-np.mean(yy*np.log(np.clip(p,1e-3,1-1e-3))+(1-yy)*np.log(np.clip(1-p,1e-3,1-1e-3)))
print(f"{KIND}: {len(set(R[:,0]))} markets, delay {DELAY}s")
for left in (120,90,60,40,30):
    s=R[:,1]==left
    print(f"  {left:>3}s left: log-loss market {ll(R[s,2],y[s]):.4f} | 60s-average model {ll(R[s,3],y[s]):.4f}   (n={s.sum()})")
half=R[:,0]<np.median(R[:,0])
for thr in (0.05,0.10,0.20):
  for left in (120,90,75,60,50,40,30):
    s=(R[:,1]==left); out=[]
    for i in np.nonzero(s)[0]:
        mk,pm=R[i,2],R[i,3]
        if pm-mk>=thr: side=1; e=R[i,5]; won=y[i]==1
        elif (1-pm)-(1-mk)>=thr: side=0; e=R[i,6]; won=y[i]==0
        else: continue
        price=mk if side else 1-mk
        if not np.isfinite(e) or e>price+0.03 or e>0.97: continue
        out.append(((1-e if won else -e)-FEE*e, half[i], won))
    a=np.array(out,float)
    if len(a)<30: continue
    print(f"  gap>={int(thr*100):>2}c at {left:>3}s left (fill {DELAY}s later): {len(a):5d} trades ({len(a)/88:.1f}/day) | 1st half {100*a[a[:,1]==1,0].mean():+.2f}c | 2nd half {100*a[a[:,1]==0,0].mean():+.2f}c | all {100*a[:,0].mean():+.2f}c won {a[:,2].mean():.0%} t={a[:,0].mean()/(a[:,0].std()/math.sqrt(len(a))):+.1f}")
