import json, glob, csv, os
D="/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/"
OUT="./data/"
rows={"day":{}, "5minute":{}}
for f in glob.glob(D+"mcp-agent-get_equity_historicals-*.txt"):
    d=json.load(open(f))
    for r in d["data"]["results"]:
        iv=r["interval"]
        for b in r["bars"]:
            if b.get("interpolated"): continue
            rows[iv][(r["symbol"],b["begins_at"])]=(b["open_price"],b["high_price"],b["low_price"],b["close_price"],b["volume"])
for iv,m in rows.items():
    with open(OUT+iv+".csv","w") as fh:
        w=csv.writer(fh); w.writerow(["symbol","t","o","h","l","c","v"])
        for (s,t),v in sorted(m.items()): w.writerow([s,t,*v])
    syms={}
    for (s,t) in m: syms.setdefault(s,[]).append(t)
    for s,ts in sorted(syms.items()): print(iv,s,len(ts),min(ts)[:10],max(ts)[:10])
