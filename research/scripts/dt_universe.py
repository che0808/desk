import pandas as pd, urllib.request, io, re
UA={"User-Agent":"Mozilla/5.0"}
h=urllib.request.urlopen(urllib.request.Request("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies",headers=UA),timeout=30).read().decode()
sp=pd.read_html(io.StringIO(h))[0]["Symbol"].str.replace(".","-").tolist()
print("sp500",len(sp))
try:
    u="https://www.ishares.com/us/products/239710/ishares-russell-2000-etf/1467271812596.ajax?fileType=csv&fileName=IWM_holdings&dataType=fund"
    t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode("utf-8","ignore")
    lines=t.splitlines(); i=[k for k,l in enumerate(lines) if l.startswith("Ticker")][0]
    df=pd.read_csv(io.StringIO("\n".join(lines[i:])))
    df=df[df["Asset Class"]=="Equity"]
    rs=[s for s in df["Ticker"].astype(str) if re.fullmatch(r"[A-Z]{1,5}",s)]
    print("r2000",len(rs))
except Exception as e: print("iwm fail",e); rs=[]
pd.Series(sp).to_csv("ext/dt/sp500.csv",index=False); pd.Series(rs).to_csv("ext/dt/r2000.csv",index=False)
