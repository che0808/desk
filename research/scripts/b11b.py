exec(open("b11.py").read().split('print("=== 1.')[0])
rng=np.random.default_rng(43)
def mc(r,a,b,n=10000,yrs=5,blk=12):
    m=(1+r[a:b]).resample("ME").prod().values-1; L=len(m); out=[];dds=[];losing=[]
    for _ in range(n):
        seq=[]
        while len(seq)<yrs*12:
            k=rng.integers(0,L-blk); seq+=list(m[k:k+blk])
        seq=np.array(seq[:yrs*12]); eq=np.cumprod(1+seq); out.append(eq[-1]); dds.append((1-eq/np.maximum.accumulate(eq)).max()); losing.append((np.prod(1+seq.reshape(yrs,12),axis=1)<1).any())
    o=np.array(out)*10000; d=np.array(dds)
    return f"10th ${np.percentile(o,10):,.0f} | median ${np.median(o):,.0f} | 90th ${np.percentile(o,90):,.0f}; below $10k {(o<10000).mean():.0%}; losing year {np.mean(losing):.0%}; drop>30% {(d>0.3).mean():.0%}, >40% {(d>0.4).mean():.0%}, >50% {(d>0.5).mean():.0%}"
coreH=core-0.03/252; cash=cf.reindex(idx).ffill()
C=mix(coreH,btc,0.3)+trio_gated()
noBTC=mix(coreH,cash,0.3)+trio_gated()   # Bitcoin edge disappears: sleeve earns only T-bills
print("Stress 1 - resample only 2021-26:            ",mc(C,"2021","2026-11"))
print("Stress 2 - Bitcoin sleeve earns only cash (2015-26):",mc(noBTC,"2015","2026-11"))
m2n=m2(noBTC,"2015","2026-11"); print(f"   (no-BTC version backtest 2015-26: {m2n[0]:.1%}/DD{m2n[1]:.0%})")
# Stress 3: core only incl. 2008 crash, 2002-2026, with haircut, plus trio (from 2008 data) - BTC excluded since it did not exist
core_full=M[0.03]; ci=core_full.index; coreHf=core_full-0.03/252
print("Stress 3 - core alone (haircut) 2002-26, incl. 2008:",mc(coreHf,"2002","2026-11"))
spyf=F["SPY"]["adj"].pct_change().reindex(ci).fillna(0)
print("   SPY buy&hold 2002-26 for comparison:            ",mc(spyf,"2002","2026-11"))
