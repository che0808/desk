import pandas as pd, numpy as np, sys
sp=pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAA10Y",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
print("BAA10Y",sp.index[0].date(),sp.index[-1].date(),"latest",sp.iloc[-1])
core=pd.read_pickle("ext/b14_core.pkl")["liquid 2x only, thin stay 1x"]
sys.path.insert(0,"/home/user/desk/research/scripts")
import os; os.chdir("/home/user/desk/research"); exec(open("scripts/lt_engine.py").read())
os.chdir("/tmp/claude-0/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/scratchpad")
spy=R["SPY"].dropna(); csh=cash
old=pd.read_csv("ext/old/spx.csv",index_col=0,parse_dates=True).iloc[:,0] if os.path.exists("ext/old/spx.csv") else None
def met(r,a,b):
    x=r[a:b].dropna(); e=(1+x).cumprod(); y=len(x)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
def sig(n,k):   # risk-off when spread > its n-day average by more than k (relative); known at close, applied next day
    s=sp.reindex(pd.date_range(sp.index[0],"2026-12-31",freq="B")).ffill()
    return (s>s.rolling(n).mean()*(1+k)).shift(1)
def apply(r,off,cs):
    o=off.reindex(r.index).ffill().fillna(False).astype(bool); ch=o.astype(int).diff().abs().fillna(0)
    return r.where(~o,cs.reindex(r.index).fillna(0))-ch*0.001
rows=[]
for n in [50,100,200]:
    for k in [0.0,0.05,0.10,0.20]:
        f=apply(core,sig(n,k),csh); a=met(f,"2002","2013"); b=met(f,"2014","2026-11")
        offpct=sig(n,k).reindex(core["2002":"2013"].index).fillna(False).astype(bool).mean()
        rows.append((n,k,a[0],a[1],b[0],b[1],offpct))
T=pd.DataFrame(rows,columns=["n","k","tr_cagr","tr_dd","te_cagr","te_dd","off_frac"]); T["tr_ratio"]=T.tr_cagr/T.tr_dd
b0=met(core,"2002","2013"); b1=met(core,"2014","2026-11")
print(f"core no filter: 02-13 {b0[0]:.1%}/DD{b0[1]:.0%}  14-26 {b1[0]:.1%}/DD{b1[1]:.0%}")
print(T.round(3).to_string(index=False))
best=T.sort_values("tr_ratio",ascending=False).iloc[0]; n,k=int(best.n),best.k
print(f"\nPICKED on 2002-13 ratio: n={n} k={k} -> test 14-26 {best.te_cagr:.1%}/DD{best.te_dd:.0%}")
# null: shift the picked signal by random offsets (keeps how often it's off)
s0=sig(n,k); rng=np.random.default_rng(0); nul=[]
for _ in range(200):
    sh=int(rng.integers(250,len(s0)-250)); s1=pd.Series(np.roll(s0.values,sh),index=s0.index)
    f=apply(core,s1,csh); a=met(f,"2002","2026-11"); nul.append(a[0]/a[1])
f=apply(core,s0,csh); real=met(f,"2002","2026-11")
print(f"2002-26 ratio real {real[0]/real[1]:.2f} vs shuffled-timing null median {np.median(nul):.2f}, real beats {np.mean(np.array(nul)<real[0]/real[1]):.0%} of nulls")
# independent era: SPY 1x 1987-2001, and 2x SPY (2*r - cash - fees)
s2x=2*spy-csh-0.0095/252
for nm,r in [("SPY 1x",spy),("SPY 2x",s2x)]:
    for a_,b_ in [("1987","2001"),("2002","2013"),("2014","2026-11")]:
        x=met(r,a_,b_); y=met(apply(r,s0,csh),a_,b_)
        print(f"{nm} {a_}-{b_[:4]}: plain {x[0]:5.1%}/DD{x[1]:3.0%}  credit filter {y[0]:5.1%}/DD{y[1]:3.0%}")
print("\n--- independent era with real S&P 500 index (price only + 3%/yr dividend approx), T-bills from FRED")
g=pd.read_pickle("ext/old/GSPC.pkl"); g=g["close"] if isinstance(g,pd.DataFrame) and "close" in g else (g.iloc[:,0] if isinstance(g,pd.DataFrame) else g)
tb=pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").ffill()/100/252
gr=(g.pct_change()+0.03/252).dropna(); tbc=tb.reindex(gr.index).ffill()
g2=2*gr-tbc-0.0095/252
for nm,r in [("S&P 1x",gr),("S&P 2x",g2)]:
    for a_,b_ in [("1987","1999"),("1987","2001")]:
        x=met(r,a_,b_); y=met(apply(r,s0,tbc),a_,b_)
        print(f"{nm} {a_}-{b_}: plain {x[0]:5.1%}/DD{x[1]:3.0%}  credit filter {y[0]:5.1%}/DD{y[1]:3.0%}")
for n,k in [(50,0.2),(100,0.0),(100,0.1)]:
    s=sig(n,k); y=met(apply(g2,s,tbc),"1987","1999"); x=met(g2,"1987","1999")
    print(f"  S&P 2x 1987-99 filter n={n},k={k}: {y[0]:.1%}/DD{y[1]:.0%} vs plain {x[0]:.1%}/DD{x[1]:.0%}")
