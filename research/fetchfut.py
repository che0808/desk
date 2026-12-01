import os, io, zipfile, urllib.request, datetime as dt, concurrent.futures as cf, csv
B="https://data.binance.vision/data/futures/um/"
def dl(u,fn):
    if os.path.exists(fn): return 1
    for k in range(4):
        try:
            b=urllib.request.urlopen(u,timeout=60).read(); z=zipfile.ZipFile(io.BytesIO(b)); open(fn,"wb").write(z.read(z.namelist()[0])); return 1
        except Exception as e: err=e
    return 0
jobs=[]
for sym in ("BTCUSDT","ETHUSDT"):
    d=dt.date(2024,11,1)
    while d<=dt.date(2026,11,29):
        jobs.append((f"{B}daily/metrics/{sym}/{sym}-metrics-{d}.zip",f"fut/{sym}-metrics-{d}.csv")); d+=dt.timedelta(days=1)
    for y in (2024,2025,2026):
        for m in range(1,13):
            if (y,m)<(2024,11) or (y,m)>(2026,10): continue
            mo=f"{y}-{m:02d}"
            jobs.append((f"{B}monthly/fundingRate/{sym}/{sym}-fundingRate-{mo}.zip",f"fut/{sym}-funding-{mo}.csv"))
            jobs.append((f"{B}monthly/premiumIndexKlines/{sym}/1m/{sym}-1m-{mo}.zip",f"fut/{sym}-premium-{mo}.csv"))
            jobs.append((f"{B}monthly/klines/{sym}/1m/{sym}-1m-{mo}.zip",f"fut/{sym}-perp-{mo}.csv"))
with cf.ThreadPoolExecutor(12) as ex: r=list(ex.map(lambda a:dl(*a),jobs))
print(sum(r),"of",len(r))
