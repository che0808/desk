"""Batch 51: 'Halloween' leverage tilt on the trend legs: 3x Nov-Apr, 2x (or 1x) May-Oct. Proxy 1929-2026 (run from research/: python3 scripts/b51.py proxy)
and real data 2002-26 (scratchpad: python3 b51.py real)."""
import sys, numpy as np, pandas as pd
PART=sys.argv[1]
if PART=="proxy":
    src=open("scripts/b22.py").read().split("S = run(")[0]
    src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
    exec(src)
    def leg(r, Lw, Ls):
        r=r.fillna(0); px=(1+r).cumprod(); on=(px>px.rolling(200).mean()).shift(1).fillna(False)
        win=pd.Series(r.index.month,index=r.index).isin([11,12,1,2,3,4])
        L=pd.Series(np.where(win,Lw,Ls),index=r.index).where(on,0.0)
        fee=np.where(L>2,0.0095,np.where(L>1,0.0090,0.0009))/252
        return L*r-(L-1).clip(lower=0)*(rf+0.004/252)+(1-L).clip(lower=0)*rf-fee*(L>0)-L.diff().abs().fillna(0)*0.001/3
    E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
    print(f"{'SIMPLE proxy (oil on)':30s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E)+"      1929-2026")
    for nm,Lw,Ls in [("2x all year (B)",2,2),("3x all year (C)",3,3),("3x Nov-Apr / 2x May-Oct",3,2),("3x Nov-Apr / 1x May-Oct",3,1),("2x Nov-Apr / 1x May-Oct",2,1)]:
        s=leg(spx,Lw,Ls); q=leg(ndq,Lw,Ls).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
        r=run("simple"); out=[]
        for a,b in E+[("1929","2026")]:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{nm:30s}"+"".join(f"{c:>15s}" for c in out),flush=True)
    g=spx.fillna(0); win=pd.Series(g.index.month,index=g.index).isin([11,12,1,2,3,4])
    for a,b in E:
        x=g[a:b]; w=win[a:b]; print(f"S&P {a}-{b}: Nov-Apr {x[w].mean()*252:+.1%}/yr  May-Oct {x[~w].mean()*252:+.1%}/yr (annualised daily mean)")
else:
    SPREAD=0.03; WFUN=None; LB=252; SKIP=0; MAXTOT=1.0
    fn="crash_nm_v7.py"
    src=open("ideas_core.py").read().split("out={}")[0].replace("crash.py",fn)
    exec(src.replace(f'open("{fn}").read()',f'open("{fn}").read().replace("V[i-63:i,live]","V[i-LB:i-SKIP,live]").replace("av[i-63:i,j]","av[i-LB:i,j]")'))
    exec(open("b21_common.py").read())
    D2o,emb2o,lx,liquid,spyqqq,others,three,iS,iQ=setup(globals())
    def WFUN(h,live,top):
        w=np.zeros_like(h); w[top[:5]]=0.1; w[iS]+=0.25; w[iQ]+=0.25; return w
    win=pd.Series(D2o.index.month,index=D2o.index).isin([11,12,1,2,3,4])
    for nm,Lw,Ls in [("2x all year (B)",2,2),("3x all year (C)",3,3),("3x Nov-Apr / 2x May-Oct",3,2),("3x Nov-Apr / 1x May-Oct",3,1)]:
        D2=D2o.copy(); emb2=dict(emb2o)
        for c in liquid:
            if c in spyqqq: D2[c]=lx(c,Lw).where(win,lx(c,Ls) if Ls>1 else D2o[c]); emb2[c]=Lw
            else: D2[c]=lx(c,2); emb2[c]=2
        t=tr4(lev=1.5,effcap=2.5 if Lw==3 else 2.0,brk=(20,0.25),oil_now=True)
        a=met(t,"2002","2013"); b=met(t,"2014","2026-11"); c=met(t,"2002","2026-11")
        print(f"{nm:28s} 02-13 {a[0]:5.1%}/DD{a[1]:3.0%}  14-26 {b[0]:5.1%}/DD{b[1]:3.0%}  all {c[0]:5.1%}/DD{c[1]:3.0%}",flush=True)
