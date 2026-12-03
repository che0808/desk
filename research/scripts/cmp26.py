import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
exec(open("pool2.py").read().split("A=machine(M)")[0])
X=machine(M)
s=pd.read_pickle("ext/realistic_base.pkl"); sm=(1+s).resample("ME").prod()-1
print(pd.DataFrame({"monthly model":X["machine+oil 1.5x"],"realistic daily":sm,"spike(monthly model)":spike.reindex(X.index)}).loc["2025-10":].to_string(float_format="{:+.1%}".format))
