import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import pandas as pd
calls=pd.read_csv("work/muse_ringgal/inject_calls.csv")  # code,call_clear (1/0) recorded from blind viewing BEFORE truth opened
truth=pd.read_csv("work/muse_ringgal/inject_truth_secret.csv")
m=truth.merge(calls,on="code",how="left")
m.to_csv("work/muse_ringgal/inject_scored.csv",index=False)
tp=int(((m.call_clear==1)&(m.kind=="ring")).sum()); fn=int(((m.call_clear!=1)&(m.kind=="ring")).sum())
fp=int(((m.call_clear==1)&(m.kind=="smooth")).sum()); tn=int(((m.call_clear!=1)&(m.kind=="smooth")).sum())
print(f"injections: ring recovered {tp}/6, smooth false-clear {fp}/6 (TP={tp} FN={fn} FP={fp} TN={tn})")
print(m.to_string(index=False))
