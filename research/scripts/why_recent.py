exec(open("b12b.py").read().split('def rep(')[0])
R13=pd.read_pickle("ext/b13_core.pkl"); c2=R13[("all 1x streams -> 2x funds",2.0)].reindex(idx).fillna(0)
qqq=F["QQQ"]["adj"].pct_change().reindex(idx).fillna(0)
mixr=mix3([c2,btc,dip_res],[0.6,0.25,0.15])
# contribution: run mix with BTC sleeve replaced by cash
mix_nobtc=mix3([c2,cash,dip_res],[0.6,0.25,0.15])
def cg(r,a,b):
    x=r[a:b]; x=x[x.index>=x.index[0]]; n=len(x)/252; return (1+x).prod()**(1/n)-1
print("idx",idx[0].date(),idx[-1].date())
eras=[(a,b) for a,b in [("2002","2008"),("2009","2014"),("2015","2017"),("2018","2020"),("2021","2023"),("2024","2026-11")] if len(spy[a:b])>0]
S={"SPY":spy,"QQQ":qqq,"T-bills":cash,"Core (2x funds, no margin)":c2,"BTC trend sleeve":btc,"Dip reserve":dip_res,"Mix 60/25/15":mixr,"Mix with BTC->cash":mix_nobtc}
print(f"{'':30s}"+"".join(f"{a[:4]}-{b[2:4]:>3s}  " for a,b in eras))
for k,r in S.items():
    print(f"{k:30s}"+"".join(f"{cg(r,a,b):8.1%}  " if r[a:b].abs().sum()>0 else "     n/a  " for a,b in eras))
print("\nCore minus SPY:", "".join(f"{cg(c2,a,b)-cg(spy,a,b):+7.1%}" for a,b in eras))
print("BTC first nonzero:", btc[btc!=0].index[0].date())
