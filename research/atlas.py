import numpy as np, glob, json, math, datetime as dt
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York")
def load(sym):
    a=np.concatenate([np.load(f) for f in sorted(glob.glob(f"raw/{sym}-1m-*.npy"))]); a=a[np.argsort(a[:,0])]
    t=a[:,0].astype(np.int64); _,i=np.unique(t,return_index=True); a=a[i]; return a
R={}; OUT={}
def p(*x): print(*x, flush=True)
for sym in ["BTCUSDT","ETHUSDT","SOLUSDT","XRPUSDT"]:
    a=load(sym); t=a[:,0].astype(np.int64); o,h,l,c,v,tb=a[:,1],a[:,2],a[:,3],a[:,4],a[:,5],a[:,6]
    r=np.log(c/o)  # 1-minute return
    split=t<int(dt.datetime(2025,11,1,tzinfo=dt.timezone.utc).timestamp()); y1,y2=split,~split
    loc=[dt.datetime.fromtimestamp(x,ET) for x in t[::60]]  # hourly sample for speed
    how_h=np.array([d.weekday()*24+d.hour for d in loc]); how=np.repeat(how_h,60)[:len(t)]
    R[sym]=dict(t=t,c=c,r=r,how=how,y1=y1,y2=y2,v=v,tb=tb,h=h,l=l,o=o)
    p(f"\n===== {sym}: {len(t):,} minutes, {t.min()} .. {t.max()}")
    # A. volatility by hour of week (ET)
    absr=np.abs(r); vol_how=np.array([absr[(how==k)].mean() for k in range(168)]); base=absr.mean()
    v1=np.array([absr[(how==k)&y1].mean() for k in range(168)]); v2=np.array([absr[(how==k)&y2].mean() for k in range(168)])
    p(f"A vol seasonality: hour-of-week pattern year1 vs year2 correlation = {np.corrcoef(v1,v2)[0,1]:.2f}")
    hod=np.array([absr[how%24==k].mean() for k in range(24)])/base
    p("  vol by ET hour (x avg):", " ".join(f"{k}:{hod[k]:.2f}" for k in range(24)))
    wk=absr[how<120].mean()/base; we=absr[how>=120].mean()/base
    p(f"  weekdays {wk:.2f}x, weekends {we:.2f}x")
    OUT.setdefault(sym,{})["vol_how"]=[round(x/base,3) for x in vol_how]
    # B. autocorrelation / variance ratios (momentum vs mean reversion)
    for k in (1,5,15,60):
        rk=np.convolve(r,np.ones(k),'valid')[::k]; ac=np.corrcoef(rk[:-1],rk[1:])[0,1]
        ac1=np.corrcoef(np.convolve(r[y1],np.ones(k),'valid')[::k][:-1],np.convolve(r[y1],np.ones(k),'valid')[::k][1:])[0,1]
        ac2=np.corrcoef(np.convolve(r[y2],np.ones(k),'valid')[::k][:-1],np.convolve(r[y2],np.ones(k),'valid')[::k][1:])[0,1]
        p(f"B autocorr of {k:>2}-min returns (next {k} min): all {ac:+.3f} | y1 {ac1:+.3f} | y2 {ac2:+.3f}  (+ momentum, - reversal; |x|<0.02 = noise)")
    # I. after big moves
    sd=np.sqrt(np.convolve(r**2,np.ones(60),'full')[:len(r)]/60); sd[sd==0]=np.nan
    zr=r/np.roll(sd,1)
    for thr in (4,6):
        for side,cond in (("up",zr>thr),("down",zr<-thr)):
            idx=np.nonzero(cond)[0]; idx=idx[idx<len(r)-60]
            for hzn in (1,5,15):
                fut=np.array([np.log(c[i+hzn]/c[i]) for i in idx])/sd[idx]
                yy1=y1[idx]
                p(f"I after a {side} spike >{thr}sd (n={len(idx)}): next {hzn:>2}m drift {fut.mean():+.2f}sd  [y1 {fut[yy1].mean():+.2f} / y2 {fut[~yy1].mean():+.2f}]  continues {np.mean(np.sign(fut)==(1 if side=='up' else -1)):.0%}")
np.save("summary_tmp.npy",np.array([0]))
json.dump(OUT,open("vol_how.json","w"))
# H. lead-lag: BTC minute return -> others next minute
B=R["BTCUSDT"]
for sym in ["ETHUSDT","SOLUSDT","XRPUSDT"]:
    X=R[sym]; common,ib,ix=np.intersect1d(B["t"],X["t"],return_indices=True)
    rb=B["r"][ib]; rx=X["r"][ix]
    p(f"H BTC this minute -> {sym[:3]} next minute corr {np.corrcoef(rb[:-1],rx[1:])[0,1]:+.3f} | {sym[:3]} -> BTC next {np.corrcoef(rx[:-1],rb[1:])[0,1]:+.3f} | same-minute {np.corrcoef(rb,rx)[0,1]:+.2f}")
