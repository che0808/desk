import pandas as pd, numpy as np
C = pd.read_csv("data/long_close.csv", index_col=0, parse_dates=True)
for s in C.columns:
    x = C[s].copy()
    for _ in range(20):
        r = x / x.shift(1)
        bad = r[(r > 1.6) | (r < 0.62)].dropna()
        if bad.empty: break
        d = bad.index[0]; i = x.index.get_loc(d); ratio = bad.iloc[0]
        # toggle? next few days revert
        nxt = x.iloc[i:i+6] / x.iloc[i-1]
        rev = ((nxt > 0.8) & (nxt < 1.25)).iloc[1:]
        if rev.any():
            j = rev.idxmax(); x.loc[d:j] = np.nan; x.loc[d:j] = np.nan
            x = x.ffill(limit=10) if False else x
            x[x.index[i:x.index.get_loc(j)]] = np.nan
            x = x.interpolate(limit_area="inside")
        else:
            k = min([0.5, 1/3, 2, 3, 0.25, 4], key=lambda q: abs(np.log(ratio / q)))
            x.iloc[:i] = x.iloc[:i] * k
            print(f"{s}: split-fix on {d.date()} ratio {ratio:.3f} -> x{k:.3f}")
    C[s] = x
r = C.pct_change(fill_method=None).stack(); print("remaining >25% moves:", (r.abs() > 0.25).sum())
print(C.loc["2000-03-24", ["QQQ", "SPY", "XLK"]].to_string(), "\n", C.loc["2002-10-09", ["QQQ", "SPY", "XLK", "IWM"]].to_string())
C.to_csv("data/long_close_fixed.csv")
