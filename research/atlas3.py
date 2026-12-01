import numpy as np, json, math, datetime as dt
exec(open("atlas2.py").read().split("OUT={}; DATA={}")[0])
from math import erf
P=json.load(open("model_params.json"))
Phi=lambda z:0.5*(1+np.vectorize(erf)(z/np.sqrt(2)))
def ll(p,y): p=np.clip(p,1e-4,1-1e-4); return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
RES={}
for sym in ["BTCUSDT","ETHUSDT","SOLUSDT","XRPUSDT"]:
    t,o,c,r,how,y1=load(sym)+(None,)*0 if False else (None,)*6
    t,o,c=load(sym); r=np.diff(np.log(c),prepend=np.log(o[0])); how=how_of(t); y1=t<CUT; r2=r**2
    season=np.array(P[sym]["season"]); S=season[how]
    cs2=np.concatenate([[0],np.cumsum(r2)]); csS=np.concatenate([[0],np.cumsum(S)]); csd=np.concatenate([[0],np.cumsum(r2/S)])
    for W in (15,60):
        starts=np.nonzero((t%(W*60))==0)[0]; starts=starts[(starts>1500)&(starts<len(t)-W-1)]
        rows=[]
        for k in (range(1,W-1) if W==15 else range(5,W-2,5)):
            i=starts+k-1            # decision at the close of minute k-1 of the window -> left = W-k minutes
            left=W-k; tgt=o[starts]; px=c[i]; y=(c[starts+W-1]>tgt).astype(float)
            z0=np.log(px/tgt)
            rv30=(cs2[i+1]-cs2[i+1-30])/30; old=np.sqrt(np.maximum(rv30,1e-12)*left)
            H=min((5,15,30,60),key=lambda h:abs(h-left)); b=P[sym][f"har{H}"]
            d30=(csd[i+1]-csd[i+1-30])/30; d240=(csd[i+1]-csd[i+1-240])/240; d1440=(csd[i+1]-csd[i+1-1440])/1440
            fv=np.exp(b[0]+b[1]*np.log(d30+1e-12)+b[2]*np.log(d240+1e-12)+b[3]*np.log(d1440+1e-12))*b[4]*(csS[i+1+left]-csS[i+1])
            new=np.sqrt(np.maximum(fv,1e-12))
            m1=(c[i]-c[i-1])/c[i]; m3=(c[i]-c[i-3])/c[i]
            rows.append(dict(z_old=z0/old,z_new=z0/new,m1=m1/new*np.sqrt(left),m3=m3/new*np.sqrt(left/3),y=y,tr=y1[starts],left=np.full(len(i),left)))
        D={k:np.concatenate([r_[k] for r_ in rows]) for k in rows[0]}
        tr,te=D["tr"],~D["tr"]; y=D["y"]
        # calibrate a scale on y1 (fat tails / overconfidence)
        best=lambda zz:min(np.linspace(0.6,1.4,81),key=lambda s:ll(Phi(s*zz[tr]),y[tr]))
        s_old,s_new=best(D["z_old"]),best(D["z_new"])
        # momentum add-on: logistic on [s*z, m1, m3] fitted on y1
        X=np.column_stack([s_new*D["z_new"],np.clip(D["m1"],-5,5),np.clip(D["m3"],-5,5)])
        from numpy.linalg import solve
        w=np.zeros(4); Xa=np.column_stack([np.ones(len(y)),X])
        for _ in range(25):
            pr=1/(1+np.exp(-np.clip(Xa[tr]@w,-30,30))); g=Xa[tr].T@(pr-y[tr]); Hh=(Xa[tr]*(pr*(1-pr))[:,None]).T@Xa[tr]+1e-6*np.eye(4); w-=solve(Hh,g)
        pm=1/(1+np.exp(-np.clip(Xa[te]@w,-30,30)))
        base=ll(np.full(te.sum(),y[tr].mean()),y[te])
        r_=dict(old=ll(Phi(D["z_old"][te]),y[te]),old_cal=ll(Phi(s_old*D["z_old"][te]),y[te]),new=ll(Phi(D["z_new"][te]),y[te]),new_cal=ll(Phi(s_new*D["z_new"][te]),y[te]),mom=ll(pm,y[te]))
        acc=lambda p_:np.mean((p_>0.5)==(y[te]==1))
        print(f"{sym[:3]} {W}m windows, year-2 test ({te.sum():,} decisions): log-loss  coin-flip {base:.4f} | old odds {r_['old']:.4f} | old+calibrated {r_['old_cal']:.4f} (x{s_old:.2f}) | NEW {r_['new']:.4f} | NEW+calibrated {r_['new_cal']:.4f} (x{s_new:.2f}) | +momentum {r_['mom']:.4f}  momentum weights {w[2]:+.3f},{w[3]:+.3f}", flush=True)
        # calibration check of the final model: predicted vs actual by bucket
        pf=Phi(s_new*D["z_new"][te]); bins=np.linspace(0,1,11); idx=np.digitize(pf,bins)-1
        cal=[(round(float(pf[idx==b].mean()),3),round(float(y[te][idx==b].mean()),3),int((idx==b).sum())) for b in range(10) if (idx==b).sum()>200]
        print("    calibration (predicted -> actual):"," ".join(f"{a:.2f}->{b_:.2f}" for a,b_,n in cal), flush=True)
        P[sym][f"scale{W}"]=float(s_new); RES[f"{sym}{W}"]=r_
json.dump(P,open("model_params.json","w")); print("saved")
