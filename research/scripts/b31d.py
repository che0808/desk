exec(open("b31a.py").read().split("    for lb in")[0].replace('PART = sys.argv[1] if len(sys.argv) > 1 else "real"','PART="real"'))
res={}
for lb in [63,252]:
    LB=lb; res[lb]=tr4(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
pd.to_pickle(res,"ext/b31_core.pkl")
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
R2=pd.read_pickle("ext/b31_core.pkl")
bf=btc.copy(); m=bf.index>="2021-01-01"; bf[m]=cash[m]-0.20/252
for lb in [63,252]:
    c=R2[lb].reindex(idx).fillna(0)
    for nm,b in [("actual BTC",btc),("BTC fades from 2021",bf)]:
        r,_=mixr([c,b,dip_res],[0.6,0.25,0.15],"band5"); x=m2(r,"2014","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2014","2026-11")
        print(f"core lookback {lb//21:2d}m, {nm:20s} 2014-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2014-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
