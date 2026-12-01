import json, urllib.request, concurrent.futures as cf, time, os
START=1788220800  # 2026-09-02 00:00 UTC
END=1796083200    # 2026-11-30 00:00 UTC
out={}
if os.path.exists("ptb.json"): out=json.load(open("ptb.json"))
def get(ts):
    if str(ts) in out: return
    for k in range(4):
        try:
            e=json.load(urllib.request.urlopen(urllib.request.Request(f"https://gamma-api.polymarket.com/events?slug=btc-updown-5m-{ts}",headers={"User-Agent":"bt/1.0"}),timeout=30))
            md=(e[0].get("eventMetadata") or {}) if e else {}
            out[str(ts)]=[md.get("priceToBeat"),md.get("finalPrice")]; return
        except Exception: time.sleep(1+k)
ts=list(range(START,END,300))[::2]   # every other 5-min window (~13k)
with cf.ThreadPoolExecutor(16) as ex: list(ex.map(get,ts))
json.dump(out,open("ptb.json","w")); print(len(out),"windows;",sum(1 for v in out.values() if v[0]),"with priceToBeat;",sum(1 for v in out.values() if v[1]),"with finalPrice")
