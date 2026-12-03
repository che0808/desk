import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
exec(open("pool2.py").read().split("A=machine(M)")[0])
X=machine(M); spy=M["SPY buy&hold"]
sp=spike.reindex(X.index).fillna(False)
y=lambda s:(1+s).groupby(s.index.year).prod()-1
T=pd.DataFrame({"SPY":y(spy.reindex(X.index)),"Machine":y(X["machine"]),"Machine+oil 1.5x":y(X["machine+oil 1.5x"]),"months in cash (oil)":sp.groupby(sp.index.year).sum()})
print(T.loc[2014:].to_string(formatters={c:"{:+.0%}".format for c in T.columns[:3]}))
print("\n2026 by month:"); print(pd.DataFrame({"SPY":spy.reindex(X.index),"Machine+oil":X["machine+oil 1.5x"],"oil spike->cash":sp}).loc["2026"].to_string(formatters={"SPY":"{:+.1%}".format,"Machine+oil":"{:+.1%}".format}))
