import numpy as np, glob, csv, datetime as dt
exec(open("futures.py").read().split("for sym in")[0])
sym="BTCUSDT"; mr=[]
for f in sorted(glob.glob(f"fut/{sym}-metrics-*.csv")):
    for r in csv.reader(open(f)):
        if not r or not r[0][:1].isdigit(): continue
        try: t=int(dt.datetime.fromisoformat(r[0]).replace(tzinfo=dt.timezone.utc).timestamp()); mr.append([t,float(r[2]),float(r[7]) if r[7] else np.nan])
        except: pass
M=np.array(mr); M=M[np.argsort(M[:,0])]; M=M[M[:,0]%300==0]; t=M[:,0].astype(np.int64)
perp=readcsv(f"fut/{sym}-perp-*.csv",[4]); pt=perp[:,0].astype(np.int64); pc=perp[:,1]
idx=np.searchsorted(pt,t); ok=(idx>=10)&(idx<len(pt)-10); t,M,idx=t[ok],M[ok],idx[ok]
doi=np.log(M[:,1]/np.concatenate([[np.nan],M[:-1,1]])); tk=np.log(M[:,2])
for name,x in (("OI change 5m",doi),("taker ratio 5m",tk)):
    for k0,k1,lab in ((-10,-5,"5-10 min BEFORE stamp"),(-5,0,"5 min BEFORE stamp"),(0,5,"5 min AFTER stamp"),(5,10,"5-10 min AFTER")):
        r=np.log(pc[idx+k1-1]/pc[idx+k0-1])
        print(f"{name:15} vs price move {lab:22}:", " | ".join(f"{q}: {np.corrcoef(x[m&np.isfinite(x)],r[m&np.isfinite(x)])[0,1]:+.3f}" for q,m in (("Nov24-Apr25",t<1745000000),("Apr25-Nov25",(t>=1745000000)&(t<1762000000)),("Nov25-Jun26",(t>=1762000000)&(t<1780000000)),("Jun26-Nov26",t>=1780000000))))
# where does the change happen? monthly corr of taker ratio with move AFTER stamp
print("month: corr(taker ratio, move 5 min AFTER stamp)")
mo=np.array([dt.datetime.utcfromtimestamp(x).strftime("%Y-%m") for x in t])
r=np.log(pc[idx+4]/pc[idx-1])
for m_ in sorted(set(mo)):
    s=(mo==m_)&np.isfinite(tk); print(f"  {m_}: {np.corrcoef(tk[s],r[s])[0,1]:+.2f}",end="")
print()
