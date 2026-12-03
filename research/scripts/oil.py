import numpy as np, pandas as pd
exec(open("mega3.py").read().split("# exhaustive")[0].replace("for L in [1,1.5,2,2.5]","for L in []"))
print("Oil 12m-change rule on the machine, all thresholds (on lev / off lev):")
v=Fe["DCOILWTICO|chg12"].values
for q in [.5,.65,.8]:
    th=np.quantile(v[tr],q); on=v<th
    for l1,l2 in [(1,0),(1,.5),(1.5,0.5),(2,0.5),(2.5,0)]:
        rep(f"  oil 12m chg < q{q} ({th:+.0%}): {l1}x / {l2}x",*levsys(on,l1,l2))
# 75-year check on the plain market with monthly oil (WTISPLC since 1946)
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mk=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rf=(1+F["RF"]).resample("ME").prod()-1
o=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last()
ch=np.log(o).diff(12).shift(2).reindex(mk.index)   # 2-month publication lag; signal for next month
def st(r):
    r=r.dropna(); c=(1+r).cumprod(); return f"{(1+r).prod()**(12/len(r))-1:.1%} DD {(1-c/c.cummax()).max():.0%}"
print("\nOil-shock rule on the whole US market, 1950-2001 (years the search never saw):")
for th in [0.1,0.2,0.3,0.5]:
    on=(ch.shift(1)<th)
    r=pd.Series(np.where(on,mk,rf),index=mk.index)["1950":"2001"]
    print(f"  out when oil up >{th:.0%} in 12m: {st(r)}  invested {on['1950':'2001'].mean():.0%}   | buy&hold {st(mk['1950':'2001'])}")
