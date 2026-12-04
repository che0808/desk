exec(open("b6.py").read().split('print("=== baseline')[0])
cm=pd.read_pickle("ext/cm/btc.pkl"); bp=cm.PriceUSD.dropna()
aa=cm.AdrActCnt.reindex(bp.index).ffill().rolling(30).mean(); good=(aa>aa.rolling(365).mean())
def sl(mult):
    r=bp.pct_change(); c=cf.reindex(bp.index).ffill().fillna(0.0001)
    w=sum((bp>bp.rolling(k).mean()).astype(float) for k in (20,50,100))/3*mult
    x=(1+(w.shift(1)*r+(1-w.shift(1))*c-w.diff().abs()*0.002)).cumprod()
    return x.reindex(idx,method="ffill").pct_change().fillna(0)
core=M[0.03].reindex(idx).fillna(0); trio,_=build(vehicle=True)
def full(s): return mix(core,s,0.3)+trio
def sc(r): A=m2(r,"2015","2020"); B=m2(r,"2021","2026-11"); C=m2(r,"2015","2026-11"); return A,B,C
for nm,s in [("BTC sleeve as is",sl(1.0)),("sleeve half-size when active addresses falling",sl(pd.Series(np.where(good,1,0.5),index=bp.index)))]:
    A,B,C=sc(full(s)); print(f"{nm:50s} 15-20 {A[0]:5.1%}/DD{A[1]:3.0%} 21-26 {B[0]:5.1%}/DD{B[1]:3.0%} all {C[0]:5.1%}/DD{C[1]:3.0%} ratio {C[0]/C[1]:.2f}",flush=True)
rng=np.random.default_rng(9); g=good.values; res=[]
for i in range(100):
    k=rng.integers(200,len(g)-200); m=pd.Series(np.where(np.roll(g,k),1,0.5),index=bp.index); C=sc(full(sl(m)))[2]; res.append(C[0]/C[1])
print(f"null (shuffled address signal) ratio: median {np.median(res):.2f}, 95th {np.percentile(res,95):.2f}")
