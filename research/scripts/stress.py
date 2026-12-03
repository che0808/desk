import sys, numpy as np, pandas as pd
sys.argv=["x"]
exec(open("intraday_battery.py").read().split("print(f\"Data:")[0])
def tstat(r): return r.mean()/r.std()*np.sqrt(len(r)) if len(r)>2 else np.nan
print("FIRST-HOUR FOLLOW: threshold sweep (all trades, net of costs)")
for thr in [0.005,0.0075,0.01,0.015,0.02,0.03]:
    t=run(first_hour,dict(thr=thr,mode="trend"))
    a,b=t[t.date<SPLIT],t[t.date>=SPLIT]
    print(f"  thr={thr:.2%}: train n={len(a):>3} avg={a.r.mean()*1e4:6.1f}bps t={tstat(a.r):5.2f} | test n={len(b):>3} avg={b.r.mean()*1e4:6.1f}bps t={tstat(b.r):5.2f} win={(b.r>0).mean():.0%}")
t=run(first_hour,dict(thr=0.02,mode="trend"))
print("\n thr=2% trades per symbol (train/test):")
for s in SYMS: print("  ",s, (t[(t.sym==s)&(t.date<SPLIT)]).shape[0], (t[(t.sym==s)&(t.date>=SPLIT)]).shape[0], f"avg {t[t.sym==s].r.mean()*1e4:.0f}bps")
print(" by month (sum of trade %):"); print((t.groupby(t.date.str[:7]).r.agg(['count','sum'])*[1,100]).round(1).T.to_string())
print(" distinct dates:", t.date.nunique(), "  top 5 days share of total P&L:", round(t.groupby('date').r.sum().nlargest(5).sum()/t.r.sum(),2))
print("\nGAP AND GO: threshold sweep")
for thr in [0.003,0.005,0.01,0.02]:
    t=run(gap_trade,dict(thr=thr,mode="go")); a,b=t[t.date<SPLIT],t[t.date>=SPLIT]
    print(f"  thr={thr:.1%}: train n={len(a):>3} avg={a.r.mean()*1e4:6.1f}bps t={tstat(a.r):5.2f} | test n={len(b):>3} avg={b.r.mean()*1e4:6.1f}bps t={tstat(b.r):5.2f}")
