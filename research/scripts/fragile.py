exec(open("scripts/drift.py").read().split('s=realistic(); print')[0])
def m2(s): a=met(s,"2002","2013"); b=met(s,"2014","2026-11"); return a[0],a[1],b[0],b[1]
s=realistic(reb=[min(n-2,max(261,i-10)) for i in me]); c=(1+s["2014":]).cumprod()
dead=c[c<=0.001]; print("offset -10 wipeout date:", dead.index[0].date() if len(dead) else "none", "| worst days:", s["2014":].nsmallest(4).round(2).to_dict())
print("\nRobustness across ALL rebalance days (offsets -10..+10), median / worst of 2014-26 CAGR and DD:")
for nm,kw in [("1.5x + oil (current)",{}),("1.0x + oil",{"lev":1.0}),("1.0x + oil, total leverage cap 2x",{"lev":1.0,"maxlev":2.0}),
              ("1.0x + oil, vol target 20%",{"lev":1.0,"vt":0.20}),("0.75x + oil",{"lev":0.75})]:
    R=[m2(realistic(reb=[min(n-2,max(261,i+o)) for i in me],**kw)) for o in range(-10,11,2)]
    R=np.array(R); print(f"  {nm:36s} 02-13 median {np.median(R[:,0]):5.1%} worst {R[:,0].min():6.1%} | 14-26 median {np.median(R[:,2]):5.1%} worst {R[:,2].min():7.1%} | DD median {np.median(R[:,3]):.0%} worst {R[:,3].max():.0%}")
