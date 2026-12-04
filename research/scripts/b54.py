"""Batch 54: is Version C's 3x trend leg US-specific? 200-day trend with 1x/2x/3x funds on 14 international indices (b40 data),
full history and 1990-2009 / 2010-26. Same costs as b40 (3x fund: 3r - 2(T-bill+0.4%) - 0.95% fee). Run from research/: python3 scripts/b54.py"""
import numpy as np, pandas as pd
IDX={"N225":"Japan","FTSE":"UK","GDAXI":"Germany","HSI":"Hong Kong","GSPTSE":"Canada","FCHI":"France","SSMI":"Switzerland",
     "AEX":"Netherlands","STOXX50E":"Euro Stoxx 50","AXJO":"Australia","KS11":"Korea","TWII":"Taiwan","BVSP":"Brazil","MXX":"Mexico"}
rf=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")["RF"]
def met(r):
    e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
rows=[]
for sym,nm in IDX.items():
    p=pd.read_pickle(f"ext/intl/{sym}.pkl")[:"2026-11"]
    r=p.pct_change().dropna(); r=r[(r.abs()<0.25)]; c=rf.reindex(r.index).ffill().fillna(0.0001); r=r+0.025/252
    on=(p>p.rolling(200).mean()).reindex(r.index).shift(1).fillna(False).astype(bool)
    T={}
    for L in (1,2,3):
        rl=L*r-(L-1)*(c+0.004/252)-(0.0095/252 if L>1 else 0)
        T[L]=(pd.Series(np.where(on,rl,c),index=r.index)-on.astype(int).diff().abs().fillna(0)*0.001).iloc[252:]
    row={"market":nm,"from":T[1].index[0].year}
    for per,(a,b) in {"all":(None,None),"90-09":("1990","2009"),"10-26":("2010","2026")}.items():
        for L in (1,2,3):
            x=T[L][a:b] if a else T[L]
            if len(x)<500: row[f"{per} {L}x"]=np.nan; continue
            m=met(x); row[f"{per} {L}x"]=m[0]; row[f"{per} {L}x dd"]=m[1]
    rows.append(row)
D=pd.DataFrame(rows).set_index("market")
pd.set_option("display.width",250)
show=D[[c for c in D.columns if not c.endswith("dd")]].copy()
print(show.map(lambda v: f"{v:+.1%}" if isinstance(v,float) and not np.isnan(v) else v).to_string())
for per in ["all","90-09","10-26"]:
    ok=D[[f"{per} 2x",f"{per} 3x"]].dropna()
    print(f"{per}: 3x beat 2x in {(ok[f'{per} 3x']>ok[f'{per} 2x']).sum()}/{len(ok)} markets; median 1x {D[f'{per} 1x'].median():+.1%} 2x {D[f'{per} 2x'].median():+.1%} 3x {D[f'{per} 3x'].median():+.1%}; median max DD 2x {D[f'{per} 2x dd'].median():.0%} 3x {D[f'{per} 3x dd'].median():.0%}")
