"""Batch 145: after-tax returns, long-history account model (batch 129/139; 1950-2026, BTC-like sleeve at T-bills+0%).
Each year's net gain is taxed (losses carried forward), as the system turns over monthly so gains are nearly all short-term.
Rates: short-term 29% (24% federal + 5% state), long-term 20%. Futures legs (batch 144): the legs' share of gains taxed 60/40
(23.6%) and their 0.8 (C) / 0.5 (B) pt/yr core cost saving added. Leg share of gains measured from the proxy. Information only."""
import numpy as np, pandas as pd
exec(open("scripts/b114.py").read().split("def dd(r)")[0])
def after_tax(r, rate_y):
    yr=(1+r).groupby(r.index.year).prod()-1; v=1.0; carry=0.0; out=[]
    for y,g in yr.items():
        gain=v*g; taxable=gain+carry
        if taxable>0: tax=taxable*rate_y(y); carry=0.0
        else: tax=0.0; carry=taxable
        v=v+gain-tax; out.append(v)
    n=len(yr); return v**(1/n)-1
for nm,L,w,save in [("C",3,(0.55,0.25,0.20),0.008),("B",2,(0.60,0.25,0.15),0.005)]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]; r=acctw(core,0.0,RES[L],w)["1950":]
    # leg share of the core's gains: rerun with legs at T-bills
    keep=(legS.copy(),legQ.copy()); legS=rf.copy(); legQ=rf.copy(); core0=run("simple")["1929":"2026-11"]; legS,legQ=keep
    lg=(np.log1p(core["1950":]).sum()-np.log1p(core0["1950":]).sum())/np.log1p(core["1950":]).sum()
    share=max(0.0,min(1.0,lg))*w[0]*np.log1p(core["1950":]).sum()/np.log1p(r).sum()
    rF=acctw(core+save*w[0]/w[0]/252*0+ (save/252),0.0,RES[L],w)["1950":]  # futures cost saving on the core
    pre=(1+r).prod()**(252/len(r))-1; preF=(1+rF).prod()**(252/len(rF))-1
    st=after_tax(r,lambda y:0.29); stF=after_tax(rF,lambda y:0.29-share*(0.29-0.236))
    print(f"{nm}: legs ~{share:.0%} of account gains | pre-tax {pre:.1%} | Roth/IRA {pre:.1%} | taxable, funds {st:.1%} | taxable, futures legs {stF:.1%} (pre-tax {preF:.1%})",flush=True)
