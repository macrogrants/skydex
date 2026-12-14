import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_commissioningcrosstalk")+os.sep
T=pd.read_csv(W+"targets.csv")
bright=T[T["sample"]=="bright"]
fails=0
logp=W+"select.log"
if os.path.exists(logp):
    fails=sum(1 for l in open(logp) if l.startswith("FAIL"))
lines=[f"n_targets={len(T)} by_sample={T.groupby('sample').size().to_dict()}",
 f"by_prog_sample={ {str(k):int(v) for k,v in T.groupby(['prog','sample']).size().items()} }",
 f"by_filter={ {str(k):int(v) for k,v in T.groupby(['filt','sample']).size().items()} }",
 f"bright_by_prog_det={ {str(k):int(v) for k,v in bright.groupby(['prog','src_det']).size().items()} }",
 f"bright_saturated_cat={int(bright.saturated_cat.sum())} of {len(bright)}",
 f"failures_in_select_log={fails} (summary regenerated after Amendment A2 crash; targets.csv/cats.csv.gz were complete before the crash)"]
open(W+"select_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("DONE 02b summary")
