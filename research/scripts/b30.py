"""Batch 30: (1) how often to re-set the 60/25/15 sleeves; (2) Version A (margin) with the batch-28 BTC safeguard."""
exec(open("b12b.py").read().split('def rep(')[0])
A=pd.read_pickle("ext/b21a.pkl"); core=A["SIMPLE k5 10%/25% (adopted)"].reindex(idx).fillna(0)
def mixr(parts,ws,mode,cost=0.0005):
    vals=list(ws); out=[]; nreb=0; last=None
    for i,t in enumerate(idx):
        vals=[v*(1+p.iloc[i]) for v,p in zip(vals,parts)]; tot=sum(vals); cur=[v/tot for v in vals]
        me_=i+1<len(idx) and idx[i+1].month!=t.month
        do=False
        if mode=="monthly": do=me_
        elif mode=="quarterly": do=me_ and t.month in (3,6,9,12)
        elif mode=="yearly": do=me_ and t.month==12
        elif mode.startswith("band"):
            x=float(mode[4:])/100; do=me_ and max(abs(c-w) for c,w in zip(cur,ws))>x
        elif mode.startswith("dband"):
            x=float(mode[5:])/100; do=max(abs(c-w) for c,w in zip(cur,ws))>x
        if do:
            tr=sum(abs(c-w) for c,w in zip(cur,ws))/2*tot*cost; tot-=tr; vals=[tot*w for w in ws]; nreb+=1
        out.append(tot)
    return pd.Series(out,index=idx).pct_change().fillna(0), nreb/((idx[-1]-idx[0]).days/365.25)
def rep(nm,r,extra=""):
    out=[]
    for a_,b_ in [("2008","2014"),("2015","2020"),("2021","2026-11"),("2008","2026-11")]:
        x=m2(r,a_,b_); out.append(f"{x[0]:5.1%}/DD{x[1]:3.0%}")
    print(f"{nm:34s} 08-14 {out[0]}  15-20 {out[1]}  21-26 {out[2]}  08-26 {out[3]} {extra}",flush=True)
print("=== 1. sleeve re-set rule, no-margin SIMPLE 60/25/15 (0.05% cost on money moved) ===")
for mode in ["monthly","quarterly","yearly","band5","band10","dband5","dband10"]:
    r,f=mixr([core,btc,dip_res],[0.6,0.25,0.15],mode); rep(mode,r,f"  re-sets/yr {f:4.1f}")
print("=== 1b. same, BTC replaced by 'BTC fades: T-bills -20%/yr from 2021' ===")
bf=btc.copy(); m=bf.index>="2021-01-01"; bf[m]=cash[m]-0.20/252
for mode in ["monthly","quarterly","yearly","band5","band10"]:
    r,f=mixr([core,bf,dip_res],[0.6,0.25,0.15],mode); rep(mode,r,f"  re-sets/yr {f:4.1f}")
print("=== 2. Version A (margin core 70 / BTC 30 + trio) with the BTC safeguard ===")
def mixA(c,b,auto,yrs=3):
    vals=[0.7,0.3]; out=[]; eb=(1+b).cumprod(); ec=(1+cash).cumprod(); sw=[]
    for i,t in enumerate(idx):
        vals=[vals[0]*(1+c.iloc[i]),vals[1]*(1+b.iloc[i])]; tot=sum(vals); out.append(tot)
        if i+1<len(idx) and idx[i+1].month!=t.month:
            ws=[0.7,0.3]
            if auto and i>=252*yrs and eb.iloc[i]/eb.iloc[i-252*yrs]<ec.iloc[i]/ec.iloc[i-252*yrs]: ws=[1.0,0.0]
            sw.append(ws[1]==0); vals=[tot*w for w in ws]
    return pd.Series(out,index=idx).pct_change().fillna(0)+tg, np.mean(sw)
scen={"actual BTC":btc}
for k,lbl,y0 in [(0.0,"BTC = T-bills from 2021","2021"),(0.2,"loses 20%/yr from 2021","2021"),(0.4,"loses 40%/yr from 2021","2021"),(0.2,"loses 20%/yr from 2019","2019")]:
    s=btc.copy(); m=s.index>=f"{y0}-01-01"; s[m]=cash[m]-k/252; scen[lbl]=s
for nm,b in scen.items():
    f,_=mixA(cm_,b,False); a,fr=mixA(cm_,b,True)
    F1=m2(f,"2021","2026-11"); A1=m2(a,"2021","2026-11"); F2=m2(f,"2015","2026-11"); A2=m2(a,"2015","2026-11")
    print(f"{nm:26s} 21-26 fixed {F1[0]:5.1%}/DD{F1[1]:3.0%} auto {A1[0]:5.1%}/DD{A1[1]:3.0%} | 15-26 fixed {F2[0]:5.1%}/DD{F2[1]:3.0%} auto {A2[0]:5.1%}/DD{A2[1]:3.0%} | switched {fr:4.0%}",flush=True)
