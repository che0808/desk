"""Batch 115: same-exposure check for batch 114 (Version C 55/25/20). Is the gain from the extra 5% of 3x reserve real timing, or just
more equity exposure? Model as batch 113/114 (1950+ windows, 1929+ core proxy, BTC sleeve T-bills + X). Compare the extra 5% of the
account held as: (a) the real reserve (dip rules + calendar trades in 3x) = adopted; (b) the same 3x fund on the same NUMBER of days per
year but at random dates (20 draws); (c) the 1x market held all the time (about the same average exposure); (d) T-bills.
Not a new candidate. Pre-registered reading: if (b) or (c) matches (a) on both the 10-year median and worst 10 years, the batch 114 gain
is just exposure and that is stated; a rollback only if (a) is worse than (d). Run from research/: python3 scripts/b115.py"""
import numpy as np, pandas as pd
exec(open("scripts/b113.py").read().split("print(f\"reserve alone")[0])
def acct4(core,X,parts,w):
    ix=core["1950":].index; cols={"c":core.reindex(ix).fillna(0),"s":rf.reindex(ix).fillna(0)+X/252}
    for i,p in enumerate(parts): cols[f"r{i}"]=p.reindex(ix).fillna(0)
    df=pd.DataFrame(cols); m=df.index.to_period("M").values; w=np.array(w); out=[]; vals=w.copy()
    for i,row in enumerate(df.values):
        if i>0 and m[i]!=m[i-1]: vals=vals.sum()*w
        t0=vals.sum(); vals=vals*(1+row); out.append(vals.sum()/t0-1)
    return pd.Series(out,index=ix)
f3=3*mk-2*rfg-0.0095/252
print(f"reserve in the market on {(x>0).mean():.0%} of days -> average exposure {(x>0).mean()*3:.2f}x of the reserve")
xv=x.values; yrs=g.index.year.values; rng=np.random.default_rng(5)
def rnd():
    fl=xv.copy()
    for y in np.unique(yrs):
        mm=yrs==y; fl[mm]=rng.permutation(fl[mm])
    fs=pd.Series(fl,index=g.index); return rfg+fs*(f3-rfg)-fs.diff().abs().fillna(0)*0.0004
mkt1=mk-0.0003/252
L=3; s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
core=run("simple")["1929":"2026-11"]
def stats(r): b=roll(r,10); return b.median(),b.min()
for X in (0.0,0.10):
    rows=[("60/25/15 (old)",[RES[3]],(0.60,0.25,0.15)),
          ("55/25/20 adopted: extra 5% = real reserve",[RES[3],RES[3]],(0.55,0.25,0.15,0.05)),
          ("extra 5% = 1x market always",[RES[3],mkt1],(0.55,0.25,0.15,0.05)),
          ("extra 5% = T-bills",[RES[3],rfg],(0.55,0.25,0.15,0.05))]
    for nm,parts,w in rows:
        a,b=stats(acct4(core,X,parts,w)); print(f"X={X:.0%} {nm:44s} 10y median {a:6.2%}  worst 10y {b:6.2%}",flush=True)
    R=[stats(acct4(core,X,[RES[3],rnd()],(0.55,0.25,0.15,0.05))) for _ in range(20)]
    R=np.array(R); print(f"X={X:.0%} {'extra 5% = 3x on random days (20 draws)':44s} 10y median {np.median(R[:,0]):6.2%} (max {R[:,0].max():.2%})  worst 10y {np.median(R[:,1]):6.2%} (max {R[:,1].max():.2%})",flush=True)
