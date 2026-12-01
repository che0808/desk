import json, numpy as np
z=np.load("/home/user/btc-model/data/spot.npz"); T0=int(z["t0"]); C=z["c"]; cs=np.concatenate([[0],np.cumsum(C)])
d=json.load(open("ptb.json")); pts=[]
for k,(a,b) in d.items():
    t=int(k)
    if a: pts.append((t,float(a)))
    if b: pts.append((t+300,float(b)))
pts=np.array(sorted(set(pts))); t=pts[:,0].astype(int); v=pts[:,1]; ok=(t-T0-400>=0)&(t-T0+30<len(C)); t,v=t[ok],v[ok]
def score(b):
    diff=1e4*np.log(v/b)
    # remove slow-moving USD/USDT offset: subtract rolling median of the previous 24 prints' diffs
    off=np.array([np.median(diff[max(0,i-24):i]) if i>3 else np.median(diff[:24]) for i in range(len(diff))])
    r=diff-off; return np.median(np.abs(r)), np.mean(np.abs(r)<2)
print("Binance price shifted by L seconds (after removing the USD/USDT offset):")
for L in (-90,-60,-45,-30,-20,-10,-5,0,5):
    m,f=score(C[t-T0+L]); print(f"  L={L:+4d}s  median gap {m:.2f} bp, within 2bp {f:.0%}")
print("Average of Binance over a window ending L seconds from the official time:")
for N in (10,30,60,90,120,180):
    for L in (0,-10,-20):
        e=t-T0+L+1; b=(cs[e]-cs[e-N])/N; m,f=score(b); print(f"  last {N:>3}s ending {L:+3d}s: median gap {m:.2f} bp, within 2bp {f:.0%}")
