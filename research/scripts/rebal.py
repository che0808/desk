exec(open("scripts/dmach.py").read())
import time; t0=time.time()
base,_=machine(); print("daily rebuild, monthly-ish (21d) rebalance:",fmt(base), f"[{time.time()-t0:.0f}s]")
# calendar month-end rebalance (matches backtest)
me=[dates.get_loc(d) for d in pd.Series(dates,index=dates).groupby(dates.to_period("M")).last() if dates.get_loc(d)>260]
s,_=machine(rebal_dates=me); print("calendar month-end rebalance:          ",fmt(s))
for off in [5,10,15]:
    rd=[min(n-1,i+off) for i in me]; s,_=machine(rebal_dates=rd); print(f"month-end + {off:2d} trading days:            ",fmt(s))
for off in range(0,21,4):
    s,_=machine(step=21,offset=off); print(f"every 21 days, offset {off:2d}:             ",fmt(s))
for st in [10,42,63]:
    s,_=machine(step=st); print(f"every {st} trading days:                ",fmt(s))
