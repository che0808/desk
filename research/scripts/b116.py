"""Batch 116: start-date table for Version C as adopted (55/25/20, 3x legs and dip funds, calendar trades) on the real 2015-26 account,
also for B (60/25/15 + calendar trades) and with BTC fading from 2021. For each month-start: return over the next 1, 3, 5 years (annualised).
Not a candidate; a planning table. Usage (scratchpad): python3 b116.py"""
exec(open("b77.py").read().split("phi=preh(idx)")[0])
phi=preh(idx)&(idx<idx[-1]); fl=(tfi|phi).astype(float)
bf=btc.copy(); bf[idx>="2021"]=cash[idx>="2021"]-0.20/252
def acct(f3,core,w,b):
    ex,u=reserve(f3); fund=F["UPRO" if f3 else "SSO"]["adj"].pct_change().reindex(idx).fillna(0)
    pos=fl*(1-u); res=cash+ex+pos*(fund-cash)-pos.diff().abs().fillna(0)*0.0004
    rr,_=mixr([core,b,res],list(w),"band5"); return rr
E={}
for vn,f3,core,w in [("C 55/25/20",True,cC,(0.55,0.25,0.20)),("B 60/25/15",False,cB,(0.60,0.25,0.15))]:
    for bl,b in [("actual BTC",btc),("BTC fades 2021",bf)]:
        rr=acct(f3,core,w,b)["2015":"2026-11"]; eq=(1+rr).cumprod()
        starts=eq.groupby(eq.index.to_period("M")).head(1).index
        out=[]
        for y in (1,3,5):
            v=[]
            for s in starts:
                end=s+pd.DateOffset(years=y)
                if end>eq.index[-1]: break
                e=eq[:end].iloc[-1]; v.append((e/eq[s])**(1/y)-1)
            v=np.array(v); out.append(v)
            print(f"{vn} {bl:14s} {y}y from each month (n={len(v)}): median {np.median(v):6.1%}  10th pct {np.percentile(v,10):6.1%}  worst {v.min():6.1%}  best {v.max():6.1%}  below 0: {np.mean(v<0):4.0%}  >=20%/yr: {np.mean(v>=0.2):4.0%}",flush=True)
