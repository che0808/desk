exec(open("scripts/crash.py").read().split("def evalcfg")[0])
def tr4(Dm,em,lev):
    eqs=[(1+sim(Dm,em,lev=lev,reb=[min(n-2,max(261,i+o)) for i in me])).cumprod() for o in (-15,-10,-5,0)]
    return (sum(eqs)/4).pct_change().fillna(0)
def worst_single(Dm,em,lev):
    return min(met(sim(Dm,em,lev=lev,reb=[min(n-2,max(261,i+o)) for i in me]),"2002","2026-11")[0] for o in (-10,-6,-2,2,6))
print(f"{'setup':28s} {'2002-26':>8s} {'2002-13':>8s} {'2014-26':>8s} {'maxDD':>6s} {'worst single-date run 02-26':>28s}")
res={}
for nm,Dm,em in [("2x funds",D2,emb2),("3x funds",D,emb)]:
    for L_ in [1.0,1.25,1.5,1.75,2.0,2.5]:
        t=tr4(Dm,em,L_); a=met(t,"2002","2026-11"); b=met(t,"2002","2013"); c=met(t,"2014","2026-11")
        w=worst_single(Dm,em,L_); res[(nm,L_)]=t
        print(f"{nm+' @ '+str(L_)+'x':28s} {a[0]:8.1%} {b[0]:8.1%} {c[0]:8.1%} {a[1]:6.0%} {w:28.1%}",flush=True)
pd.to_pickle(res,"ext/maxcagr.pkl")
