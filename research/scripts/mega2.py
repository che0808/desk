import pandas as pd, numpy as np, sys
src=open("mega.py").read().split("Fe=pd.DataFrame(feats)")[0]
exec(src)
Fe=pd.DataFrame(feats).loc["1990":"2026-11"].ffill()
Fe=Fe.loc[:,Fe.loc["1999":].notna().mean()>0.99]
# strategy streams (monthly) from ultimate pool + the machine
sys.path.insert(0,".")
exec(open("ultimate.py").read().split("start=M.index.get_loc")[0])
R=pd.read_pickle("ext/ultimate_R.pkl"); u2=pd.read_pickle("ext/ult2.pkl")
Mx=M.copy(); Mx["MACHINE vt30"]=u2["vt30"]; Mx["MACHINE raw"]=R["Machine 50/50 (EW2x+top5)"]; Mx["EW all"]=R["EW all"]
Mx=Mx.loc["2002-02":"2026-11"]
cash_m=Mc.reindex(Mx.index); Mx=Mx.apply(lambda c:c.fillna(cash_m))
# decision at t uses features at t-1 month end; return realized in month t
Fe=Fe.shift(1).reindex(Mx.index).ffill()
Fe=Fe.loc[:,Fe.notna().all()]
X=Fe.values; T,N=X.shape; tr=(Mx.index<"2014-01-01"); te=~tr
qs=np.quantile(X[tr],[.2,.35,.5,.65,.8],axis=0)
S=np.concatenate([(d*(X-qs[i])>0) for i in range(5) for d in [1,-1]],axis=1)
RN=[f"{c} {'>' if d>0 else '<'}q{q}" for q in [.2,.35,.5,.65,.8] for d in [1,-1] for c in Fe.columns]
Rv=Mx.values; SN=list(Mx.columns); K=len(SN); cv=cash_m.values
print(f"features {N}, rules {S.shape[1]}, strategies {K}, months {T} (train 2002-13, test 2014-26)")
def cagr(Rm,mask):  # Rm: T x n
    g=np.log1p(np.clip(Rm[mask],-0.99,None)).sum(0); return np.expm1(g*12/mask.sum())
def maxdd(r):
    c=np.cumprod(1+r); return (1-c/np.maximum.accumulate(c)).max()
st_tr=cagr(Rv,tr); st_te=cagr(Rv,te)
bi=np.argmax(st_tr)
print(f"benchmark: best single strategy picked on train = {SN[bi]} train {st_tr[bi]:.1%} test {st_te[bi]:.1%}")
mi=SN.index("MACHINE vt30"); print(f"benchmark: MACHINE vt30 train {st_tr[mi]:.1%} test {st_te[mi]:.1%}; SPY test {st_te[SN.index('SPY buy&hold')]:.1%}")
rng=np.random.default_rng(7); M_=S.shape[1]
results=[]
def search(kind,n,chunk=50000):
    for _ in range(n//chunk):
        if kind=="switch":   # if rule: A else B
            r=rng.integers(0,M_,chunk); a=rng.integers(0,K,chunk); b=rng.integers(0,K,chunk)
            out=np.where(S[:,r],Rv[:,a],Rv[:,b]); desc=(r,a,b,None,None)
        elif kind=="3way":   # if r1&r2: A elif r3: B else C
            r=rng.integers(0,M_,(3,chunk)); a,b,c=rng.integers(0,K,(3,chunk))
            c1=S[:,r[0]]&S[:,r[1]]; out=np.where(c1,Rv[:,a],np.where(S[:,r[2]],Rv[:,b],Rv[:,c])); desc=(r,a,b,c,None)
        elif kind=="levmachine":  # machine at L1 when rule else L2
            r=rng.integers(0,M_,chunk); Ls=np.array([0,.5,1,1.5,2,2.5]); l1=Ls[rng.integers(0,6,chunk)]; l2=Ls[rng.integers(0,6,chunk)]
            L=np.where(S[:,r],l1,l2); base=Rv[:,mi][:,None]
            out=L*base-(L-1)*(cv[:,None]+np.where(L>1,0.005/12,0)); desc=(r,l1,l2,None,None)
        results.append((kind,cagr(out,tr),cagr(out,te),desc))
search("switch",3_000_000); search("3way",2_000_000); search("levmachine",1_000_000)
tot=sum(len(x[1]) for x in results); print(f"TOTAL systems tested: {tot:,}")
for kind in ["switch","3way","levmachine"]:
    a=np.concatenate([x[1] for x in results if x[0]==kind]); b=np.concatenate([x[2] for x in results if x[0]==kind])
    o=np.argsort(-a)
    print(f"\n[{kind}] {len(a):,} systems. best TEST by hindsight {b.max():.1%}")
    for top in [1,10,100,1000,10000]:
        i=o[:top]; print(f"  top {top:>6} by train: train {a[i].mean():6.1%} -> test {b[i].mean():6.1%}  | beat MACHINE in test: {(b[i]>st_te[mi]).mean():.0%}")
# null: shuffle rule time order (signals carry no info)
perm=rng.permutation(T); S0=S; S=S[perm]; results=[]; search("switch",500_000)
a=np.concatenate([x[1] for x in results]); b=np.concatenate([x[2] for x in results]); o=np.argsort(-a)
print(f"\nNULL (signals scrambled): top100 train {a[o[:100]].mean():.1%} -> test {b[o[:100]].mean():.1%}")
