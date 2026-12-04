exec(open("mr_overlay2.py").read().split('rep("chosen (no add-on)"')[0])
M=pd.read_pickle("ext/audit_margin.pkl")
trio=[("SPY","RSI2<10 & uptrend, exit >5d avg"),("QQQ","IBS<0.2 hold 1d"),("SPY","Monday down -> hold Tuesday")]
src=open("mr_overlay2.py").read()
def ovl_sp(combos,w,cap,sp,cost):
    parts=[];expos=[]
    for a,s in combos:
        d=F[a]; p,S=signals(a); pos=S[s]; c=cf.reindex(p.index).ffill()
        g=pos.shift(1)*(p.pct_change()-c-sp/252)
        parts.append((g-pos.diff().abs()*cost/2).rename(a+s)); expos.append(pos.shift(1).rename(a+s))
    P=pd.concat(parts,axis=1).fillna(0)*w; E=pd.concat(expos,axis=1).fillna(0)*w
    ex=E.sum(axis=1); sc=np.minimum(1,cap/ex.replace(0,np.nan)).fillna(1)
    return (P.sum(axis=1)*sc).reindex(idx).fillna(0)
print(f"{'margin':10s} {'setup':34s} {'2015-20':>14s} {'2021-26':>14s} {'2015-26':>14s}")
for sp in [0.005,0.015,0.03,0.05,0.08]:
    core=M[sp].reindex(idx).fillna(0); b=mix(core,btc,0.3)
    for nm,r in [("core+BTC",b),("core+BTC+trio (2bp/side)",b+ovl_sp(trio,0.5,0.5,sp,0.0004)),("core+BTC+trio (10bp/side)",b+ovl_sp(trio,0.5,0.5,sp,0.002))]:
        A=m2(r,"2015","2020"); B=m2(r,"2021","2026-11"); C=m2(r,"2015","2026-11")
        print(f"+{sp:5.1%}    {nm:34s} {A[0]:6.1%}/DD{A[1]:3.0%} {B[0]:6.1%}/DD{B[1]:3.0%} {C[0]:6.1%}/DD{C[1]:3.0%}",flush=True)
