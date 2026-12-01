import json, numpy as np
z=np.load("/home/user/btc-model/data/spot.npz"); T0=int(z["t0"]); C=z["c"]
d=json.load(open("ptb.json"))
pts=[]
for k,(a,b) in d.items():
    t=int(k)
    if a: pts.append((t,float(a)))
    if b: pts.append((t+300,float(b)))
pts=np.array(sorted(set(pts))); t=pts[:,0].astype(int); v=pts[:,1]
ok=(t-T0-30>=0)&(t-T0+30<len(C)); t,v=t[ok],v[ok]
print(f"{len(t)} official Chainlink prints vs Binance 1-second closes")
best=None
for L in range(-20,21):
    b=C[t-T0+L]; diff=1e4*np.log(v/b); md=np.median(np.abs(diff-np.median(diff)))
    if best is None or md<best[1]: best=(L,md,np.median(diff))
    if L in (-10,-5,-3,-2,-1,0,1,2,3,5,10): print(f"  Binance price {L:+3d}s from the official time: median gap {md:.2f} bp (offset {np.median(diff):+.2f} bp)")
print(f"BEST MATCH: Binance at {best[0]:+d}s (median gap {best[1]:.2f} bp; a level offset of {best[2]:+.2f} bp ≈ ${best[2]*1e-4*80000:+.0f} at $80k)")
# averages: does Chainlink look like an average of the last N seconds?
for N in (1,5,10,30,60):
    b=np.array([C[x-T0-N+1:x-T0+1].mean() for x in t]); diff=1e4*np.log(v/b)
    print(f"  vs average of Binance's last {N:>2}s: median gap {np.median(np.abs(diff-np.median(diff))):.2f} bp")
