import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Skydex (existing index, 10 arcsec) + DESI nearest checks for highlighted.
Frozen in RULES.md. No rebuild, no pixel check (catalogue census)."""
import warnings, subprocess, sys
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
H=pd.read_csv("work/muse_voidpz/highlighted.csv")
D=pd.read_csv("work/highz/spec/field_redshifts_desi.csv")
dra=D.mean_fiber_ra.values; ddec=D.mean_fiber_dec.values
cosd=np.cos(np.radians(73.2))
tree=cKDTree(np.column_stack([dra*cosd,ddec]))
rows=[]
for _,r in H.iterrows():
    q=np.array([r.ra*cosd,r.dec]); dist,idx=tree.query(q,k=1)
    sep=float(dist*3600.0)
    rows.append(dict(hid=r.hid,ra=r.ra,dec=r.dec,desi_sep_arcsec=sep,desi_z=float(D.z.values[idx]),
                     desi_spectype=str(D.spectype.values[idx])))
C=pd.DataFrame(rows)
# skydex via match.py --csv
H[["ra","dec","hid"]].to_csv("work/muse_voidpz/highlighted_coords.csv",index=False)
cmd=[sys.executable,"code/skydex/match.py","--csv","work/muse_voidpz/highlighted_coords.csv",
     "--ra-col","ra","--dec-col","dec","--id-col","hid","--radius","10",
     "--out","work/muse_voidpz/skydex_matches.csv"]
print(" ".join(cmd),flush=True)
res=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
open("work/muse_voidpz/skydex_match_log.txt","w").write(res.stdout+"\n"+res.stderr)
print("match exit",res.returncode,flush=True)
try:
    M=pd.read_csv("work/muse_voidpz/skydex_matches.csv"); n=len(M)
    print("skydex matches",n,flush=True)
    if n: print(M.head(20).to_string(),flush=True)
except Exception as e:
    print("skydex matches unreadable:",e,flush=True)
C.to_csv("work/muse_voidpz/desi_checks_highlighted.csv",index=False)
print(C.to_string(),flush=True)
