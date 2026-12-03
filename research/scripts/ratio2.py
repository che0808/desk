import pandas as pd, numpy as np, sys
sys.path.insert(0,"scripts"); from lt_engine import cash as cs
rows=pd.read_pickle("ext/ratio_rows.pkl"); Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True)
btc=Y["BTC-USD"].dropna(); br=btc.pct_change(); csb=cs.reindex(btc.index).ffill().fillna(0.0001)
w=sum((btc>btc.rolling(k).mean()).astype(float) for k in (20,50,100))/3
bt=(1+(w.shift(1)*br+(1-w.shift(1))*csb-w.diff().abs()*0.002)).cumprod()
def met(x,a,b):
    x=x[a:b]; c=(1+x).cumprod(); return c.iloc[-1]**(252/len(x))-1,(1-c/c.cummax()).max()
def sleeve(base,wb):
    btb=bt.reindex(base.index,method="ffill").pct_change().fillna(0); a_,b_=1-wb,wb; out=[]
    for t in base["2015":].index:
        a_*=1+base[t]; b_*=1+btb[t]; tot=a_+b_; out.append(tot)
        if (t+pd.offsets.BDay(1)).month!=t.month: a_,b_=tot*(1-wb),tot*wb
    return pd.Series(out,index=base["2015":].index).pct_change().fillna(0)
R=[]
for key,base in rows.items():
    for wb in [0,0.1,0.2,0.3]:
        m=sleeve(base,wb); x=met(m,"2015","2026-11"); y=met(m,"2022","2026-11")
        R.append((key[0],key[1],key[2],wb,x[0],x[1],x[0]/x[1],y[0],y[1]))
D=pd.DataFrame(R,columns=["lev","cap","brk","btc","CAGR15_26","DD","ratio","CAGR22_26","DD22_26"])
ok=D[(D.CAGR15_26>=0.20)&(D.CAGR22_26>=0.20)].sort_values("ratio",ascending=False)
pd.set_option("display.width",200)
print("Best return/drawdown with >=20%/yr in BOTH 2015-26 and 2022-26:")
print(ok.head(15).to_string(index=False,formatters={c:"{:.1%}".format for c in ["CAGR15_26","DD","CAGR22_26","DD22_26"]}|{"btc":"{:.0%}".format,"ratio":"{:.2f}".format}))
best=ok.iloc[0]; m=sleeve(rows[(best.lev,best.cap if pd.notna(best.cap) else None,best.brk)],best.btc)
yr=(1+m).groupby(m.index.year).prod()-1; print("\nBest pick yearly:"," ".join(f"{k%100:02d}:{v:+.0%}" for k,v in yr.items()))
D.to_pickle("ext/ratio2.pkl")
