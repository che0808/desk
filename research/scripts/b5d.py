exec(open("b5c.py").read().split('rep3("chosen')[0])
real_fr=fr.copy(); rng=np.random.default_rng(5)
def score(s):
    m=mix(core_full.reindex(idx).fillna(0),s,0.3); C=m2(m,"2019-10","2026-11"); return C[0],C[0]/C[1]
for nm,kw in [("cash when 30d funding >30%",dict(crowd_th=0.30)),("+1.0x when 30d funding <0",dict(neg_add=1.0)),("cash >15%",dict(crowd_th=0.15))]:
    fr=real_fr; real=score(sleeve(**kw)); res=[]
    for i in range(80):
        k=rng.integers(120,len(real_fr)-120); fr=pd.Series(np.roll(real_fr.values,k),index=real_fr.index); res.append(score(sleeve(**kw)))
    fr=real_fr; res=np.array(res)
    print(f"{nm:30s} real 2019-26: {real[0]:.1%} ratio {real[1]:.2f} | shuffled-funding null: CAGR 95th {np.percentile(res[:,0],95):.1%}, ratio 95th {np.percentile(res[:,1],95):.2f}, median ratio {np.median(res[:,1]):.2f}",flush=True)
