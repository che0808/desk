import json, glob, os, datetime as dt, numpy as np
fK=lambda p:0.07*p*(1-p)
FEES={"app (your tier, 0.11)":lambda p:0.11*p*(1-p),"API bot (0.0695, 70% rebate)":lambda p:0.0695*0.3*p*(1-p)}
mk={}
for m in json.load(open("/home/user/btc-model/data/markets.json")):
    en=int(dt.datetime.fromisoformat(m["close_time"].replace("Z","+00:00")).timestamp()); mk[en-900]=m
agree=dis=0; rows=[]; spreads=[]
for f in glob.glob("pmus/*.json"):
    d=json.load(open(f)); st=int(os.path.basename(f)[:-5]); m=mk.get(st)
    if not d["hist"] or m is None or m.get("result") not in ("yes","no") or d["settle"] is None: continue
    fk=f"/home/user/btc-model/data/candles/{m['ticker']}.json"
    if not os.path.exists(fk): continue
    kup=m["result"]=="yes"; pup=float(d["settle"])>0.5
    agree+=kup==pup; dis+=kup!=pup
    cd={int(r[0]):r for r in json.load(open(fk)) if r[2] is not None and r[6] is not None}
    H={int(h["timestamp"])//60*60:h for h in d["hist"]}
    for t,h in H.items():
        # Kalshi candle stamped at minute end: match the Polymarket point to the candle covering it
        r=cd.get(t+60) or cd.get(t)
        if r is None or not (st+60<=t<=st+900-90): continue
        pl,ps=float(h["longPrice"]),float(h["shortPrice"]); kb,ka=r[2],r[6]
        spreads.append(abs(pl-ka))
        rows.append((st,t,ka,1-kb,pl,ps,kup,pup))
print(f"Windows with both: {agree+dis}. Same winner on Kalshi and Polymarket US: {agree/(agree+dis):.2%} ({dis} disagreements)")
R=rows; print(f"{len(R)} matched minutes. Typical gap between Kalshi Up and Polymarket US Up price: {100*np.median(spreads):.1f}c (90th pct {100*np.quantile(spreads,0.9):.1f}c)")
for fname,fP in FEES.items():
    print(f"\nPolymarket US fees: {fname}")
    for th in (1.0,0.99,0.98,0.96,0.94):
        best={}
        for st,t,kUp,kDn,pUp,pDn,kup,pup in R:
            for kp,pp,kwin,pwin in ((kUp,pDn,kup,not pup),(kDn,pUp,not kup,pup)):
                if not (0.03<kp<0.97 and 0.03<pp<0.97): continue
                cost=kp+fK(kp)+pp+fP(pp)
                if cost<th and st not in best: best[st]=(cost,float(kwin)+float(pwin)-cost,st)
        v=np.array([b[1] for b in best.values()])
        if len(v): 
            mo={}
            for c_,pl_,s_ in best.values(): mo.setdefault(dt.datetime.utcfromtimestamp(s_).strftime("%b"),[]).append(pl_)
            print(f"  pair cost < {th:.2f}: {len(v)} windows ({len(v)/60:.1f}/day), profit {100*v.mean():+.2f}c per pair, lost money {np.mean(v<0):.1%} | "+" ".join(f"{k} {100*np.mean(x):+.1f}c" for k,x in sorted(mo.items())))
        else: print(f"  pair cost < {th:.2f}: none")
