exec(open("mr_alloc.py").read().split('print("=== Dip basket')[0])
r,ex=total("close",0.25,1.0)
exec(open("mr_robust.py").read().split("def yrs")[0].split("sel=pd.read_pickle")[1].join(["sel=pd.read_pickle",""]) if False else "")
# recompute robust-style
parts=[]
for a,s in zip(sel.asset,sel.sig):
    p,S=signals(a); pos=S[s]; g=pos.shift(1)*p.pct_change(); parts.append((g-pos.diff().abs()*0.0004/2).rename(a+s)*0.25)
P=pd.concat(parts,axis=1); print("index dtype/len",P.index.dtype,len(P), "dup dates",P.index.duplicated().sum())
print(P.index[:3], P.index[-3:])
Pf=P.fillna(0); expo=(Pf!=0).sum(axis=1)*0.25; sc=np.minimum(1,1.0/expo.replace(0,np.nan)).fillna(1); rb=Pf.sum(axis=1)*sc
for y in [2013,2020,2024]:
    print(y,"robust-style",((1+rb[str(y)]).prod()-1).round(3),"alloc-style",((1+r[str(y)]).prod()-1).round(3))
# contributions: which combos drive it
tot=(Pf.sum()*1).sort_values(); print(tot.tail(5).round(2)); print(tot.head(5).round(2))
# check counts of nonzero days in 2013 per combo
print("max single day robust",rb.max(),rb.idxmax(),"alloc",r.max(),r.idxmax())
E=pd.concat([S_[1].shift(1).rename(a+s) for a,s,S_ in [(a,s,(None,signals(a)[1][s])) for a,s in zip(sel.asset,sel.sig)]],axis=1).fillna(0)*0.25
d=pd.Timestamp("2013-06-20")
print("alloc expo",E.loc[d].sum(),"robust expo",expo.loc[d])
print("sum of returns that day robust",Pf.loc[d].sum(),"r alloc",r.loc[d],"ex alloc", ex.loc[d])
print((E.loc["2013"].sum(axis=1)-expo.loc["2013"]).describe())
