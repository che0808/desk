"""Batch 41: the oil filter (cash when monthly WTI, known with a 2-month lag, is >25% above a year earlier) on 14 international indices.
Fixed rule, no tuning. Same data setup as b40. Null: the same spells shifted to random times (per market, 200 draws)."""
import numpy as np, pandas as pd
exec(open("scripts/b40.py").read().split("rows=[]; pool={}")[0])
o=pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill()
spm=((o/o.shift(12)-1).shift(2)>0.25).shift(1)          # known at month-end t, applies to month t+1
rng=np.random.default_rng(3); rows=[]; P={}
for sym,nm in IDX.items():
    p=yb(sym); r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]; c=rf.reindex(r.index).ffill().fillna(0.0001); r=r+0.025/252
    off=spm.reindex(r.index,method="ffill").fillna(False).astype(bool).values
    x=pd.DataFrame({"r":r,"c":c,"off":off})[:"2026-11"]
    r2=2*x.r-(x.c+0.004/252)-0.0095/252
    sw=pd.Series(x.off.astype(int)).diff().abs().fillna(0).values
    f1=np.where(x.off,x.c,x.r)-sw*0.0005; f2=np.where(x.off,x.c,r2)-sw*0.001
    P[nm]=pd.DataFrame({"bh1":x.r,"oil1":f1,"bh2":r2,"oil2":f2,"c":x.c,"off":x.off},index=x.index)
    a1,b1,a2,b2=met(x.r),met(pd.Series(f1)),met(r2),met(pd.Series(f2))
    nn=[]
    for _ in range(200):
        sh=np.roll(x.off.values,int(rng.integers(500,len(x)-500))); nn.append(met(pd.Series(np.where(sh,x.c,r2)))[0])
    rows.append(dict(market=nm,start=x.index[0].year,out=x.off.mean(),bh1=a1[0],bh1_dd=a1[1],oil1=b1[0],oil1_dd=b1[1],bh2=a2[0],bh2_dd=a2[1],oil2=b2[0],oil2_dd=b2[1],
                     null_beats=np.mean(np.array(nn)<b2[0])))
T=pd.DataFrame(rows).set_index("market"); pd.set_option("display.width",220)
print("=== whole history per market ===")
print(T.to_string(formatters={**{c:"{:+.1%}".format for c in ["bh1","bh1_dd","oil1","oil1_dd","bh2","bh2_dd","oil2","oil2_dd"]},"out":"{:.0%}".format,"null_beats":"{:.0%}".format}))
print(f"\noil filter beats no filter (2x): return in {np.mean(T.oil2>T.bh2):.0%} of markets, drawdown in {np.mean(T.oil2_dd<T.bh2_dd):.0%}; median gain {np.median(T.oil2-T.bh2):+.1%}/yr; beats random timing (median market) {np.median(T.null_beats):.0%}")
print("\n=== by period (2x funds): oil filter minus no filter ===")
for a,b in [("1980","1999"),("2000","2009"),("2010","2026")]:
    g=[];d=[]
    for nm,x in P.items():
        x=x[a:b]
        if len(x)<252*5: continue
        g.append(met(x.oil2)[0]-met(x.bh2)[0]); d.append(met(x.oil2)[1]-met(x.bh2)[1])
    print(f"{a}-{b}: {len(g):2d} markets, filter adds return in {np.mean(np.array(g)>0):.0%}, median {np.median(g):+.1%}/yr; median drawdown change {np.median(d):+.0%}")
