import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1043crosstalk")+os.sep; os.makedirs(W,exist_ok=True)
INV=os.path.join(ROOT,"work","muse_1043persistence","inventory.csv")
if not os.path.exists(INV): raise SystemExit("FAIL: read-only inventory absent: "+INV)
E=pd.read_csv(INV)
E=E[E.med_ra.between(294.0,294.8)&E.med_dec.between(46.0,46.9)].copy()
def epoch(d):
    return "E1" if d<="2026-10-08" else ("E2" if d<="2026-11-06" else "E3")
E["epoch"]=E.date.map(epoch)
rows=[]
for (ep,filt),g in E.groupby(["epoch","filt"]):
    g=g.sort_values("mjd_mid").reset_index(drop=True)
    for ii in [0,len(g)//2]:
        r=g.iloc[ii].copy(); r["sel_idx"]=ii; r["epoch_n"]=len(g); rows.append(r)
S=pd.DataFrame(rows).sort_values("mjd_mid").reset_index(drop=True)
S.to_csv(W+"exposures_sample.csv",index=False)
lines=[f"inventory_mainpointing={len(E)} by_epoch_filt={E.groupby(['epoch','filt']).size().to_dict()}",
 f"selected={len(S)} (expected 12) by_epoch={S.groupby('epoch').size().to_dict()} by_filt={S.groupby('filt').size().to_dict()}",
 f"detector_exposures_expected={len(S)*18} dates {S.date.min()} .. {S.date.max()}"]
for r in S.itertuples(): lines.append(f"  {r.epoch} {r.filt} idx={r.sel_idx}/{r.epoch_n} {r.exp} {r.date}")
open(W+"manifest_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("DONE manifest")
