exec(open("mr_overlay2.py").read().split('rep("chosen (no add-on)"')[0])
def ibs_pos(a,th,trend=False):
    d=F[a]; p=d["adj"]; ibs=((d["close"]-d["low"])/(d["high"]-d["low"])).where(d["high"]>d["low"])
    m=ibs<th
    if trend: m&=p>p.rolling(200).mean()
    return p,m.astype(float)
def ov1(a,pos,p,w=0.5,cost=0.0004):
    c=cf.reindex(p.index).ffill(); g=pos.shift(1)*(p.pct_change()-c-0.005/252)-pos.diff().abs()*cost/2
    return (g*w).reindex(idx).fillna(0),(pos.shift(1)*w).reindex(idx).fillna(0)
print("QQQ/SPY IBS threshold sensitivity (0.5x overlay, hold 1 day), plus standalone in-market edge by era:")
for a in ["QQQ","SPY"]:
    for th in [0.1,0.15,0.2,0.25,0.3]:
        p,pos=ibs_pos(a,th); ov,e=ov1(a,pos,p); r=p.pct_change(); ps=pos.shift(1)
        eras=[(r[ps>0][x:y].mean()-r[x:y].mean())*1e4 for x,y in [("2000","2008"),("2009","2016"),("2017","2026")]]
        A=m2(base+ov,"2015","2020"); B=m2(base+ov,"2021","2026-11"); C=m2(base+ov,"2015","2026-11")
        print(f"  {a} IBS<{th}: 15-20 {A[0]:5.1%} 21-26 {B[0]:5.1%} all {C[0]:5.1%}/DD{C[1]:3.0%}  in-market edge bp/day 00-08 {eras[0]:+.0f} 09-16 {eras[1]:+.0f} 17-26 {eras[2]:+.0f}",flush=True)
# pre-registered combo: every SPY/QQQ/IWM/DIA combo with training t>2 (no test-period choosing), 0.1x each, cap 1.0
R=pd.read_pickle("ext/mr_scan.pkl"); cand=R[R.asset.isin(["SPY","QQQ","IWM","DIA"])&(R.t_tr>2.0)]
combos=list(zip(cand.asset,cand.sig))
for w,cap in [(0.1,0.5),(0.1,1.0),(0.2,1.0)]:
    ov,e=ovl(combos,w,cap); rep(f"chosen + all {len(combos)} train-picked index combos w{w} cap{cap}",base+ov); print("   null",null(e,60).round(3),"avg expo",round(e.mean(),2))
# hand-picked trio (test-period informed, for reference only)
trio=[("SPY","RSI2<10 & uptrend, exit >5d avg"),("QQQ","IBS<0.2 hold 1d"),("SPY","Monday down -> hold Tuesday")]
for w,cap in [(0.5,0.5),(0.5,1.0)]:
    ov,e=ovl(trio,w,cap); rep(f"chosen + trio (RSI2 SPY, IBS QQQ, Mon SPY) w{w} cap{cap}",base+ov); print("   null",null(e,60).round(3),"avg expo",round(e.mean(),2))
