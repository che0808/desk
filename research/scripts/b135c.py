exec(open("b135.py").read().split('for vn,boost,cap in [("B",False,2.0),("C",True,2.5)]:')[0])
import pickle
out={}
for vn,boost,cap in [("B",False,2.0),("C",True,2.5)]:
    D2=D2o.copy(); emb2=dict(emb2o)
    for c in liquid:
        L=3 if (boost and c in spyqqq) else 2; D2[c]=lx(c,L); emb2[c]=L
    LOG.clear(); sim2(Dm=D2,embm=emb2,reb=[min(n-2,max(261,i)) for i in me],lev=1.5,effcap=cap,brk=(20,0.25),oil_now=True)
    out[vn]=pd.DataFrame(LOG,columns=["d","lvt","capx"]).set_index("d")
pickle.dump(out,open("ext/b135_log.pkl","wb")); print("saved")
