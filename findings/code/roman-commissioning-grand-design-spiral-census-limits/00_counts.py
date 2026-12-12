"""Step-zero catalogue counts for the FROZEN muse_spiral parent cuts (RULES.md 2026-12-12).
Catalogue only: aggregate parent counts per field, no ranked row taken, no pixel seen.
usage: 00_counts.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
out=[]
for prog in ["1049","1062","1084"]:
    G=pd.read_parquet("work/muse_mergers/parent_%s.parquet"%prog)
    m=(G.m158>=18.0)&(G.m158<=23.0)&(G.sn08>=20)&(G.extf>0.5)&(G.ellipticity<=0.40)&(G.semimajor>=0.80)&(G.semimajor<=3.0)&(G.r50>=0.35)&(G.nn_distance>=3.0)&(G.psf_flags==0)&(G.nrows>=3)&(G.nvis>=2)
    P=G[m]
    out.append(dict(prog=prog,mergers_parent=len(G),spiral_parent=len(P),
                    med_m158=float(P.m158.median()),med_semimajor=float(P.semimajor.median()),
                    med_ell=float(P.ellipticity.median()),med_r50=float(P.r50.median()),
                    med_sn08=float(P.sn08.median()),n_top20_feasible=int(len(P)>=20)))
    print(out[-1], flush=True)
pd.DataFrame(out).to_csv("work/muse_spiral/counts.csv",index=False)
open("work/muse_spiral/counts.json","w").write(json.dumps(out,indent=1))
