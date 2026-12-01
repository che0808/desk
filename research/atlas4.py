import numpy as np, json, glob, math
exec(open("atlas2.py").read().split("OUT={}; DATA={}")[0])
from math import erf
P=json.load(open("model_params.json")); Phi=lambda z:0.5*(1+erf(z/math.sqrt(2)))
def ll(p,y): p=np.clip(p,1e-3,1-1e-3); return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
t,o,c=load("BTCUSDT"); r=np.diff(np.log(c),prepend=np.log(o[0])); how=how_of(t); r2=r**2
season=np.array(P["BTCUSDT"]["season"]); S=season[how]
cs2=np.concatenate([[0],np.cumsum(r2)]); csS=np.concatenate([[0],np.cumsum(S)]); csd=np.concatenate([[0],np.cumsum(r2/S)])
T0=int(t[0])
def model(ts,tgt,left_s,W):
    i=(ts-T0)//60-1; left=max(1,round(left_s/60)); px=c[i]
    H=min((5,15,30,60),key=lambda h:abs(h-left)); b=P["BTCUSDT"][f"har{H}"]
    d=[(csd[i+1]-csd[i+1-n])/n for n in (30,240,1440)]
    fv=math.exp(b[0]+b[1]*math.log(d[0]+1e-12)+b[2]*math.log(d[1]+1e-12)+b[3]*math.log(d[2]+1e-12))*b[4]*(csS[i+1+left]-csS[i+1])
    rv30=(cs2[i+1]-cs2[i+1-30])/30
    z=math.log(px/tgt); return Phi(P["BTCUSDT"][f"scale{W}"]*z/math.sqrt(max(fv,1e-12))), Phi(z/math.sqrt(max(rv30*left,1e-12)))
for kind,W in (("15m",15),("1hb",60)):
    rows=[]
    for f in sorted(glob.glob(f"/home/user/pm-btc/markets/{kind}_*.json")):
        m=json.load(open(f))
        if m.get("missing") or "1" not in m["prices"] or len(m["trades"])<50: continue
        if m["end"]>=t[-1]: continue
        up=m["prices"][m["outcomes"].index("Up")]=="1"; st=m["start"]
        si=(st-T0)//60; tgt=o[si] if kind=="1hb" else c[si-1]
        tr=sorted(m["trades"])
        for k in (range(2,14) if W==15 else range(5,56,5)):
            ts=st+k*60; win=[(x[3] if x[1]=="Up" else 1-x[3]) for x in tr if ts-20<=x[0]<=ts and x[2]=="BUY"]
            if not win: continue
            pm=float(np.median(win))
            pn,po=model(ts,tgt,st+W*60-ts,W); rows.append((pm,pn,po,float(up),st))
    a=np.array(rows); y=a[:,3]; half=a[:,4]<np.median(a[:,4])
    # blend: logit-weighted combination fitted on first half
    lg=lambda p:np.log(np.clip(p,1e-3,1-1e-3)/(1-np.clip(p,1e-3,1-1e-3)))
    best=min(np.linspace(0,1,21),key=lambda w:ll(1/(1+np.exp(-(w*lg(a[half,1])+(1-w)*lg(a[half,0])))),y[half]))
    bl=1/(1+np.exp(-(best*lg(a[~half,1])+(1-best)*lg(a[~half,0]))))
    print(f"Polymarket BTC {kind}: {len(a):,} moments, second-half test: log-loss  market {ll(a[~half,0],y[~half]):.4f} | old app odds {ll(a[~half,2],y[~half]):.4f} | NEW odds {ll(a[~half,1],y[~half]):.4f} | best blend ({best:.2f} new / {1-best:.2f} market) {ll(bl,y[~half]):.4f}")
    # where they disagree by 5c+, who was right?
    d=a[:,1]-a[:,0]; big=np.abs(d)>=0.05
    side_up=d>0; won=np.where(side_up,y,1-y); price=np.where(side_up,a[:,0],1-a[:,0])
    pnl=won-price-0.003*price
    for lab,msk in (("all",big),("2nd half",big&~half),("25-75c only",big&(price>=0.25)&(price<=0.75))):
        print(f"   when NEW odds beat market by 5c+ ({lab}, n={msk.sum()}): buying that side made {100*pnl[msk].mean():+.2f}c/contract, won {won[msk].mean():.0%}")
