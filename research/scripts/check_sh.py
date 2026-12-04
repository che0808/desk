import sys; sys.path.insert(0,"scripts")
exec(open("scripts/lt_engine.py").read())
from stream_holdings import holdings
L=pd.read_csv("data/strategy_library.csv",index_col=0,parse_dates=True)
T=pd.read_csv("data/lt_returns.csv",index_col=0,parse_dates=True)
for c in ["SPY2x + 200d trend","SPY3x + 200d trend","QQQ2x + 200d trend","QQQ3x + 200d trend"]: L[c]=T[c]
print("library ends",L.index[-1].date(),"prices end",C.index[-1].date())
R2=R.copy(); R2["QQQ2x"]=lev("QQQ",2)
lev2={"SPY2x + 200d trend":2,"SPY3x + 200d trend":3,"QQQ2x + 200d trend":2,"QQQ3x + 200d trend":3,"SPY3x + 10-month trend (monthly check)":3,"QQQ3x + 10-month trend (monthly check)":3}
days=[d for d in L.index[-251:]]
agree={}; 
for i in range(1,len(days)):
    t0,t1=days[i-1],days[i]
    H,_,_=holdings(C.loc[:t0])
    for s,h in H.items():
        if s not in L or s=="HFEA 55/45 UPRO/TMF (sim, quarterly)": continue
        if s in lev2: pred=sum(f*(lev(tk,lev2[s])[t1]) for tk,f in h.items()) + (1-sum(h.values()))*cash[t1]
        else: pred=sum(f*R2[tk][t1] for tk,f in h.items())+(1-sum(h.values()))*cash[t1]
        act=L[s][t1]
        if pd.isna(act): continue
        agree.setdefault(s,[]).append(abs(pred-act)<0.0008)
for s,v in agree.items(): print(f"{s:45s} {np.mean(v):5.0%} of {len(v)} days match")
print("--- mismatches")
for s in ["SPY RSI2 dip-buy (Connors)","SPY turn-of-month only","QQQ 1x + 200d trend"]:
    for i in range(1,len(days)):
        t0,t1=days[i-1],days[i]; h=holdings(C.loc[:t0])[0][s]
        pred=sum(f*R2[tk][t1] for tk,f in h.items())+(1-sum(h.values()))*cash[t1]
        if abs(pred-L[s][t1])>=0.0008: print(s[:20],t1.date(),h,f"pred {pred:+.4f} act {L[s][t1]:+.4f} spy {R['SPY'][t1]:+.4f}")
