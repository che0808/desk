"""Batch 135: core_lvt (live) vs the backtest sim's Lvt*1.5 at every month-end rebalance (offset-0 book), 2004-2026."""
import sys, io, contextlib, pickle, numpy as np, pandas as pd
sys.path.insert(0,"scripts")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("scripts/ultimate.py").read().split("start=M.index.get_loc")[0])
from stream_holdings import core_lvt
G=pickle.load(open("/tmp/claude-0/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/scratchpad/ext/b135_log.pkl","rb"))
for vn,boost in [("B",False),("C",True)]:
    g=G[vn]; g=g[g.index>="2004"]; rows=[]
    for d,row in g.iterrows():
        lv,_=core_lvt(L,cs,boost,end=d+pd.Timedelta(days=1)); rows.append((row.lvt,lv*1.5))
    X=np.array(rows); bt_b=X[:,0]<1; lv_b=X[:,1]<1
    print(f"{vn}: n={len(X)}  median |diff| {np.median(np.abs(X[:,0]-X[:,1])):.3f}  corr {np.corrcoef(X[:,0],X[:,1])[0,1]:.3f}  binding (<1): backtest {bt_b.sum()}, live fn {lv_b.sum()}, both {(bt_b&lv_b).sum()}")
