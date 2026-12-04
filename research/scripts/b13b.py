exec(open("b12b.py").read().split('def rep(')[0])
R13=pd.read_pickle("ext/b13_core.pkl")
cores={"1x core":cnm,"2x-fund core":R13[("all 1x streams -> 2x funds",2.0)].reindex(idx).fillna(0)}
rows=[]
for cn,cr in cores.items():
    for wb in [0.20,0.25,0.30,0.35]:
        for wd in [0.10,0.15,0.20]:
            wc=1-wb-wd; r=mix3([cr,btc,dip_res],[wc,wb,wd])
            A=m2(r,"2015","2020"); B=m2(r,"2021","2026-11"); C=m2(r,"2015","2026-11")
            rows.append(dict(core=cn,btc=wb,dip=wd,tr_cagr=A[0],tr_dd=A[1],te_cagr=B[0],te_dd=B[1],all_cagr=C[0],all_dd=C[1]))
T=pd.DataFrame(rows); T["tr_ratio"]=T.tr_cagr/T.tr_dd; T["te_ratio"]=T.te_cagr/T.te_dd
pd.set_option("display.width",200)
print(T.sort_values("tr_ratio",ascending=False).round(3).to_string(index=False))
best=T.sort_values("tr_ratio",ascending=False).iloc[0]
print("\nPICKED ON 2015-20 ratio:",best[["core","btc","dip"]].to_dict(),f"-> test 2021-26 {best.te_cagr:.1%}/DD{best.te_dd:.0%}; rank of its test ratio among all {int((T.te_ratio>best.te_ratio).sum())+1}/{len(T)}")
