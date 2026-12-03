exec(open("scripts/drift.py").read().split('s=realistic(); print')[0])
def m2(s): a=met(s,"2002","2013"); b=met(s,"2014","2026-11"); return a[0],a[1],b[0],b[1]
for L_ in [1.0,1.25,1.5]:
    sl=[realistic(lev=L_,reb=[min(n-2,max(261,i+o)) for i in me]) for o in (-15,-10,-5,0)]
    # each sleeve holds 25% of the money; sleeves drift independently (no cross-rebalancing)
    eqs=[(1+x).cumprod() for x in sl]; tot=sum(eqs)/4; s=tot.pct_change().fillna(0)
    x=m2(s); y=(1+s["2014":]).groupby(s["2014":].index.year).prod()-1
    print(f"4 weekly tranches @ {L_}x + oil: 02-13 {x[0]:.1%}/DD{x[1]:.0%}  14-26 {x[2]:.1%}/DD{x[3]:.0%}  | 2026 {y.iloc[-1]:+.0%}")
