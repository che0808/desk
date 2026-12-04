_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0]); exec("def mixA"+_b.split("def mixA")[1].split("scen={")[0])
print("trio keys:",list(TP.keys()))
Mg=pd.read_pickle("ext/b33_margin.pkl"); Sg=pd.read_pickle("ext/b33_simple.pkl")
cA=Mg["12m equal (current)"].reindex(idx).fillna(0); cB=Sg["12m equal (current)"].reindex(idx).fillna(0)
full=dict(TP)
def trio_sub(keep):
    global TP
    TP={k:v for k,v in full.items() if keep(k)}; g=trio_gated(w=0.5,cap=0.5); TP=full; return g
for nm,keep in [("A+B+C (current)",lambda k:True),("A+C (drop IBS)",lambda k:"QQQ" not in str(k)),("none",lambda k:False)]:
    tg_=trio_sub(keep) if nm!="none" else pd.Series(0.0,index=idx)
    dr=cash+tg_/0.25
    a=mixA(cA,btc,True)[0]-tg+tg_; b_,_=mixr([cB,btc,dr],[0.6,0.25,0.15],"band5")
    for v,r in [("A",a),("B",b_)]:
        x=m2(r,"2015","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11"); print(f"{nm:18s} {v}: 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%} ratio {z[0]/z[1]:.2f}")
