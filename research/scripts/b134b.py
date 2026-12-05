"""Batch 134 part 2 (run from research/): live top-5 rule (signals.py: 12 completed months of ultimate.py's monthly M) vs backtest picks."""
import sys, io, contextlib, pickle, numpy as np, pandas as pd
sys.path.insert(0,"scripts")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("scripts/ultimate.py").read().split("start=M.index.get_loc")[0])
P=pickle.load(open("/tmp/claude-0/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/scratchpad/ext/b134_picks.pkl","rb"))
print("M:",M.index[0],M.index[-1],M.shape, "same stream names as backtest:", set(N)==set(c for k,(d,t) in P.items() for c in t) or len(set(c for k,(d,t) in P.items() for c in t)-set(N))==0)
def live_top(month_end):
    Mf=M[M.index<=month_end]; live12=[c for c in N if Mf[c].iloc[-12:].notna().all()]
    return list(((1+Mf[live12].iloc[-12:]).prod()-1).nlargest(5).index)
for vn in ["B","C"]:
    for o in (0,-5,-10,-15):
        ks=[k for k in P if k[0]==vn and k[1]==o]; rows=[]
        for k in ks:
            me_=k[2]; d,bt=P[k]
            # live: tranche re-picks use the last COMPLETED month-end on or before the rebalance day
            ref=me_ if o==0 else (M.index[M.index<pd.Timestamp(d).to_period("M").to_timestamp()][-1] if (M.index<pd.Timestamp(d).to_period("M").to_timestamp()).any() else None)
            if ref is None or ref<M.index[12]: continue
            lt=live_top(pd.Timestamp(ref).to_period("M").to_timestamp("M") if not isinstance(M.index,pd.PeriodIndex) else ref)
            rows.append((d,len(set(lt)&set(bt)),set(lt)==set(bt)))
        R=pd.DataFrame(rows,columns=["d","overlap","same"]).set_index("d")
        for a,b in [("2004","2013"),("2014","2026")]:
            x=R[a:b]; print(f"{vn} offset {o:3d} {a}-{b}: n={len(x):3d}  same 5 {x.same.mean():4.0%}  avg overlap {x.overlap.mean():.2f}/5",flush=True)
