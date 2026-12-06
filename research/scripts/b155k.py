"""Batch 155 check: the boom sleeve with top-2 and top-5. Run from research/: python3 scripts/b155k.py"""
src=open("scripts/b155.py").read().split("E=[(")[0]; exec(src)
def cg(r): e=(1+r).cumprod(); y=len(r)/252; return e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max()
for K in (2,5):
    s,x,pk=sleeve(K); bench=pd.Series(x.values*mk+(1-x.values)*rfv,index=idx)
    print(f"top-{K}: "+"  ".join(f"{a}-{b[2:]} {cg(s[a:b])[0]:5.1%} vs {cg(bench[a:b])[0]:5.1%}" for a,b in [("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1950","2026")]),flush=True)
