exec(open("mr_lib.py").read())
rows=[]
for s in [k for k in F if not k.startswith("^")]:
    p,S=signals(s)
    for nm,pos in S.items():
        tr,te=evaluate(p,pos,"2013" if s not in ("BTC-USD","ETH-USD") else "2021")
        if tr is None or te is None: continue
        rows.append(dict(asset=s,sig=nm,tim_te=te["tim"],ann_in_tr=tr["ann_in"],ann_in_te=te["ann_in"],ex_tr=tr["ex_bp"],ex_te=te["ex_bp"],t_tr=tr["t"],t_te=te["t"]))
R=pd.DataFrame(rows); R.to_pickle("ext/mr_scan.pkl")
R["both"]=(R.t_tr>1.5)&(R.t_te>1.5)
print(f"{len(R)} asset-signal combos; pass both periods (t>1.5 each): {R.both.sum()}; expected by chance ~{len(R)*0.067**2:.1f}")
pd.set_option("display.width",250)
print(R[R.both].sort_values("t_te",ascending=False).round(2).to_string(index=False))
print("\nBy signal: share of assets where in-market excess >0 in BOTH periods")
print(R.assign(pos=(R.ex_tr>0)&(R.ex_te>0)).groupby("sig")[["pos"]].mean().join(R.groupby("sig")[["ex_te","t_te"]].median()).sort_values("pos",ascending=False).round(2).to_string())
