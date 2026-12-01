import sys, numpy as np, json, math
KIND=sys.argv[1]; sys.argv=["grid.py",KIND]
g=open("/home/user/pm-btc/grid.py").read().split("FEATS = [")[0]
exec(g)   # markets, buy_px, sell_px, last_buy, px, SC (1s Binance), T0
exec(open("/home/user/atlas/atlas2.py").read().split("OUT={}; DATA={}")[0].replace("import numpy as np, glob, json, math, datetime as dt","import glob, datetime as dt"))
from math import erf
Pm=json.load(open("/home/user/atlas/model_params.json"))["BTCUSDT"]; Phi=lambda z:0.5*(1+erf(z/math.sqrt(2)))
t1,o1,c1=load("BTCUSDT"); r1=np.diff(np.log(c1),prepend=np.log(o1[0])); how1=how_of(t1)
S1=np.array(Pm["season"])[how1]; csS=np.concatenate([[0],np.cumsum(S1)]); csd=np.concatenate([[0],np.cumsum(r1**2/S1)]); TT0=int(t1[0])
W=15 if KIND=="15m" else 60
def pnew(ts,tgt,left_s):
    i=int((ts-TT0)//60)-1; left=max(1,round(left_s/60)); pxx=px(ts)
    if i+1+left>=len(csS) or i<1500: return None
    H=min((5,15,30,60),key=lambda h:abs(h-left)); b=Pm[f"har{H}"]; d=[(csd[i+1]-csd[i+1-n])/n for n in (30,240,1440)]
    fv=math.exp(b[0]+b[1]*math.log(d[0]+1e-12)+b[2]*math.log(d[1]+1e-12)+b[3]*math.log(d[2]+1e-12))*b[4]*(csS[i+1+left]-csS[i+1])
    return Phi(Pm[f"scale{W}"]*math.log(pxx/tgt)/math.sqrt(max(fv,1e-12)))
res={}
for thr in (0.03,0.05,0.08,0.12):
  for lo,hi in ((0.25,0.75),(0.10,0.90)):
    out=[]
    for m in markets:
        for t in range(m["s"]+120,m["e"]-90,60 if W==15 else 120):
            if t-TT0>=len(c1)*60-4000: break
            pn=pnew(t,m["start"],m["e"]-t)
            if pn is None: continue
            pu=last_buy(m,"Up",t); pd_=last_buy(m,"Down",t)
            if pu is None or pd_ is None: continue
            for side,seen,fair in (("Up",pu,pn),("Down",pd_,1-pn)):
                if fair-seen>=thr and lo<=seen<=hi:
                    e=buy_px(m,side,t+DELAY)
                    if e is None or e>seen+0.02: continue
                    won=m["up"] if side=="Up" else not m["up"]; out.append(((1-e if won else -e)-FEE*e, m["s"]<cut, won)); break
            else: continue
            break
    a=np.array(out,dtype=float)
    if len(a)<20: print(f"thr {thr} {lo}-{hi}: too few"); continue
    d1,d2=a[a[:,1]==1,0],a[a[:,1]==0,0]
    tst=a[:,0].mean()/(a[:,0].std()/math.sqrt(len(a)))
    print(f"{KIND} | new odds beat price by >={int(thr*100)}c, price {int(lo*100)}-{int(hi*100)}c: {len(a)} trades ({len(a)/90:.1f}/day) | first 60% {100*d1.mean():+.2f}c (n={len(d1)}) | last 40% {100*d2.mean():+.2f}c (n={len(d2)}) | all {100*a[:,0].mean():+.2f}c t={tst:+.1f} won {a[:,2].mean():.0%}",flush=True)
