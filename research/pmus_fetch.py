import json, os, time, datetime as dt, urllib.request, concurrent.futures as cf, threading
G="https://gateway.polymarket.us"; OUT="pmus"; os.makedirs(OUT,exist_ok=True)
lock=threading.Lock(); last=[0.0]
def get(u):
    for k in range(5):
        with lock:
            w=0.06-(time.time()-last[0])
            if w>0: time.sleep(w)
            last[0]=time.time()
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"desk/1.0"}),timeout=30))
        except urllib.error.HTTPError as e:
            if e.code in (400,404): return None
            time.sleep(1+k)
        except Exception: time.sleep(1+k)
    return None
def one(st):
    fn=f"{OUT}/{st}.json"
    if os.path.exists(fn): return
    d=dt.datetime.utcfromtimestamp(st); slug=f"cpc-btc-updown-15m-{d:%Y-%m-%d-%H%M}z"
    h=get(f"{G}/v1/price-history?symbol={slug}&timestamp.startTimestamp={st-60}&timestamp.endTimestamp={st+900}&fidelity=1")
    s=get(f"{G}/v1/markets/{slug}/settlement")
    json.dump({"slug":slug,"hist":(h or {}).get("history",[]),"settle":(s or {}).get("settlement")},open(fn,"w"))
START=int(dt.datetime(2026,10,1,tzinfo=dt.timezone.utc).timestamp()); END=int(dt.datetime(2026,11,30,tzinfo=dt.timezone.utc).timestamp())
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(one,range(START,END,900)))
fs=os.listdir(OUT); ok=sum(1 for f in fs if json.load(open(f"{OUT}/{f}"))["hist"]); print(len(fs),"windows,",ok,"with price history")
