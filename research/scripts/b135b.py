import sys, io, contextlib, pandas as pd
sys.path.insert(0,"scripts")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("scripts/ultimate.py").read().split("start=M.index.get_loc")[0])
from stream_holdings import core_lvt
for boost in (False,True):
    for d in ["2008-12-31","2010-07-30","2020-06-30","2020-12-31","2021-03-31","2024-06-28","2026-11-30"]:
        lv,s=core_lvt(L,cs,boost,end=pd.Timestamp(d)); print(("C" if boost else "B"),d,f"Lvt*1.5={lv*1.5:.2f} (core vol {s:.0%})")
lv,s=core_lvt(L,cs,True); print("C now",f"Lvt*1.5={lv*1.5:.2f} vol {s:.0%}")
