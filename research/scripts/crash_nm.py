exec(open("dmach.py").read())
me=[dates.get_loc(d) for d in pd.Series(dates,index=dates).groupby(dates.to_period("M")).last() if dates.get_loc(d)>260]
cols=list(D.columns)
emb={c:(3 if ("3x" in c or "HFEA" in c) else 2 if ("2x" in c) else 1.5 if "vol-target" in c else 1) for c in cols}
D2=D.copy()
for c in cols:
    if emb[c]==3: D2[c]=(2/3)*D[c]+(1/3)*cs   # 3x -> ~2x version of same strategy
emb2={c:(2 if emb[c]==3 else emb[c]) for c in cols}
def sim(Dm,embm,lev=1.0,vt=0.30,reb=me,cost=0.001,brk=None,effcap=None):
    V=Dm.values; av=~np.isnan(V); ev=np.array([embm[c] for c in cols]); reb=set(reb)
    h=np.zeros(V.shape[1]); u=np.zeros_like(h); ucash=1.0; ueq=1.0; loan=0.0; cp=1.0; eq=1.0; out=np.zeros(n); mret=[]; hist=[1.0]; halted=False
    for i in range(1,n):
        r=np.nan_to_num(V[i]); h=h*(1+r); u=u*(1+r); ucash*=1+csv[i]; cp*=1+csv[i]; loan*=1+csv[i]+SPREAD/252
        new=h.sum()+cp-loan
        if new<=0: out[i]=-1; out[i+1:]=0; break
        out[i]=new/eq-1; eq=new; hist.append(eq)
        if brk and not halted and h.sum()>0:
            N,X=brk
            if eq/max(hist[-N-1:])-1<-X:   # circuit breaker: sell everything to cash until next rebalance
                cp=eq-0.0005*h.sum(); h[:]=0; loan=0.0; halted=True
        if i in reb:
            halted=False
            un=u.sum()+ucash
            if u.sum()>0: mret.append(un/ueq-1)
            live=[j for j in range(V.shape[1]) if av[i-63:i,j].all()]
            m=np.prod(1+V[i-63:i,live],axis=0)-1; top=[live[j] for j in np.argsort(-m)[:5]]
            w=np.zeros_like(h); w[live]=0.5/len(live); w[top]+=0.1
            pr=np.array(mret[-12:]); s=pr.std()*np.sqrt(12) if len(pr)>=4 else 0
            Lvt=min(2.0,vt/s) if s>0 else 1.0
            tot=0.0 if spd[min(i+1,n-1)] else Lvt*lev
            if effcap: tot=min(tot,effcap/max(1e-9,(w*ev).sum()))
            tot=min(tot,MAXTOT)
            u=w.copy(); ucash=1-w.sum(); ueq=1.0
            target=w*eq*tot; c=np.abs(target-h).sum()*cost
            h=target; loan=max(0.0,target.sum()-eq); cp=max(0.0,eq-target.sum())-c
    return pd.Series(out,index=dates)
def evalcfg(nm,**kw):
    R=[]; eqs=[]
    for o in range(-10,11,2):
        s=sim(reb=[min(n-2,max(261,i+o)) for i in me],**kw); a=met(s,"2002","2013"); b=met(s,"2014","2026-11"); R.append((a[0],a[1],b[0],b[1]))
    tr=[]
    for o in (-15,-10,-5,0):
        tr.append((1+sim(reb=[min(n-2,max(261,i+o)) for i in me],**kw)).cumprod())
    t=(sum(tr)/4).pct_change().fillna(0); ta=met(t,"2002","2013"); tb=met(t,"2014","2026-11")
    R=np.array(R)
    print(f"{nm:44s} | all rebal days 14-26: median {np.median(R[:,2]):5.1%} worst {R[:,2].min():6.1%} DDworst {R[:,3].max():3.0%} | 4 tranches: 02-13 {ta[0]:5.1%}/DD{ta[1]:3.0%} 14-26 {tb[0]:5.1%}/DD{tb[1]:3.0%}",flush=True)
evalcfg("BASE 1.0x + oil (3x funds)",Dm=D,embm=emb)
evalcfg("2x funds instead of 3x, 1.0x",Dm=D2,embm=emb2)
evalcfg("2x funds, 1.25x",Dm=D2,embm=emb2,lev=1.25)
for N,X in [(5,0.10),(5,0.15),(10,0.15),(10,0.20),(20,0.20)]:
    evalcfg(f"breaker: -{X:.0%} in {N}d -> cash, 3x funds",Dm=D,embm=emb,brk=(N,X))
for N,X in [(5,0.10),(10,0.15)]:
    evalcfg(f"breaker -{X:.0%}/{N}d + 2x funds",Dm=D2,embm=emb2,brk=(N,X))
for cap in [1.5,2.0,2.5]:
    evalcfg(f"total exposure cap {cap}x (3x funds)",Dm=D,embm=emb,effcap=cap)
evalcfg("2x funds + cap 2x + breaker -15%/10d, 1.25x",Dm=D2,embm=emb2,lev=1.25,effcap=2.0,brk=(10,0.15))
