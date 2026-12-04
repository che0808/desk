exec(open("mr_lib.py").read())
exec(open("dt_overlay.py").read().split("rep(\"chosen")[0].replace("Cl=pd.read_pickle","Cl0=pd.read_pickle"))
sel=pd.read_pickle("ext/mr_sel.pkl")
TBF={1999:4.7,2000:5.8,2001:3.4,2002:1.6,2003:1.0,2004:1.4,2005:3.2,2006:4.8,2007:4.4,2008:1.4,2009:0.15,2010:0.14,2011:0.05,2012:0.09,2013:0.06,**TB}
cf=pd.Series([TBF.get(d.year,3.7)/100/252 for d in F["SPY"].index],index=F["SPY"].index)
cache={}
def total(mode,w,cap,cost=0.0004,spread=0.005):
    """Total return of a dip-basket account: cash on idle money, margin at T-bill+0.5% above 1x."""
    key=(mode,w,cap,cost)
    if key in cache: return cache[key]
    parts=[];expos=[]
    for a,s in zip(sel.asset,sel.sig):
        d=F[a]; p,S=signals(a); pos=S[s]; adjf=(d["adj"]/d["close"]).reindex(p.index); o=d["open"].reindex(p.index)*adjf
        g=pos.shift(1)*p.pct_change() if mode=="close" else pos.shift(1)*(o.shift(-1)/o-1)
        parts.append((g-pos.diff().abs()*cost/2).rename(a+s)); expos.append(pos.shift(1).rename(a+s))
    P=pd.concat(parts,axis=1).fillna(0)*w; E=pd.concat(expos,axis=1).fillna(0)*w
    ex=E.sum(axis=1); sc=np.minimum(1,cap/ex.replace(0,np.nan)).fillna(1); ex=ex*sc
    c=cf.reindex(P.index).ffill()
    r=P.sum(axis=1)*sc+(1-ex).clip(lower=0)*c-(ex-1).clip(lower=0)*(c+spread/252)
    cache[key]=(r,ex); return r,ex
def m2(r,a,b):
    x=r[a:b]; y=len(x)/252; e=(1+x).cumprod(); return (1+x).prod()**(1/y)-1,(1-e/e.cummax()).max()
print("=== Dip basket as its own account ===")
for mode in ["close","next_open"]:
    for w,cap in [(0.25,1.0),(0.25,1.5),(0.5,1.5),(0.5,2.0)]:
        r,ex=total(mode,w,cap); s=[m2(r,a,b) for a,b in [("2000","2012"),("2013","2026-11"),("2021","2026-11")]]
        print(f"{mode:9s} w={w} cap={cap}: 2000-12 {s[0][0]:5.1%}/DD{s[0][1]:3.0%}  2013-26 {s[1][0]:5.1%}/DD{s[1][1]:3.0%}  2021-26 {s[2][0]:5.1%}/DD{s[2][1]:3.0%}  avg expo {ex['2013':].mean():.2f}x max {ex.max():.1f}x",flush=True)
print("=== Split account: chosen system (70 core/30 BTC) + dip basket, rebalanced monthly (next_open version, conservative) ===")
for cap in [1.0,1.5]:
    db,_=total("next_open",0.25 if cap==1.0 else 0.5,cap); db=db.reindex(idx).fillna(0)
    for f in [0.0,0.3,0.5,0.7,1.0]:
        rep(f"{1-f:.0%} chosen + {f:.0%} dip basket(cap {cap})",mix(base,db,f) if 0<f<1 else (db if f==1 else base))
