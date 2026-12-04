import urllib.request, zipfile, io, pandas as pd, time, os
UA={'User-Agent':'research-script contact@example.com'}
out=[]
for y in range(2006,2027):
    for q in range(1,5):
        f=f"ext/sec/{y}q{q}.zip"
        if not os.path.exists(f):
            u=f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip"
            try: b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=180).read()
            except Exception as e: print(y,q,"skip",e); continue
        else: b=open(f,"rb").read()
        z=zipfile.ZipFile(io.BytesIO(b))
        S=pd.read_csv(z.open("SUBMISSION.tsv"),sep="\t",usecols=["ACCESSION_NUMBER","FILING_DATE","ISSUERTRADINGSYMBOL","DOCUMENT_TYPE"],dtype=str)
        T=pd.read_csv(z.open("NONDERIV_TRANS.tsv"),sep="\t",usecols=["ACCESSION_NUMBER","TRANS_DATE","TRANS_CODE","TRANS_SHARES","TRANS_PRICEPERSHARE"],dtype=str)
        O=pd.read_csv(z.open("REPORTINGOWNER.tsv"),sep="\t",usecols=["ACCESSION_NUMBER","RPTOWNERCIK","RPTOWNER_RELATIONSHIP"],dtype=str).drop_duplicates("ACCESSION_NUMBER")
        T=T[T.TRANS_CODE.isin(["P","S"])]
        T["val"]=pd.to_numeric(T.TRANS_SHARES,errors="coerce")*pd.to_numeric(T.TRANS_PRICEPERSHARE,errors="coerce")
        g=T.groupby(["ACCESSION_NUMBER","TRANS_CODE"]).val.sum().reset_index()
        g=g.merge(S,on="ACCESSION_NUMBER").merge(O,on="ACCESSION_NUMBER",how="left")
        g=g[g.DOCUMENT_TYPE.str.startswith("4")]
        out.append(g[["FILING_DATE","ISSUERTRADINGSYMBOL","RPTOWNERCIK","RPTOWNER_RELATIONSHIP","TRANS_CODE","val"]])
        print(y,q,len(g),flush=True)
        if os.path.exists(f): os.remove(f)
        time.sleep(0.3)
A=pd.concat(out); A["FILING_DATE"]=pd.to_datetime(A.FILING_DATE,format="%d-%b-%Y",errors="coerce")
A.to_pickle("ext/sec/insider_PS.pkl"); print("rows",len(A))
