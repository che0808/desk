"""Batch 82: a dip-buy rule on bitcoin (RSI(2)<10 while above the 200-day average; exit on a close above the 5-day average),
checked first on 10 other coins it was never tuned on. Edge = average daily return while in a trade minus all days. Usage: python3 b82.py"""
exec(open("b72.py").read().split("FX={}")[0])
coins={"BTC":F["BTC-USD"]["adj"]}
for c in ["ETH","ADA","BCH","EOS","LTC","TRX","XLM","XRP"]:
    coins[c]=pd.read_pickle(f"/home/user/desk/research/ext/intl/b43_{c}-USD.pkl")
def ruleA_any(p): # no 200-day condition
    ent=(rsi2(p)<10).values; ma5=p.rolling(5).mean().values; pv=p.values; pos=np.zeros(len(p)); inp=False
    for i in range(len(p)):
        if inp and pv[i]>ma5[i]: inp=False
        elif not inp and ent[i]: inp=True
        pos[i]=inp
    return pd.Series(pos,index=p.index)
res=[]
for c,p in coins.items():
    p=p.dropna(); p=p[~p.index.duplicated()]; r=p.pct_change()
    for nm,f in [("A: RSI2<10 & >200d",ruleA),("RSI2<10 any trend",ruleA_any)]:
        pos=f(p).shift(1).fillna(0)>0
        for a,b in [("2014","2019"),("2020","2026")]:
            x=r[a:b]; ps=pos[a:b]
            if ps.sum()<15: continue
            res.append((c,nm,a,(x[ps].mean()-x.mean())*1e4,ps.sum(),ps.mean()))
R=pd.DataFrame(res,columns=["coin","rule","from","edge","n","share"])
for nm in R.rule.unique():
    for a in ["2014","2020"]:
        z=R[(R.rule==nm)&(R["from"]==a)]
        print(f"{nm:20s} {a}+: edge >0 in {(z.edge>0).sum()} of {len(z)}, median {z.edge.median():+6.1f} bp  "+" ".join(f"{c}:{e:+.0f}({n})" for c,e,n in zip(z.coin,z.edge,z.n)))
