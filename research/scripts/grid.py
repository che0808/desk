exec(open("scripts/drift.py").read().split('s=realistic(); print')[0])
import itertools
def m2(s): a=met(s,"2002","2013"); b=met(s,"2014","2026-11"); return a[0],a[1],b[0],b[1]
B=m2(realistic()); print(f"BASE k5 lb63 ew.5: 02-13 {B[0]:.1%}/{B[1]:.0%} 14-26 {B[2]:.1%}/{B[3]:.0%}")
print("\n[1] REBALANCE DAY (month-end + offset trading days)")
for off in [-10,-5,-2,0,2,5,10]:
    rd=[min(n-2,max(261,i+off)) for i in me]; x=m2(realistic(reb=rd)); print(f"  offset {off:+3d}: 02-13 {x[0]:.1%}/{x[1]:.0%}  14-26 {x[2]:.1%}/{x[3]:.0%}")
print("\n[2] TOP-K / LOOKBACK / EW SHARE grid (select on 02-13)")
rows=[]
for k,lb,ew in itertools.product([3,5,8],[21,63,126,252],[0.3,0.5,0.7]):
    x=m2(realistic(k=k,lb=lb,ew=ew)); rows.append((k,lb,ew)+x)
G=pd.DataFrame(rows,columns=["k","lb","ew","tr","ddtr","te","ddte"]).sort_values("tr",ascending=False)
print(G.head(8).to_string(index=False,float_format="{:.3f}".format))
print(f"  top-3 by train -> test avg {G.te.head(3).mean():.1%} vs base {B[2]:.1%}; grid median test {G.te.median():.1%}; corr(train,test) {G.tr.corr(G.te):.2f}")
print("\n[3] DROP STRATEGIES (leave-one-out; choose on 02-13)")
lo=[]
for c in D.columns:
    x=m2(realistic(drop=(c,))); lo.append((c,x[0]-B[0],x[2]-B[2]))
LO=pd.DataFrame(lo,columns=["dropped","d_train","d_test"]).sort_values("d_train",ascending=False)
print(LO.head(8).to_string(index=False,float_format="{:+.3f}".format))
harm=tuple(LO[LO.d_train>0.005].dropped)
x=m2(realistic(drop=harm)); print(f"  drop all {len(harm)} that helped in train: 02-13 {x[0]:.1%}/{x[1]:.0%} 14-26 {x[2]:.1%}/{x[3]:.0%} (base test {B[2]:.1%})")
print(f"  leave-one-out corr(train effect, test effect): {LO.d_train.corr(LO.d_test):.2f}")
G.to_pickle("ext/grid.pkl"); LO.to_pickle("ext/loo.pkl")
