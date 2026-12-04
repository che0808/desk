import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
G=pd.read_pickle("ext/old/GSPC.pkl"); N=pd.read_pickle("ext/old/IXIC.pkl")
def t(x): return x.mean()/x.std()*np.sqrt(len(x)) if len(x)>3 else np.nan
def rsi2(c):
    d=c.diff(); g=d.clip(lower=0).ewm(alpha=0.5,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=0.5,adjust=False).mean(); return 100-100/(1+g/l)
def posA(c):
    r=rsi2(c); m200=c.rolling(200).mean(); m5=c.rolling(5).mean(); pos=np.zeros(len(c)); inn=False
    for i in range(len(c)):
        if not inn and r.iloc[i]<10 and c.iloc[i]>m200.iloc[i]: inn=True
        elif inn and c.iloc[i]>m5.iloc[i]: inn=False
        pos[i]=inn
    return pd.Series(pos,index=c.index)
def posC(c):
    return pd.Series(((c.index.dayofweek==0)&(c.diff()<0)).astype(float),index=c.index)
def posB(df):
    ibs=(df.close-df.low)/(df.high-df.low); return (ibs<0.2).astype(float).where(df.high>df.low,0)
decades=[("1928","1939"),("1940","1949"),("1950","1959"),("1960","1969"),("1970","1979"),("1980","1989"),("1990","1999")]
c=G.close; r=c.pct_change()
for nm,pos,src,rr in [("A: RSI2 dip (S&P 500)",posA(c),G,r),("C: Monday-down (S&P 500)",posC(c),G,r),("B: close-near-low IBS<0.2 (S&P 500)",posB(G),G,r),("B: close-near-low IBS<0.2 (Nasdaq)",posB(N),N,N.close.pct_change())]:
    print(f"\n{nm}: avg gain per day held vs average day (bp), t-stat of the difference")
    ps=pos.shift(1)>0
    for a,b in decades+[("2000","2026")]:
        x=rr[a:b]; m=ps[a:b]
        if m.sum()<10: continue
        print(f"  {a}-{b}: {m.sum():4d} days held, {x[m].mean()*1e4:+6.1f} vs {x.mean()*1e4:+5.1f}  (t={t(x[m]-x.mean()):+.1f}, wins {(x[m]>0).mean():.0%})")
print("\n=== Core idea: 2x leveraged stock market with a 200-day trend filter, Fama-French total returns since 1926 ===")
FF=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl"); mk=FF["Mkt-RF"]+FF["RF"]; rf=FF["RF"]
lvl=(1+mk).cumprod(); up=(lvl>lvl.rolling(200).mean()).shift(1).fillna(False)
def lev(L): return L*mk-(L-1)*(rf+0.005/252)-0.0095/252*(L>1)
strats={"stock market 1x buy&hold":mk,"2x always":lev(2),"2x when above 200d avg, else T-bills":lev(2).where(up,rf),"1x when above 200d avg, else T-bills":mk.where(up,rf)}
sw=up.astype(int).diff().abs().fillna(0)
for k in ["2x when above 200d avg, else T-bills","1x when above 200d avg, else T-bills"]: strats[k]=strats[k]-sw*0.001
for a,b in [("1927","1949"),("1950","1974"),("1975","1999"),("2000","2026")]:
    print(f" {a}-{b}: "+" | ".join(f"{k.split(',')[0]}: {((1+v[a:b]).prod()**(252/len(v[a:b]))-1):+.1%}/DD{(1-(1+v[a:b]).cumprod()/(1+v[a:b]).cumprod().cummax()).max():.0%}" for k,v in strats.items()))
