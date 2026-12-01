import numpy as np, glob, json, math, datetime as dt
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York"); CUT=int(dt.datetime(2025,11,1,tzinfo=dt.timezone.utc).timestamp())
def p(*x): print(*x, flush=True)
def load(sym):
    a=np.concatenate([np.load(f) for f in sorted(glob.glob(f"raw/{sym}-1m-*.npy"))]); a=a[np.argsort(a[:,0])]
    _,i=np.unique(a[:,0].astype(np.int64),return_index=True); a=a[i]
    # make a dense minute grid (forward fill gaps)
    t0,t1=int(a[0,0]),int(a[-1,0]); n=(t1-t0)//60+1; idx=((a[:,0].astype(np.int64)-t0)//60)
    c=np.full(n,np.nan); c[idx]=a[:,4]; o=np.full(n,np.nan); o[idx]=a[:,1]
    for arr in (c,o):
        m=np.isnan(arr); 
        if m.any(): ii=np.where(~m,np.arange(n),0); np.maximum.accumulate(ii,out=ii); arr[:]=arr[ii]
    t=t0+60*np.arange(n); return t,o,c
def how_of(t):
    hrs=t[::60]; h=np.array([ (lambda d:d.weekday()*24+d.hour)(dt.datetime.fromtimestamp(int(x),ET)) for x in hrs]); return np.repeat(h,60)[:len(t)]
OUT={}; DATA={}
for sym in ["BTCUSDT","ETHUSDT","SOLUSDT","XRPUSDT"]:
    t,o,c=load(sym); r=np.diff(np.log(c),prepend=np.log(o[0])); how=how_of(t); y1=t<CUT
    DATA[sym]=(t,o,c,r,how,y1)
B=DATA["BTCUSDT"]
p("== H. Does one coin lead another by a minute?")
for sym in ["ETHUSDT","SOLUSDT","XRPUSDT"]:
    t,o,c,r,how,y1=DATA[sym]; tb,_,_,rb,_,_=B; common,ib,ix=np.intersect1d(tb,t,return_indices=True); a,b=rb[ib],r[ix]
    p(f"  BTC now -> {sym[:3]} next min: corr {np.corrcoef(a[:-1],b[1:])[0,1]:+.3f}   {sym[:3]} now -> BTC next: {np.corrcoef(b[:-1],a[1:])[0,1]:+.3f}   same minute: {np.corrcoef(a,b)[0,1]:+.2f}")
p("\n== Drift by ET hour (BTC, mean 1-min return in bp x 60 = per hour), year1 vs year2")
t,o,c,r,how,y1=B; hod=how%24
d1=np.array([r[(hod==k)&y1].mean()*60*1e4 for k in range(24)]); d2=np.array([r[(hod==k)&~y1].mean()*60*1e4 for k in range(24)])
p("  hour: "+" ".join(f"{k}:{d1[k]:+.1f}/{d2[k]:+.1f}" for k in range(24)))
p(f"  same sign both years: {np.mean(np.sign(d1)==np.sign(d2)):.0%} of hours (50% = coin flip); corr {np.corrcoef(d1,d2)[0,1]:+.2f}")
dow1=[r[(how//24==k)&y1].mean()*1440*1e4 for k in range(7)]; dow2=[r[(how//24==k)&~y1].mean()*1440*1e4 for k in range(7)]
p("  day-of-week drift bp/day (y1/y2): "+" ".join(f"{'MTWTFSS'[k]}:{dow1[k]:+.0f}/{dow2[k]:+.0f}" for k in range(7)))
p("\n== Round numbers (BTC $1,000 levels): price within 0.15% below/above a round level -> touches it within 15 min?")
lvl=1000.0
for side in ("below","above"):
    res={}
    for name,off in (("round $1000",0.0),("random level",337.0)):
        L=np.floor((c-off)/lvl)*lvl+off+(lvl if side=="below" else 0)
        dist=(L-c)/c if side=="below" else (c-L)/c
        idx=np.nonzero((dist>0.0005)&(dist<0.0015))[0][::7]; idx=idx[idx<len(c)-15]
        hit=np.array([ (c[i+1:i+16].max()>=L[i]) if side=="below" else (c[i+1:i+16].min()<=L[i]) for i in idx])
        brk=np.array([ (c[i+15]>L[i]) if side=="below" else (c[i+15]<L[i]) for i in idx])
        res[name]=(hit.mean(),brk.mean(),len(idx))
    p(f"  price {side} level: touch within 15m round {res['round $1000'][0]:.1%} vs random {res['random level'][0]:.1%} | ends 15m past it round {res['round $1000'][1]:.1%} vs random {res['random level'][1]:.1%}  (n={res['round $1000'][2]})")
p("\n== Funding times (00/08/16 UTC): volatility in the 10 minutes around vs normal")
mins=(t%86400)//60; near=np.isin(mins%480,[478,479,0,1,2,3,4,5,6,7]); p(f"  BTC vol near funding {np.abs(r[near]).mean()/np.abs(r).mean():.2f}x average")

p("\n== VOLATILITY FORECAST for the rest of a window (the core of accurate odds)")
for sym in ["BTCUSDT","ETHUSDT","SOLUSDT","XRPUSDT"]:
    t,o,c,r,how,y1=DATA[sym]; r2=r**2
    season=np.array([r2[(how==k)&y1].mean() for k in range(168)]); season/=season.mean()
    S=season[how]; cs2=np.concatenate([[0],np.cumsum(r2)]); csS=np.concatenate([[0],np.cumsum(S)]); csd=np.concatenate([[0],np.cumsum(r2/S)])
    rows=[]
    for H in (5,15,30,60):
        idx=np.arange(1440,len(r)-H,7)
        fut=(cs2[idx+1+H]-cs2[idx+1])              # realized variance next H minutes
        rv30=(cs2[idx+1]-cs2[idx+1-30])/30; rv240=(cs2[idx+1]-cs2[idx+1-240])/240; rv1440=(cs2[idx+1]-cs2[idx+1-1440])/1440
        d30=(csd[idx+1]-csd[idx+1-30])/30; d240=(csd[idx+1]-csd[idx+1-240])/240; d1440=(csd[idx+1]-csd[idx+1-1440])/1440
        sfut=(csS[idx+1+H]-csS[idx+1])
        A=rv30*H                                  # current app: trailing 30 min
        X=np.column_stack([np.ones(len(idx)),np.log(d30+1e-12),np.log(d240+1e-12),np.log(d1440+1e-12)])
        yv=np.log(fut/sfut+1e-12); tr=y1[idx]
        beta=np.linalg.lstsq(X[tr],yv[tr],rcond=None)[0]
        Bf=np.exp(X@beta)*sfut
        # bias correction (log -> level) fitted on y1
        k=np.mean(fut[tr])/np.mean(Bf[tr]); Bf*=k
        ql=lambda f:np.mean(fut[~tr]/f-np.log(fut[~tr]/f+1e-15)-1)
        rows.append((H,ql(A[~tr]),ql(Bf[~tr])))
        OUT.setdefault(sym,{})[f"har{H}"]=[float(x) for x in beta]+[float(k)]
    OUT[sym]["season"]=[round(float(x),4) for x in season]
    p(f"  {sym[:3]}: forecast error (QLIKE, lower=better) on year 2 — "+" | ".join(f"{H}m: old {a:.3f} -> new {b:.3f} ({100*(a-b)/a:.0f}% better)" for H,a,b in rows))
json.dump(OUT,open("model_params.json","w"))
p("\nsaved model_params.json")
