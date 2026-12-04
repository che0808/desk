"""Batch 50: leveraged BTC trend sleeve. Exposure = trend score w (20/50/100-day MAs) x L; the part above 1x is held in a 2x daily-reset
BTC fund (BITX-like: 1.85%/yr fee + financing at T-bills + 1%). Variants: L=1 (current), 1.5, 2 always; and 2x only when all three MAs are up.
Independent check on 8 other coins (b43 data, 2018-26). Usage (scratchpad): python3 b50.py"""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0])
import numpy as np, pandas as pd
_c=open("b28.py").read(); exec("def mix_dyn"+_c.split("def mix_dyn")[1].split("scen={")[0])
def sleeve(p,L,full_only=False,per=365,cashd=None):
    r=p.pct_change().fillna(0); w=sum((p>p.rolling(n).mean()).astype(float) for n in (20,50,100))/3
    if full_only: Lx=np.where(w>=0.999,L,1.0)
    else: Lx=L
    e=(w*Lx).shift(1).fillna(0); c=cashd.reindex(p.index).ffill().fillna(0.0001) if cashd is not None else 0.0001
    lev=(e-1).clip(lower=0)
    ret=e*r+(1-e).clip(lower=0)*c-lev*(c+0.01/per+0.0185/per)-e.diff().abs().fillna(0)*0.001
    return ret
bp=F["BTC-USD"]["adj"].dropna()[:"2026-11"]
cd=(cash.reindex(pd.date_range(idx[0],idx[-1])).ffill()*252/365)
def to_idx(s):
    eq=(1+s).cumprod().reindex(idx,method="ffill"); return eq.pct_change().fillna(0)
base=to_idx(sleeve(bp,1.0,cashd=cd))
print(f"check: rebuilt 1x sleeve vs btc, 2015-26 corr {np.corrcoef(base['2015':],btc['2015':])[0,1]:.3f}; CAGR {m2(base,'2015','2026-11')[0]:.1%} vs {m2(btc,'2015','2026-11')[0]:.1%}")
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
V=[("1x (current)",1.0,False),("1.5x always",1.5,False),("2x always",2.0,False),("2x only when all 3 MAs up",2.0,True)]
for nm,L,fo in V:
    s=to_idx(sleeve(bp,L,fo,cashd=cd)); adj=btc-base   # keep any safeguard/cost details of the original
    s=s+adj
    a=m2(s,"2015","2020"); b=m2(s,"2021","2026-11")
    print(f"BTC sleeve {nm:28s} 2015-20 {a[0]:6.1%}/DD{a[1]:3.0%}  2021-26 {b[0]:6.1%}/DD{b[1]:3.0%}")
    for vn,core in [("B",cB),("C",cC)]:
        r,_=mixr([core,s,dip_res],[0.6,0.25,0.15],"band5")
        x=m2(r,"2015","2020"); y=m2(r,"2021","2026-11"); z=m2(r,"2015","2026-11")
        print(f"   account {vn}: 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
print("\nOther coins, sleeve alone 2018-26 (CAGR / max drawdown), first half / second half CAGR:")
ff=pd.read_pickle("/home/user/desk/research/ext/F-F_Research_Data_Factors_daily.pkl")["RF"]; cdd=ff.reindex(pd.date_range("2014","2026-12")).ffill()*252/365
def met(s):
    e=(1+s).cumprod(); y=len(s)/365; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
rows={}
for sym in ["ETH","XRP","LTC","BCH","ADA","XLM","EOS","TRX"]:
    p=pd.read_pickle(f"/home/user/desk/research/ext/intl/b43_{sym}-USD.pkl")[:"2026-11"]; p=p["2018":]
    r=p.pct_change(); p=p[~(r.abs()>0.6)]
    out=[]
    for nm,L,fo in V:
        s=sleeve(p,L,fo,cashd=cdd).iloc[101:]; h=s.index[len(s)//2]
        a=met(s); out.append(f"{a[0]:+6.0%}/DD{a[1]:3.0%} ({met(s[:h])[0]:+4.0%}|{met(s[h:])[0]:+4.0%})")
    print(f"{sym:4s} "+"  ".join(out))
print("columns: "+" | ".join(v[0] for v in V))
