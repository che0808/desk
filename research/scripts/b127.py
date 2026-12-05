"""Batch 127: BTC safeguard lookback (2 / 3 / 4 years, or none) in Version C 55/25/20 (safeguard on -> 80/0/20), real 2015-26 account,
under actual BTC and BTC-fade scenarios. Pre-registered: switch window only if it beats 3y by >=0.5 pt in EVERY scenario with no worse drawdown."""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
ex,u=reserve(True); fund=F["UPRO"]["adj"].pct_change().reindex(idx).fillna(0)
pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
def mixS(c,b,r,yrs,cost=0.0005):
    W0=[0.55,0.25,0.20]; W1=[0.80,0.0,0.20]; ws=W0; vals=list(ws); out=[]; eb=(1+b).cumprod(); ec=(1+cash).cumprod(); off=0; n=0
    for i,t in enumerate(idx):
        vals=[v*(1+p.iloc[i]) for v,p in zip(vals,[c,b,r])]; tot=sum(vals); cur=[v/tot for v in vals]
        if i+1<len(idx) and idx[i+1].month!=t.month:
            k=int(252*yrs); new=W0
            if yrs and i>=k and eb.iloc[i]/eb.iloc[i-k]<ec.iloc[i]/ec.iloc[i-k]: new=W1
            n+=1; off+=new is W1
            if new is not ws or max(abs(a-w) for a,w in zip(cur,new))>0.05:
                tot-=sum(abs(a-w) for a,w in zip(cur,new))/2*tot*cost; vals=[tot*w for w in new]; ws=new
        out.append(tot)
    return pd.Series(out,index=idx).pct_change().fillna(0), off/n
scen={"actual BTC":btc}
for k,lbl,y0 in [(0.0,"BTC=T-bills from 2021","2021"),(0.2,"-20%/yr from 2021","2021"),(0.4,"-40%/yr from 2021","2021"),(0.2,"-20%/yr from 2019","2019"),(0.2,"-20%/yr from 2023","2023")]:
    s=btc.copy(); m=s.index>=f"{y0}-01-01"; s[m]=cash[m]-k/252; scen[lbl]=s
for nm,b in scen.items():
    for yrs in [0,2,3,4]:
        rr,fr=mixS(cC,b,res,yrs); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{nm:24s} window {('none' if not yrs else f'{yrs}y'):5s} 2021-26 {y[0]:6.2%}/DD{y[1]:4.1%}  2015-26 {z[0]:6.2%}/DD{z[1]:4.1%}  BTC off {fr:4.0%} of months",flush=True)
