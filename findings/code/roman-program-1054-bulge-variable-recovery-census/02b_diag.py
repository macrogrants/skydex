import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Nearest-Roman-star separation diagnostics per catalogue class.
Explains astrometry-limited classes (OGLE-OCVS lpv/o3lpv) versus
saturation/magnitude-limited classes. RULES 2026-12-12 addendum: diagnostic
only, no cut changes. Usage: 02b_diag.py"""
import glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); WORK=os.path.join(ROOT,"work","muse_bulgecross")
C0=np.cos(np.radians(-29.4))
def main():
    S=pd.concat([pd.read_csv(f,usecols=["ra","dec","mag"]) for f in sorted(glob.glob(os.path.join(ROOT,"work","bulge","varindex","f?_n2_wfi??.csv")))],ignore_index=True)
    t=cKDTree(np.c_[S.ra.values*C0,S.dec.values]*3600)
    rows=[]
    for fn in ("flagged_VSX.csv","flagged_VIVACE.csv","flagged_OGLE_OCVS.csv"):
        d=pd.read_csv(os.path.join(WORK,fn),low_memory=False)
        d=d[d.in_foot==True]
        for cls,sub in d.groupby("cls"):
            if len(sub)<20: continue
            dist,j=t.query(np.c_[sub.ra.values*C0,sub.dec.values]*3600,k=1)
            rows.append(dict(catalogue=str(sub.catalogue.iloc[0]),cls=str(cls),n_foot=int(len(sub)),
                frac_within_1as=float((dist<1).mean()),median_nearest_as=float(np.median(dist)),
                med_nearest_roman_mag=float(np.median(S.mag.values[j])),
                frac_matched_varindex=float(sub.match_varindex.mean())))
    out=pd.DataFrame(rows).sort_values(["catalogue","cls"])
    out.to_csv(os.path.join(WORK,"class_nearest_diag.csv"),index=False)
    print(out.round(3).to_string(index=False))
if __name__=="__main__":
    main()
