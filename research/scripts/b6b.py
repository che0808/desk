exec(open("b6.py").read().split('print("=== baseline')[0])
V=VIX
show("core+BTC",pd.Series(0.0,index=idx))
ov,e=build(vehicle=True); show("+ trio via SSO/QLD (cap .5)",ov,e)
for k in [17,20,24]:
    sc=(V>k).astype(float)*0.5+0.5   # full size when VIX>k, half size otherwise; cap unchanged
    ov,e=build(vehicle=True,scale=sc); show(f"+ trio via 2x funds, half size when VIX<={k}",ov,e)
    sc=(V>k).astype(float)             # trade only when VIX>k
    ov,e=build(vehicle=True,scale=sc); show(f"+ trio via 2x funds, ONLY when VIX>{k}",ov,e)
