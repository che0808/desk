import json, glob, pandas as pd, numpy as np
TR = "/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/"
rows = []
for f in glob.glob(TR + "mcp-agent-get_equity_historicals-17963161*.txt"):
    for r in json.load(open(f))["data"]["results"]:
        for b in r["bars"]:
            if b.get("interpolated"): continue
            rows.append((r["symbol"], b["begins_at"][:10], float(b["open_price"]), float(b["close_price"])))
N = pd.DataFrame(rows, columns=["symbol", "d", "o", "c"])
old = pd.read_csv("data/day.csv"); old["d"] = old.t.str[:10]; old = old[["symbol", "d", "o", "c"]]
A = pd.concat([N, old]).drop_duplicates(["symbol", "d"], keep="last")
C = A.pivot(index="d", columns="symbol", values="c").sort_index(); C.index = pd.to_datetime(C.index)
# check joins / bad prints
r = C.pct_change(fill_method=None)
big = r[(r.abs() > 0.25)].stack()
print("moves >25%:\n", big.to_string()[:2000])
print(C.apply(lambda s: s.first_valid_index()).dt.date.to_string())
C.to_csv("data/long_close.csv")
