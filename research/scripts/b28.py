exec(open("b12b.py").read().split('def rep(')[0])
A=pd.read_pickle("ext/b21a.pkl"); core=A["SIMPLE k5 10%/25% (adopted)"].reindex(idx).fillna(0)
def mix_dyn(c,b,d,auto,yrs=3,margin=0.0):
    vals=[0.6,0.25,0.15]; out=[]; eb=(1+b).cumprod(); ec=(1+cash).cumprod(); on_hist=[]; ws=[0.6,0.25,0.15]
    for i,t in enumerate(idx):
        vals=[vals[0]*(1+c.iloc[i]),vals[1]*(1+b.iloc[i]),vals[2]*(1+d.iloc[i])]; tot=sum(vals); out.append(tot)
        if i+1<len(idx) and idx[i+1].month!=t.month:
            ws=[0.6,0.25,0.15]
            if auto and i>=252*yrs:
                rb=eb.iloc[i]/eb.iloc[i-252*yrs]; rc=ec.iloc[i]/ec.iloc[i-252*yrs]
                if rb<rc*(1+margin): ws=[0.85,0.0,0.15]
            on_hist.append(ws[1]==0); vals=[tot*w for w in ws]
    return pd.Series(out,index=idx).pct_change().fillna(0), np.mean(on_hist)
scen={"actual BTC sleeve":btc}
for k,lbl in [(0.0,"BTC sleeve = T-bills from 2021"),(0.20,"BTC sleeve loses 20%/yr vs T-bills from 2021"),(0.40,"loses 40%/yr from 2021")]:
    s=btc.copy(); m=s.index>="2021-01-01"; s[m]=cash[m]-k/252; scen[lbl]=s
s=btc.copy(); m=s.index>="2019-01-01"; s[m]=cash[m]-0.20/252; scen["loses 20%/yr from 2019"]=s
print(f"{'scenario':46s}{'fixed 60/25/15: 21-26':>24s}{'auto-switch: 21-26':>24s}{'2015-26 fixed':>16s}{'2015-26 auto':>15s}  months switched")
for nm,b in scen.items():
    f,_=mix_dyn(core,b,dip_res,False); a,frac=mix_dyn(core,b,dip_res,True)
    F1=m2(f,"2021","2026-11"); A1=m2(a,"2021","2026-11"); F2=m2(f,"2015","2026-11"); A2=m2(a,"2015","2026-11")
    print(f"{nm:46s}{F1[0]:15.1%}/DD{F1[1]:3.0%}{A1[0]:17.1%}/DD{A1[1]:3.0%}{F2[0]:12.1%}{A2[0]:14.1%}   {frac:5.0%}")
