import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, collections
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1007crosstalk")+os.sep; os.makedirs(W,exist_ok=True)
INV=os.path.join(ROOT,"work","muse_1007persistence","exposures_1007_full.csv")
if not os.path.exists(INV): raise SystemExit("FAIL: read-only inventory absent: "+INV)
E=pd.read_csv(INV)
E=E[E.quality=="OK"].sort_values("mjd_mid").reset_index(drop=True)
sel_idx=[0,5,11,16]
rows=[]
for filt,g in E.groupby("filt"):
    visits=list(dict.fromkeys(g.visit))  # chronological, g sorted by mjd
    assert len(visits)==17, (filt,len(visits))
    for pi in sel_idx:
        v=visits[pi]
        r=g[(g.visit==v)&(g.repeat==2)]
        assert len(r)==1,(filt,pi,len(r))
        r=r.iloc[0].copy(); r["pointing_idx"]=pi; r["pointing_subset"]="early" if pi in (0,5) else "late"
        rows.append(r)
S=pd.DataFrame(rows).sort_values("mjd_mid").reset_index(drop=True)
S.to_csv(W+"exposures_sample.csv",index=False)
lines=[f"inventory_exposures={len(E)} visits_per_filter={E.groupby('filt').visit.nunique().to_dict()}",
 f"selected_exposures={len(S)} (expected 32) filters={S.groupby('filt').size().to_dict()}",
 f"pointing_idx={sorted(S.pointing_idx.unique())} repeats={sorted(S.repeat.unique())} exptimes={S.groupby(['filt','exptime']).size().to_dict()}",
 f"detector_exposures_expected={len(S)*18} dates {S.start.min()} .. {S.start.max()}"]
open(W+"manifest_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("DONE manifest")
