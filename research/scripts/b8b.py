import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
A=pd.read_pickle("ext/sec/insider_PS.pkl").dropna(subset=["FILING_DATE"])
A=A[(A.val>10000)&(A.FILING_DATE>="2006-01-01")]
F=pd.read_pickle("ext/etf/ohlc.pkl"); spy=F["SPY"]["adj"]
def t(x): return x.mean()/x.std()*np.sqrt(len(x))
print("=== A. market timing: share of issuers with insider BUYING (vs selling), monthly, next-month SPY ===")
d=A.groupby([pd.Grouper(key="FILING_DATE",freq="ME"),"TRANS_CODE"]).ISSUERTRADINGSYMBOL.nunique().unstack().fillna(0)
ratio=d["P"]/(d["P"]+d["S"])
spym=spy.resample("ME").last().pct_change().shift(-1).reindex(ratio.index)
for lab,sig in [("buy ratio level",ratio),("buy ratio vs 12m avg",ratio-ratio.rolling(12).mean())]:
    for x,y in [("2006","2014"),("2015","2026")]:
        s=sig[x:y]; f=spym[x:y]; hi=s>s.quantile(0.67) if x=="2006" else s>sig["2006":"2014"].quantile(0.67)
        print(f"  {lab:22s} {x}-{y}: corr {s.corr(f):+.2f}; next month SPY when high {f[hi].mean():+.2%} vs other {f[~hi].mean():+.2%} (n={hi.sum()})")
print("=== B. stock cluster buys (>=2 insiders buying within 10 days, current S&P 1500 names) ===")
C=pd.read_pickle("ext/dt/close.pkl"); G=pd.read_pickle("ext/dt/group.pkl")
P=A[A.TRANS_CODE=="P"].copy(); P["sym"]=P.ISSUERTRADINGSYMBOL.str.upper().str.strip().str.replace(".","-")
P=P[P.sym.isin(C.columns)]
ev=[]
for s,g in P.groupby("sym"):
    g=g.sort_values("FILING_DATE"); dates=g.FILING_DATE.values; own=g.RPTOWNERCIK.values; last=None
    for i in range(len(g)):
        w=(dates>=dates[i]-np.timedelta64(10,"D"))&(dates<=dates[i])
        if len(set(own[w]))>=2 and (last is None or dates[i]-last>np.timedelta64(60,"D")):
            ev.append((s,pd.Timestamp(dates[i]),g.val.values[w].sum(),"CEO" in " ".join(map(str,g.RPTOWNER_RELATIONSHIP.values[w])).upper() or "OFFICER" in " ".join(map(str,g.RPTOWNER_RELATIONSHIP.values[w])).upper())); last=dates[i]
E=pd.DataFrame(ev,columns=["sym","date","val","officer"]); print("cluster events:",len(E))
idx=C.index
res=[]
for _,e in E.iterrows():
    k=idx.searchsorted(e.date+pd.Timedelta(days=1))   # enter at the close of the next trading day after filing
    if k+60>=len(idx): continue
    px=C[e.sym]; 
    if pd.isna(px.iloc[k]): continue
    row=dict(date=idx[k],grp=G[e.sym],officer=e.officer)
    for H in [20,60]:
        row[f"x{H}"]=(px.iloc[k+H]/px.iloc[k]-1)-(spy.reindex(idx).iloc[k+H]/spy.reindex(idx).iloc[k]-1)
    res.append(row)
R=pd.DataFrame(res).dropna()
# baseline: same universe, random dates -> average excess of all stocks over SPY (shares survivorship bias)
base={H:((C.shift(-H)/C-1).sub(spy.reindex(idx).shift(-H)/spy.reindex(idx)-1,axis=0)) for H in [20,60]}
for H in [20,60]:
    for x,y in [("2006","2014"),("2015","2026")]:
        r=R[(R.date>=x)&(R.date<str(int(y)+1))]; b=base[H][x:y].stack().mean()
        print(f"  hold {H}d {x}-{y}: cluster buys excess vs SPY {r[f'x{H}'].mean():+.2%} (n={len(r)}, median {r[f'x{H}'].median():+.2%}) | all-stock baseline {b:+.2%} | officer-led {r[r.officer][f'x{H}'].mean():+.2%} (n={r.officer.sum()})")
    for grp in ["sp500","sp400","sp600"]:
        r=R[(R.grp==grp)]; print(f"     {grp}: {r[f'x{H}'].mean():+.2%} (n={len(r)})")
