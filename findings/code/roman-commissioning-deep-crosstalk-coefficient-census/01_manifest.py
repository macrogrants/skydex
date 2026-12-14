import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_commissioningcrosstalk")+os.sep; os.makedirs(W,exist_ok=True)
K={"1049":{"F062":5,"F158":5},
   "1062":{"F062":2,"F087":2,"F106":2,"F129":2,"F158":2,"F184":2},
   "1084":{"F087":2,"F106":3,"F129":3,"F158":7,"F184":5}}
rows=[]; inv={}
for prog,kmap in K.items():
    E=pd.read_csv(os.path.join(ROOT,"data","index",f"exposures_{prog}.csv"))
    E=E[E.quality=="OK"].sort_values("mjd_mid").reset_index(drop=True)
    inv[prog]=len(E)
    for filt,k in kmap.items():
        g=E[E.filt==filt].reset_index(drop=True)
        idx=sorted(set(int(round(v)) for v in np.linspace(0,len(g)-1,k)))
        for j in idx:
            r=g.iloc[j].copy(); r["prog"]=prog; r["filt_idx"]=j; r["filt_n"]=len(g); r["k_sel"]=k
            rows.append(r)
S=pd.DataFrame(rows).sort_values(["mjd_mid","prog"]).reset_index(drop=True)
S.to_csv(W+"exposures_sample.csv",index=False)
lines=[f"inventory_exposures={inv}",
 f"selected_exposures={len(S)} (expected 42) by_prog={S.groupby('prog').size().to_dict()}",
 f"by_prog_filt={ {str(k):int(v) for k,v in S.groupby(['prog','filt']).size().items()} }",
 f"detector_exposures_expected={len(S)*18} dates {S.start.min()} .. {S.start.max()}",
 f"exptimes={S.groupby(['prog','filt','exptime']).size().to_dict()}"]
open(W+"manifest_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("DONE manifest")
