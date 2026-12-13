"""Rotated (180) and mirrored (L-R flip) invariance controls on real stamps + synthetics.
Rotated stamps must give the same A by construction (RULES.md); this is a code sanity check.
usage: 03_controls.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys; sys.path.insert(0,"code/muse_galasym")
import numpy as np, pandas as pd
from asym import measure_A
M=pd.read_csv("work/muse_galasym/measure.csv",dtype={"prog":str})
rows=[]
for r in M[M.status=="OK"].itertuples():
    z=np.load(f"work/muse_galasym/stamps/{r.code}.npz"); st=z["s_f158"]
    rot=measure_A(st[::-1,::-1].copy(),float(r.r50))
    mir=measure_A(st[:,::-1].copy(),float(r.r50))
    rows.append(dict(code=r.code,prog=r.prog,A=float(r.A),A_rot=float(rot["A"]),A_mir=float(mir["A"]),
        Araw=float(r.A_raw),Araw_rot=float(rot["A_raw"]),Araw_mir=float(mir["A_raw"]),
        d_rot=abs(float(r.A)-float(rot["A"])),d_mir=abs(float(r.A)-float(mir["A"])),
        d_rot_raw=abs(float(r.A_raw)-float(rot["A_raw"])),d_mir_raw=abs(float(r.A_raw)-float(mir["A_raw"]))))
C=pd.DataFrame(rows); C.to_csv("work/muse_galasym/controls.csv",index=False)
lines=[f"n={len(C)} OK stamps",
 f"max |A-A_rot180| = {C.d_rot.max():.3e}  median {C.d_rot.median():.3e}",
 f"max |A-A_mirror| = {C.d_mir.max():.3e}  median {C.d_mir.median():.3e}",
 f"max |Araw-Araw_rot180| = {C.d_rot_raw.max():.3e}",
 f"max |Araw-Araw_mirror| = {C.d_mir_raw.max():.3e}",
 "Rotated stamps give the same A by construction (180-deg comparison, symmetric centroid search and symmetric offset-aperture set); the check verifies the code, it is not a false-positive control."]
open("work/muse_galasym/controls.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
