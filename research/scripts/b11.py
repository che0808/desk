exec(open("b6.py").read().split('print("=== baseline')[0])
import warnings; warnings.filterwarnings("ignore")
def gate(pos,p,yrs=3):
    r=p.pct_change(); ex=(r-r.rolling(252).mean()).where(pos.shift(1)>0,0.0)
    return pos.where(ex.rolling(252*yrs,min_periods=252).sum().shift(1)>0,0.0)
def trio_gated(w=0.5,cap=0.5):
    parts=[];ex=[]
    for (a,s),(p,pos) in TP.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        v={"SPY":"SSO","QQQ":"QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        g=pos.shift(1)*(rv-c)*0.5
        parts.append((g-pos.diff().abs()*0.0004/2)); ex.append(pos.shift(1))
    P=pd.concat(parts,axis=1).fillna(0)*w; E=pd.concat(ex,axis=1).fillna(0)*w
    e=E.sum(axis=1); sc=np.minimum(1,cap/e.replace(0,np.nan)).fillna(1)
    return (P.sum(axis=1)*sc).reindex(idx).fillna(0)
core=M[0.03].reindex(idx).fillna(0)
setups={
 "A. as backtested (core T-bill+3%) + BTC + trio": mix(core,btc,0.3)+build(vehicle=True)[0],
 "B. + off-switch on dip rules": mix(core,btc,0.3)+trio_gated(),
 "C. B with core cut 3%/yr (hindsight haircut)": mix(core-0.03/252,btc,0.3)+trio_gated(),
}
spy=F["SPY"]["adj"].pct_change().reindex(idx).fillna(0)
setups["SPY buy & hold"]=spy
print("=== 1. realistic / conservative estimates ===")
for nm,r in setups.items():
    A=m2(r,"2015","2026-11"); B=m2(r,"2021","2026-11")
    yr=(1+r["2015":"2026-11"]).groupby(r["2015":"2026-11"].index.year).prod()-1
    print(f"{nm:48s} 2015-26 {A[0]:5.1%}/DD{A[1]:3.0%}  2021-26 {B[0]:5.1%}/DD{B[1]:3.0%}  worst year {yr.min():+.0%}  losing years {(yr<0).sum()}/{len(yr)}")
print("=== 2. Monte Carlo: 10,000 five-year paths, 12-month blocks of real monthly returns 2015-2026 ===")
rng=np.random.default_rng(42)
def mc(r,n=10000,yrs=5,blk=12):
    m=(1+r["2015":"2026-11"]).resample("ME").prod().values-1; L=len(m); out=[];dds=[];losing=[]
    for _ in range(n):
        seq=[]
        while len(seq)<yrs*12:
            k=rng.integers(0,L-blk); seq+=list(m[k:k+blk])
        seq=np.array(seq[:yrs*12]); eq=np.cumprod(1+seq); out.append(eq[-1])
        dds.append((1-eq/np.maximum.accumulate(eq)).max()); losing.append((np.prod(1+seq.reshape(yrs,12),axis=1)<1).any())
    out=np.array(out)*10000; dds=np.array(dds)
    return out,dds,np.mean(losing)
for nm in ["C. B with core cut 3%/yr (hindsight haircut)","SPY buy & hold"]:
    o,d,l=mc(setups[nm])
    print(f"{nm}:\n   $10,000 after 5 years: 10th pct ${np.percentile(o,10):,.0f} | median ${np.median(o):,.0f} | 90th ${np.percentile(o,90):,.0f}; chance of ending below $10,000: {(o<10000).mean():.0%}")
    print(f"   chance of at least one losing calendar-like year: {l:.0%}; chance of a drop >30%: {(d>0.30).mean():.0%}; >40%: {(d>0.40).mean():.0%}; >50%: {(d>0.50).mean():.0%}")
