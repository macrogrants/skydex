import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1061crosstalk")+os.sep; os.makedirs(W,exist_ok=True)
INV=os.path.join(ROOT,"data","index","exposures_1061.csv")
E=pd.read_csv(INV)
E=E[E.quality=="OK"].sort_values("mjd_mid").reset_index(drop=True)
IMG=["F062","F106","F146","F158","F213"]
rows=[]
for filt in IMG:
    g=E[E.filt==filt].reset_index(drop=True)
    idx=sorted(set(int(round(v)) for v in np.linspace(0,len(g)-1,4)))
    for si,ii in enumerate(idx):
        r=g.iloc[ii].copy(); r["sel_idx"]=si; r["half"]="early" if si<2 else "late"; r["filt_l"]=filt.lower()
        rows.append(r)
S=pd.DataFrame(rows).sort_values("mjd_mid").reset_index(drop=True)
S.to_csv(W+"exposures_sample.csv",index=False)
lines=[f"inventory_exposures={len(E)} by_filter={E.groupby('filt').size().to_dict()}",
 f"selected_exposures={len(S)} (expected 20) filters={S.groupby('filt').size().to_dict()}",
 f"sel_idx={sorted(S.sel_idx.unique())} half={S.groupby('half').size().to_dict()} exptimes={S.groupby(['filt','exptime']).size().to_dict()}",
 f"detector_exposures_expected={len(S)*18} dates {S.start.min()} .. {S.start.max()}",
 "selected: "+", ".join(f"{r.exp}/{r.filt_l}/sel{r.sel_idx}" for r in S.itertuples())]
open(W+"manifest_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("DONE manifest")
