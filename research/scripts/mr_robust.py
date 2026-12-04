exec(open("mr_lib.py").read())
sel=pd.read_pickle("ext/mr_sel.pkl")
def basket(mode="close",cost=0.0004,w=0.25,cap=1.0):
    parts=[]
    for a,s in zip(sel.asset,sel.sig):
        d=F[a]; p,S=signals(a); pos=S[s]
        adjf=(d["adj"]/d["close"]).reindex(p.index)
        o=d["open"].reindex(p.index)*adjf
        r=p.pct_change()
        if mode=="close": g=pos.shift(1)*r
        elif mode=="next_open":   # signal at close t, buy at open t+1, exit at open after exit signal
            ro=o.pct_change()  # open-to-open return
            g=pos.shift(2)*ro.shift(-0)  # position decided at close t-1 earns open t -> open t+1... aligned below
            g=pos.shift(1)*(o.shift(-1)/o-1)  # entered open t (after signal close t-1), held to open t+1
        elif mode=="delay1": g=pos.shift(2)*r
        parts.append((g-pos.diff().abs()*cost/2).rename(a+s)*w)
    P=pd.concat(parts,axis=1).fillna(0); expo=(P!=0).sum(axis=1)*w
    scale=np.minimum(1,cap/expo.replace(0,np.nan)).fillna(1)
    return P.sum(axis=1)*scale
def yrs(x): return (1+x).groupby(x.index.year).prod()-1
B={}
for nm,kw in [("at close, 4bp",{}),("at close, 10bp",{"cost":0.001}),("next-day OPEN entry/exit, 4bp",{"mode":"next_open"}),("1-day delay, 4bp",{"mode":"delay1"})]:
    B[nm]=basket(**kw)
Y=pd.DataFrame({k:yrs(v["2000":"2026"]) for k,v in B.items()})
spy=F["SPY"]["adj"].pct_change(); Y["SPY"]=yrs(spy["2000":"2026"])
print("Basket standalone GROSS of cash (no financing) by year:\n",(Y*100).round(1).to_string())
