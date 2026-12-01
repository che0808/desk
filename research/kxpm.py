import json, glob, datetime as dt, numpy as np, os
feeK=lambda p:0.07*p*(1-p); feeP=0.003
mk=json.load(open("/home/user/btc-model/data/markets.json"))
iso=lambda s:int(dt.datetime.fromisoformat(s.replace("Z","+00:00")).timestamp())
agree=dis=0; opp=[]; opp_d=[]
for m in mk:
    en=iso(m["close_time"]); st=en-900; fk=f"/home/user/btc-model/data/candles/{m['ticker']}.json"; fp=f"/home/user/pm-btc/markets/15m_{st}.json"
    if not (os.path.exists(fk) and os.path.exists(fp)) or m.get("result") not in ("yes","no"): continue
    p=json.load(open(fp))
    if p.get("missing") or "1" not in p["prices"]: continue
    kup=m["result"]=="yes"; pup=p["prices"][p["outcomes"].index("Up")]=="1"
    agree+=kup==pup; dis+=kup!=pup
    tr=sorted(p["trades"]); ts=np.array([x[0] for x in tr]) if tr else np.array([])
    def pm_buy(side,a,b):
        i=np.searchsorted(ts,a); j=np.searchsorted(ts,b,"right"); v=[x[3] for x in tr[i:j] if x[1]==side and x[2]=="BUY"]; return max(v) if v else None
    cd={int(r[0]):r for r in json.load(open(fk)) if r[2] is not None and r[6] is not None}
    used=False
    for t in sorted(cd):
        if not (st+60<=t<=en-90) or used: continue
        bid,ask=cd[t][2],cd[t][6]
        for name,kprice,pmside,kwin in (("Kalshi Up + Poly Down",ask,"Down",kup),("Kalshi Down + Poly Up",1-bid,"Up",not kup)):
            pp=pm_buy(pmside,t-15,t)
            if pp is None or not (0.03<kprice<0.97): continue
            cost=kprice+feeK(kprice)+pp*(1+feeP)
            if cost<0.98:
                pwin=(not pup) if pmside=="Down" else pup
                payoff=float(kwin)+float(pwin)
                # can you still get it 20s later?
                k2=cd.get(t+60); pp2=pm_buy(pmside,t+20,t+26)
                late=None
                if k2 is not None and pp2 is not None:
                    kp2=k2[6] if name.startswith("Kalshi Up") else 1-k2[2]
                    c2=kp2+feeK(kp2)+pp2*(1+feeP); late=(payoff-c2) if c2<1 else 0.0
                opp.append((st,name,cost,payoff-cost,late)); used=True; break
print(f"Same 15-min windows: {agree+dis}. Kalshi and Polymarket agreed on the winner {agree/(agree+dis):.2%} of the time ({dis} disagreements)")
a=np.array([(o[2],o[3]) for o in opp])
print(f"Windows where buying both sides cost under 98c (first chance per window): {len(opp)} ({len(opp)/88:.1f}/day)")
if len(opp):
    print(f"  average cost {a[:,0].mean():.3f}; realized profit per pair {100*a[:,1].mean():+.2f}c; lost money {np.mean(a[:,1]<0):.1%} of the time")
    for th in (0.98,0.96,0.94,0.90):
        s=a[:,0]<th
        if s.sum(): print(f"  cost < {th:.2f}: {s.sum()} windows, profit {100*a[s,1].mean():+.2f}c per pair, losses {np.mean(a[s,1]<0):.1%}")
    late=[o[4] for o in opp if o[4] is not None]
    print(f"  still available 20s later: {sum(1 for x in late if x>0)} of {len(late)} checked; avg profit if you then take it {100*np.mean(late):+.2f}c")
print("\nBy month (cost<0.98):")
mo={}
for o in opp: mo.setdefault(dt.datetime.utcfromtimestamp(o[0]).strftime("%Y-%m"),[]).append(o[3])
for k in sorted(mo): v=np.array(mo[k]); print(f"  {k}: {len(v)} windows, {100*v.mean():+.2f}c per pair, losses {np.mean(v<0):.1%}")
print("By direction:")
for nm in ("Kalshi Up + Poly Down","Kalshi Down + Poly Up"):
    v=np.array([o[3] for o in opp if o[1]==nm]); print(f"  {nm}: {len(v)}, {100*v.mean():+.2f}c")
