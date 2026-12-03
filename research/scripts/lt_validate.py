exec(open("./lt_engine.py").read())
for real, sim in [("TQQQ", "QQQ3x"), ("UPRO", "SPY3x")]:
    st = C[real].first_valid_index()
    a = mstats(R[real].fillna(0), st); b = mstats(R[sim], st)
    print(f"{real} real: CAGR {a['CAGR']:.1%} DD {a['MaxDD']:.1%}   my sim {sim}: CAGR {b['CAGR']:.1%} DD {b['MaxDD']:.1%}   daily corr {R[real].corr(R[sim]):.3f}")
