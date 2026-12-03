import pandas as pd, sys
sys.path.insert(0,".")
exec(open("ult2.py").read().split('print("vol-target')[0])
x=pd.read_csv("data/meta_combined_2000.csv",index_col=0,parse_dates=True).iloc[:,0]
x.index=x.index+pd.offsets.MonthEnd(0)
# convert: meta_combined is 50% EW2x + 50% top5; de-lever EW half approx by rerunning vt on it directly
for v,mx in [(0.25,2.0),(0.3,2.0)]:
    r,Ls=vt(x,v,mx,12); a=stats(r,"2000-02","2026-11"); b=stats(r,"2000-02","2002-12")
    print(f"from 2000, tgt{v:.0%} max{mx}: CAGR {a[0]:.1%} dd {a[1]:.0%}; 2000-02 alone {b[0]:.1%}/yr")
a=stats(x,"2000-02","2026-11"); print(f"raw machine from 2000: {a[0]:.1%} dd {a[1]:.0%}")
