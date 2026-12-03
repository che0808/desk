import pandas as pd, numpy as np, warnings, itertools; warnings.filterwarnings("ignore")
exec(open("pool2.py").read().split("A=machine(M)")[0])
X=machine(M); r=X["machine"]; idx=r.index
bc=Mc.reindex(idx).fillna(0.003).values; sp=spike.reindex(idx).fillna(False).values; rv=r.values
spy=M["SPY buy&hold"].reindex(idx).values
tr=idx<"2014-01-01"; te=~tr
def run(Lfun):
    """Lfun(i, hist_sys_returns, hist_equity) -> leverage multiplier on machine for month i (uses info up to i-1)"""
    out=[]; eq=[1.0]
    for i in range(len(rv)):
        L=0.0 if sp[i] else Lfun(i,np.array(out),np.array(eq))
        x=L*rv[i]-(L-1)*(bc[i]+(0.005/12 if L>1 else 0)) if L>0 else bc[i]
        out.append(x); eq.append(eq[-1]*(1+x))
    return np.array(out)
def met(x,m):
    y=x[m]; c=np.cumprod(1+y); return np.expm1(np.log1p(y).mean()*12),(1-c/np.maximum.accumulate(c)).max()
def rep(nm,x):
    a,da=met(x,tr); b,db=met(x,te); return (nm,a,da,b,db)
rows=[]
for L in [1,1.25,1.5,1.75,2]: rows.append(rep(f"constant {L}x (oil filter)",run(lambda i,h,e,L=L:L)))
base_tr,_=met(run(lambda i,h,e:1.5),tr); base_te,_=met(run(lambda i,h,e:1.5),te)
# 1 equity-curve trend: 1.5x if equity above its N-month MA else lo
for N,lo in itertools.product([3,6,10,12],[0,0.5,1]):
    def f(i,h,e,N=N,lo=lo):
        if len(e)<N+1: return 1.5
        return 1.5 if e[-1]>=e[-N-1:].mean() else lo
    rows.append(rep(f"equity-curve MA{N}: below -> {lo}x",run(f)))
# 2 drawdown control: if system DD from peak > d -> lo
for d,lo in itertools.product([0.1,0.2,0.3],[0.5,1]):
    def f(i,h,e,d=d,lo=lo): return lo if e[-1]/e.max()-1<-d else 1.5
    rows.append(rep(f"drawdown >{d:.0%}: cut to {lo}x",run(f)))
# 3 buy the dip: if DD > d -> hi
for d,hi in itertools.product([0.1,0.2,0.3],[2,2.5]):
    def f(i,h,e,d=d,hi=hi): return hi if e[-1]/e.max()-1<-d else 1.5
    rows.append(rep(f"buy dip: drawdown >{d:.0%} -> {hi}x",run(f)))
# 4 take profit after big month / big 3 months
for k,th,lo in [(1,0.15,1),(1,0.2,1),(3,0.3,1),(3,0.5,1),(1,0.15,0.5)]:
    def f(i,h,e,k=k,th=th,lo=lo):
        if len(e)<k+1: return 1.5
        return lo if e[-1]/e[-k-1]-1>th else 1.5
    rows.append(rep(f"take profit: last {k}m >+{th:.0%} -> {lo}x",run(f)))
# 4b chase strength: after big gains go higher
for k,th,hi in [(3,0.3,2),(6,0.5,2)]:
    def f(i,h,e,k=k,th=th,hi=hi):
        if len(e)<k+1: return 1.5
        return hi if e[-1]/e[-k-1]-1>th else 1.5
    rows.append(rep(f"press winners: last {k}m >+{th:.0%} -> {hi}x",run(f)))
# 5 S&P trend check: SPY below its 10m avg -> lo
spyeq=np.cumprod(1+np.nan_to_num(spy))
for N,lo in itertools.product([6,10],[0.5,1]):
    def f(i,h,e,N=N,lo=lo):
        if i<N+1: return 1.5
        return lo if spyeq[i-1]<spyeq[i-N-1:i].mean() else 1.5
    rows.append(rep(f"S&P below {N}m avg -> {lo}x",run(f)))
# 6 seasonality: Nov-Apr hi / May-Oct lo
for hi,lo in [(2,1),(1.75,1.25)]:
    mo=idx.month.values
    rows.append(rep(f"season: Nov-Apr {hi}x, May-Oct {lo}x",run(lambda i,h,e,hi=hi,lo=lo: hi if mo[i] in (11,12,1,2,3,4) else lo)))
D=pd.DataFrame(rows,columns=["rule","CAGR 02-13","DD 02-13","CAGR 14-26","DD 14-26"])
D["beats 1.5x train"]=D["CAGR 02-13"]>base_tr; D["beats 1.5x test"]=D["CAGR 14-26"]>base_te
pd.set_option("display.width",200)
print(D.sort_values("CAGR 02-13",ascending=False).to_string(index=False,formatters={c:"{:.1%}".format for c in D.columns[1:5]}))
D.to_pickle("ext/maxit.pkl")
