exec(open("mr_alloc.py").read().split('print("=== Dip basket')[0])
def ovl(combos,w,cap,mode="close",cost=0.0004):
    parts=[];expos=[]
    for a,s in combos:
        d=F[a]; p,S=signals(a); pos=S[s]; adjf=(d["adj"]/d["close"]).reindex(p.index); o=d["open"].reindex(p.index)*adjf
        c=cf.reindex(p.index).ffill()
        g=pos.shift(1)*(p.pct_change()-c-0.005/252) if mode=="close" else pos.shift(1)*(o.shift(-1)/o-1-c-0.005/252)
        parts.append((g-pos.diff().abs()*cost/2).rename(a+s)); expos.append(pos.shift(1).rename(a+s))
    P=pd.concat(parts,axis=1).fillna(0)*w; E=pd.concat(expos,axis=1).fillna(0)*w
    ex=E.sum(axis=1); sc=np.minimum(1,cap/ex.replace(0,np.nan)).fillna(1)
    return (P.sum(axis=1)*sc).reindex(idx).fillna(0),(ex*sc).reindex(idx).fillna(0)
spyx=(F["SPY"]["adj"].pct_change()-cf-0.005/252).reindex(idx).fillna(0)
def null(e,n=100):
    rng=np.random.default_rng(2); return np.percentile([m2(base+pd.Series(np.roll(e.values,rng.integers(100,len(e)-100)),index=idx)*spyx,"2015","2026-11")[0] for _ in range(n)],[50,95])
rep("chosen (no add-on)",base)
ov,e=ovl([("SPY","RSI2<10 & uptrend, exit >5d avg")],0.5,0.5); rep("chosen + RSI2 SPY 0.5x (current add-on)",base+ov); print("   null",null(e).round(3))
# individual strongest TRAIN-selected combos on liquid index ETFs
R=pd.read_pickle("ext/mr_scan.pkl")
cand=R[R.asset.isin(["SPY","QQQ","IWM","DIA"])&(R.t_tr>2.0)].sort_values("t_tr",ascending=False)
for a,s in zip(cand.asset,cand.sig):
    ov,e=ovl([(a,s)],0.5,0.5); A=m2(base+ov,"2015","2020"); B=m2(base+ov,"2021","2026-11"); C=m2(base+ov,"2015","2026-11")
    nl=null(e,60)
    print(f"  +0.5x {a} {s:40s} 15-20 {A[0]:5.1%} 21-26 {B[0]:5.1%} all {C[0]:5.1%}/DD{C[1]:3.0%} | null med {nl[0]:.1%} 95th {nl[1]:.1%} -> {'PASS' if (A[0]>0.491 and B[0]>0.281 and C[0]>nl[1]) else 'fail'}",flush=True)
sel=pd.read_pickle("ext/mr_sel.pkl"); combos=list(zip(sel.asset,sel.sig))
for w,cap in [(0.1,0.5),(0.1,1.0),(0.25,1.0)]:
    for mode in ["close","next_open"]:
        ov,e=ovl(combos,w,cap,mode); rep(f"chosen + 49-combo basket w{w} cap{cap} {mode}",base+ov); print("   null",null(e,60).round(3),"avg expo",round(e.mean(),2))
