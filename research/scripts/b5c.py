exec(open("b5b.py").read().split('print("=== BTC funding')[0])
fu=pd.read_csv("ext/b5/btc_funding.csv"); fu["t"]=pd.to_datetime(fu.fundingTime,unit="ms"); fr=fu.set_index("t").fundingRate.astype(float).resample("D").sum()
bp=F["BTC-USD"]["adj"]
def sleeve(crowd_th=None,neg_add=0.0,win=30):
    p=bp.dropna(); r=p.pct_change(); c=cf.reindex(p.index).ffill().fillna(0.0001)
    w=sum((p>p.rolling(k).mean()).astype(float) for k in (20,50,100))/3
    a=fr.rolling(win).mean().reindex(p.index)*365
    if crowd_th is not None: w=w.where(~(a>crowd_th),0.0)
    if neg_add: w=(w+neg_add*(a<0)).clip(upper=1.0+neg_add)
    x=(1+(w.shift(1)*r+(1-w.shift(1))*c-(w.shift(1)-1).clip(lower=0)*0.005/365-w.diff().abs()*0.002)).cumprod()
    return x.reindex(idx,method="ffill").pct_change().fillna(0)
def rep3(nm,s):
    m=mix(core_full.reindex(idx).fillna(0),s,0.3)
    A=m2(m,"2019-10","2022"); B=m2(m,"2023","2026-11"); C=m2(m,"2015","2026-11")
    print(f"{nm:52s} 19-22 {A[0]:5.1%}/DD{A[1]:3.0%}  23-26 {B[0]:5.1%}/DD{B[1]:3.0%}  15-26 {C[0]:5.1%}/DD{C[1]:3.0%} ratio {C[0]/C[1]:.2f}",flush=True)
rep3("chosen (BTC trend sleeve as is)",sleeve())
for th in [0.15,0.20,0.25,0.30]:
    for win in [14,30]:
        rep3(f"sleeve to cash when {win}d funding > {th:.0%}/yr",sleeve(th,win=win))
for add in [0.5,1.0]:
    rep3(f"extra +{add}x BTC when 30d funding < 0",sleeve(neg_add=add))
rep3("both: cash >20% & +0.5x when <0 (30d)",sleeve(0.20,0.5))
print("=== VIX backwardation (VIX > VIX3M) -> core to cash next day ===")
v3=VIX3.reindex(VIX.index); on=(~(VIX>v3)).astype(float).where(v3.notna(),1.0)
f,tin=filt(core_full,on)
for a,b in [("2007","2014"),("2015","2026-11")]:
    x=m2(f,a,b); y=m2(core_full,a,b); print(f"  {a}-{b}: gated {x[0]:5.1%}/DD{x[1]:3.0%} vs core {y[0]:5.1%}/DD{y[1]:3.0%} (in market {tin:.0%})")
