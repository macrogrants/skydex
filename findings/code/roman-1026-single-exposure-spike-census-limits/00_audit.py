import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Bucket census for program 1026 (audit-first; RULES.md sec.1). 1 worker.
import sys, re, json, collections
sys.path.insert(0,"code")
from s3util import ls
prog="1026"; out={}
for lvl in ("L2","L3","L4"):
    pre,keys=ls(f"roman/public/{prog}/{lvl}/")
    exps=collections.Counter()
    for k,_,_ in keys:
        m=re.search(r"/(r\d{5}\d+_\d{4})_",k)
        if m: exps[m.group(1)]+=1
    out[lvl]={"n_keys":len(keys),
      "filter_counts":dict(collections.Counter(m.group(1) for k,_,_ in keys for m in [re.search(r"_(f\d+|grism|prism)_",k)] if m)),
      "n_exposure_ids":len(exps),"exposure_ids":sorted(exps),
      "sample":[k for k,_,_ in keys[:3]]}
    print(lvl,out[lvl]["n_keys"],out[lvl]["filter_counts"],"exposures",len(exps),sorted(exps)[:5],flush=True)
os.makedirs("work/muse_1026flare/results",exist_ok=True)
json.dump(out,open("work/muse_1026flare/results/audit_1026.json","w"),indent=1)
print("AUDIT DONE")
