exec(open("ideas_sleeve.py").read().split("for nm,core in")[0].replace('comb=rep(','comb=pd.read_pickle("ext/core_new.pkl") if 0 else rep('))
for nm,core in [("old",core_old),("new",comb)]:
    m=mix(core,btc,lambda t,k:0.3)
    a=met(m,"2022","2026-11"); c=met(m,"2015","2026-11")
    yr=(1+m).groupby(m.index.year).prod()-1
    print(nm,f"15-26 {c[0]:.1%}/{c[1]:.0%}  22-26 {a[0]:.1%}/{a[1]:.0%}"," ".join(f"{y}:{v:+.0%}" for y,v in yr.items()))
    a=met(core,"2022","2026-11"); print("   core alone 22-26",f"{a[0]:.1%}/{a[1]:.0%}")
