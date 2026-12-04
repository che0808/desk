"""Batch 33: (1) rank-weighted top-5 boost (15/12.5/10/7.5/5%) vs equal 10%; (2) whole-account numbers with the 12-month cores.
Usage (scratchpad): python3 b33.py margin | simple   -> ext/b33_<part>.pkl ;  python3 b33.py mix"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
RW=np.array([0.15,0.125,0.10,0.075,0.05])
if PART in ("margin","simple"):
    SPREAD=0.03; WFUN=None; LB=63; SKIP=0
    fn="crash_m_v7.py" if PART=="margin" else "crash_nm_v7.py"
    if PART=="simple": MAXTOT=1.0
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    def full(rw):
        def f(h,live,top):
            w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=(RW if rw else 0.1); return w
        return f
    def simp(rw):
        def f(h,live,top):
            w=np.zeros_like(h); w[top[:5]]=(RW if rw else 0.1); w[iS]+=0.25; w[iQ]+=0.25; return w
        return f
    if PART=="simple":
        for c in liquid: D2[c]=lx(c,2); emb2[c]=2
        kw=dict(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True); runs=[(252,"12m equal (current)",simp(False)),(252,"12m rank-weighted",simp(True))]
    else:
        kw=dict(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True); runs=[(63,"3m equal (old)",full(False)),(252,"12m equal (current)",full(False)),(252,"12m rank-weighted",full(True))]
    out={}
    for lb,lbl,f in runs:
        LB=lb; WFUN=f; t=tr4(**kw); out[lbl]=t
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
        print(f"{PART:6s} {lbl:22s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
    pd.to_pickle(out,f"ext/b33_{PART}.pkl")
else:
    _b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0]); exec("def mixA"+_b.split("def mixA")[1].split("scen={")[0])
    _c=open("b28.py").read(); exec("def mix_dyn"+_c.split("def mix_dyn")[1].split("scen={")[0])
    Mg=pd.read_pickle("ext/b33_margin.pkl"); Sg=pd.read_pickle("ext/b33_simple.pkl"); S31=pd.read_pickle("ext/b31_core.pkl")
    bf=btc.copy(); m=bf.index>="2021-01-01"; bf[m]=cash[m]-0.20/252
    def yrs(r): y=(1+r["2015":"2026-11"]).groupby(r["2015":"2026-11"].index.year).prod()-1; return y.min()
    print(f"{'whole account':52s}{'2015-20':>14s}{'2021-26':>14s}{'2015-26':>14s}{'worst yr':>9s}")
    def show(nm,r):
        a=m2(r,"2015","2020"); b=m2(r,"2021","2026-11"); c=m2(r,"2015","2026-11")
        print(f"{nm:52s}{a[0]:8.1%}/DD{a[1]:3.0%}{b[0]:8.1%}/DD{b[1]:3.0%}{c[0]:8.1%}/DD{c[1]:3.0%}{yrs(r):+8.0%}",flush=True)
    for nm,c in [("A, 3m margin core (old)",Mg["3m equal (old)"]),("A, 12m margin core (current)",Mg["12m equal (current)"])]:
        c=c.reindex(idx).fillna(0)
        show(nm+", actual BTC",mixA(c,btc,True)[0]); show(nm+", BTC fades 2021",mixA(c,bf,True)[0])
    for nm,c in [("B, 3m SIMPLE core (old)",S31[63]),("B, 12m SIMPLE core (current)",Sg["12m equal (current)"])]:
        c=c.reindex(idx).fillna(0)
        show(nm+", actual BTC",mixr([c,btc,dip_res],[0.6,0.25,0.15],"band5")[0]); show(nm+", BTC fades 2021 (monthly, safeguard)",mix_dyn(c,bf,dip_res,True)[0])
