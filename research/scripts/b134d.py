"""Batch 134 part 4 (from research/): does stream_holdings.top5_held reproduce the backtest's picks (b134_picks.pkl, offset 0)?"""
import sys, io, contextlib, pickle, pandas as pd
sys.path.insert(0,"scripts")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("scripts/ultimate.py").read().split("start=M.index.get_loc")[0])
from stream_holdings import top5_held
P=pickle.load(open("/tmp/claude-0/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/scratchpad/ext/b134_picks.pkl","rb"))
for vn,boost in [("B",False),("C",True)]:
    for o in (0,-10):
        rows=[]
        for k,(d,bt) in P.items():
            if k[0]!=vn or k[1]!=o or d<pd.Timestamp("2004-01-01"): continue
            lt=list(top5_held(L,cs,True,boost,end=d).index); rows.append((len(set(lt)&set(bt)),set(lt)==set(bt)))
        R=pd.DataFrame(rows,columns=["ov","same"]); print(f"{vn} offset {o}: n={len(R)} same 5 {R.same.mean():.0%}, avg overlap {R.ov.mean():.2f}/5",flush=True)
