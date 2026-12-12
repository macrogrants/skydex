import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import pandas as pd
calls=pd.read_csv("work/muse_ringgal/inject2_calls.csv")
truth=pd.read_csv("work/muse_ringgal/inject2_truth_secret.csv")
m=truth.merge(calls,on="code",how="left"); m.to_csv("work/muse_ringgal/inject2_scored.csv",index=False)
tp=int(((m.call_clear==1)&(m.kind=="ring")).sum()); fp=int(((m.call_clear==1)&(m.kind=="smooth")).sum())
print(f"injection v2: ring recovered {tp}/6, smooth false-clear {fp}/6"); print(m.to_string(index=False))
