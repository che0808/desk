"""Batch 36: drawdown limiters, pre-registered: (a) slow re-entry after the breaker (stay out until the shadow core's last 3 monthly
returns compound positive), (b) 10% vol target instead of 30%, (c) breaker -15%/20 days. Each with and without the oil filter.
Usage (scratchpad): python3 b36.py margin|simple oil|nooil ; (research/) python3 scripts/b36.py proxy"""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART in ("margin","simple"):
    OIL=sys.argv[2]=="oil"
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0; SLOW=False
    fn="crash_m_v7.py" if PART=="margin" else "crash_nm_v7.py"
    if PART=="simple": MAXTOT=1.0
    patch=('.replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'
           '.replace("            halted=False\\n","            was=halted; halted=False\\n")'
           '.replace("tot=0.0 if spd[min(i+1,n-1)] else Lvt*lev","tot=0.0 if spd[min(i+1,n-1)] else Lvt*lev\\n            if SLOW and was and len(mret)>=3 and np.prod(1+np.array(mret[-3:]))<1: tot=0.0; halted=True")')
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read()'+patch))
    assert "SLOW and was" in src2
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    D2=D2o.copy(); emb2=dict(emb2o)
    if PART=="simple":
        for c in liquid: D2[c]=lx(c,2); emb2[c]=2
        def WFUN(h,live,top):
            w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
        kw=dict(lev=1.5,effcap=2.0,brk=(20,0.25),oil_now=True)
    else:
        def WFUN(h,live,top):
            w=np.zeros_like(h); w[live]=0.5/len(live); w[top[:5]]+=0.1; return w
        kw=dict(lev=1.5,effcap=2.5,brk=(20,0.25),oil_now=True)
    if not OIL: spd=np.zeros(len(spd),dtype=bool)
    out={}
    for nm,extra,slow in [("base",{},False),("a. slow re-entry",{},True),("b. vol target 10%",{"vt":0.10},False),("c. breaker -15%/20d",{"brk":(20,0.15)},False)]:
        SLOW=slow; t=tr4(**{**kw,**extra}); out[nm]=t
        y=(1+t).groupby(t.index.year).prod()-1; a=met(t,"2002","2013"); b=met(t,"2014","2026-11")
        print(f"{PART:6s} {'oil' if OIL else 'NO oil':6s} {nm:22s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  2008 {y[2008]:+4.0%}  2022 {y[2022]:+4.0%}",flush=True)
    pd.to_pickle(out,f"ext/b36_{PART}_{sys.argv[2]}.pkl")
else:
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
    src=src.replace("if not halted and eq / max(hist[-21:]) - 1 < -0.25: halted = True","if not halted and eq / max(hist[-21:]) - 1 < -BRK: halted = True; mo = 0")
    src=src.replace("            halted = False\n","            sh = (1 + Pdf.iloc[i - 62:i + 1].mean(axis=1, skipna=True)).prod() - 1\n            halted = SLOW and halted and sh < 0\n")
    exec(src)
    E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
    print(f"{'proxy, NO oil filter':34s}"+"".join(f"{a+'-'+b[2:]:>16s}" for a,b in E))
    spike=np.zeros(len(spike),dtype=bool)
    for kind in ["full","simple"]:
        for nm,BRK,SLOW in [("base",0.25,False),("a. slow re-entry",0.25,True),("c. breaker -15%/20d",0.15,False)]:
            r=run(kind); row=[]
            for a,b in E:
                x=r[a:b]; e=(1+x).cumprod(); y=len(x)/252; row.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
            print(f"{kind+', '+nm:34s}"+"".join(f"{c:>16s}" for c in row),flush=True)
