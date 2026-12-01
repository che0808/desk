import os, io, zipfile, urllib.request, numpy as np, concurrent.futures as cf
SYMS=["BTCUSDT","ETHUSDT","SOLUSDT","XRPUSDT"]
MONTHS=[f"{y}-{m:02d}" for y in (2024,2025,2026) for m in range(1,13) if (y,m)>=(2024,11) and (y,m)<=(2026,10)]
def get(sym,mo):
    fn=f"raw/{sym}-1m-{mo}.npy"
    if os.path.exists(fn): return fn
    u=f"https://data.binance.vision/data/spot/monthly/klines/{sym}/1m/{sym}-1m-{mo}.zip"
    for k in range(4):
        try:
            b=urllib.request.urlopen(u,timeout=60).read(); z=zipfile.ZipFile(io.BytesIO(b)); txt=z.read(z.namelist()[0]).decode()
            rows=[l.split(",") for l in txt.strip().split("\n") if l and l[0].isdigit()]
            a=np.array([[int(r[0]) if len(r[0])<=13 else int(r[0])//1000, float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[5]),float(r[9])] for r in rows])
            a[:,0]=a[:,0]//1000 if a[0,0]>1e11 else a[:,0]
            np.save(fn,a); return fn
        except Exception as e: err=e
    return f"FAIL {sym} {mo} {err}"
with cf.ThreadPoolExecutor(8) as ex:
    res=list(ex.map(lambda a:get(*a),[(s,m) for s in SYMS for m in MONTHS]))
print(sum(1 for r in res if not str(r).startswith("FAIL")),"ok of",len(res)); [print(r) for r in res if str(r).startswith("FAIL")]
# November 2026 so far: daily files
