"""Per-indicator stats for the app's Signals board: thresholds (year 1) and what BTC did next (year 1 and year 2)."""
import numpy as np, json
src = open("/home/user/atlas/lab.py").read().split("# ---------- masks")[0]
exec(src)
PICK = {
 "Bret5": "5-min move", "Bret15": "15-min move", "Bret60": "1-hour move", "Bret240": "4-hour move", "Bret1440": "24-hour move",
 "Brsi15": "RSI (15)", "Brsi60": "RSI (60)", "Brsi240": "RSI (240)",
 "Bsma20": "vs 20-min average", "Bsma60": "vs 1-hour average", "Bsma240": "vs 4-hour average",
 "Bema20": "vs 20-min EMA", "Bema60": "vs 1-hour EMA",
 "Bbb20": "Bollinger (20)", "Bbb60": "Bollinger (60)",
 "Bstoch15": "Stochastic (15)", "Bstoch60": "Stochastic (60)", "Bcci20": "CCI (20)",
 "Bmacd12_26_9": "MACD (12,26,9)", "Bemax15_60": "EMA 15 vs 60", "Bemax60_240": "EMA 60 vs 240",
 "Bvr15_240": "Volatility 15m vs 4h", "Bvolz60": "Volume vs normal (1h)", "Btaker15": "Taker buying (15m)", "Btaker60": "Taker buying (1h)",
 "Bstreak": "Up/down streak", "Bbrkup60": "At 1-hour high", "Bbrkdn60": "At 1-hour low", "Bstoch240": "Position in 4-hour range",
 "Eret15": "ETH 15-min move", "Sret15": "SOL 15-min move", "Erel60": "ETH vs BTC (1h)",
 "FBoi3": "Open interest change (15m)", "FBlsr": "Long/short ratio", "FBtkr": "Futures taker ratio",
}
out = {}
for k, label in PICK.items():
    if k not in names: continue
    col = X[:, names.index(k)]; ok = np.isfinite(col)
    v1 = col[y1 & ok]; uniq = np.unique(v1)
    rec = {"label": label}
    if len(uniq) <= 3:
        for H, yv in Y.items():
            m1 = y1 & ok & (col == 1); m2 = y2 & ok & (col == 1)
            rec[H] = {"on": {"y1": float(yv[m1].mean()), "y2": float(yv[m2].mean()), "n2": int(m2.sum())}}
        rec["flag"] = True
    else:
        lo, hi = float(np.quantile(v1, 0.10)), float(np.quantile(v1, 0.90)); rec["p10"], rec["p90"] = lo, hi
        for H, yv in Y.items():
            r = {}
            for tail, m in (("low", col <= lo), ("high", col >= hi), ("mid", (col > lo) & (col < hi))):
                m1 = y1 & ok & m; m2 = y2 & ok & m; r[tail] = {"y1": float(yv[m1].mean()), "y2": float(yv[m2].mean()), "n2": int(m2.sum())}
            rec[H] = r
    out[k] = rec
json.dump(out, open("/home/user/desk/signals.json", "w"), separators=(",", ":"))
print(len(out), "indicators exported")
for k, r in list(out.items())[:8]:
    if "low" in r.get("15m", {}): print(f"  {r['label']:24} bottom10%: next 15m up {100*r['15m']['low']['y2']:.1f}% | top10%: {100*r['15m']['high']['y2']:.1f}% (year 2)")
