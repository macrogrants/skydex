import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Frozen unknown definition (RULES 2026-12-13): match gate-passers to on-disk
known_variables.csv (1.0 arcsec; lpv/o3lpv 3 arcsec flag), bycatch-A overlap (1 arcsec),
VSX P<1d positive control from bulgecross matched_VSX. Writes candidates.csv."""
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
C0=np.cos(np.radians(-29.4))
def xy(ra,dec): return np.c_[np.asarray(ra)*C0,np.asarray(dec)]*3600.0
def nearest(tree,xyq):
    d,i=tree.query(xyq,k=1)
    return d,i
K=pd.read_csv(os.path.join(ROOT,"work","bulge2","known_variables.csv"),low_memory=False)
print("known_variables rows",len(K),K.src.value_counts().to_dict(),flush=True)
tree=cKDTree(xy(K.ra.values,K.dec.values))
lpv=K[K.cls.isin(["lpv","o3lpv"])].copy()
tree_lpv=cKDTree(xy(lpv.ra.values,lpv.dec.values)) if len(lpv) else None
# controls: must-return positions (bulgecross astrometry controls)
lines=[]
def P(s):
    print(s,flush=True); lines.append(str(s))
for nm,ra,dec in [("VIVACE 375590",268.03723669,-29.44982603),("OGLE-BLG-LPV-253773",268.51908,-28.69929)]:
    d,i=nearest(tree,xy([ra],[dec])); r=K.iloc[int(i[0])]
    P(f"control {nm}: nearest dist={float(d[0]):.3f} arcsec name={r['name']} src={r.src} cls={r.cls}")
R=pd.read_csv(os.path.join(WORK,"refit.csv"))
cand=R[R.pass_all==True].copy()
P(f"gate pass_all candidates={len(cand)}")
d,i=nearest(tree,xy(cand.ra.values,cand.dec.values))
cand["known_sep"]=d; cand["known_name"]=K.name.values[i]; cand["known_src"]=K.src.values[i]; cand["known_cls"]=K.cls.values[i]
cand["known_within1"]=cand.known_sep<=1.0
if tree_lpv is not None:
    dl,il=nearest(tree_lpv,xy(cand.ra.values,cand.dec.values))
    cand["lpv_sep"]=dl; cand["lpv_name"]=lpv.name.values[il]
else:
    cand["lpv_sep"]=np.nan; cand["lpv_name"]=""
cand["lpv_within3"]=cand.lpv_sep<=3.0
B=pd.read_csv(os.path.join(ROOT,"work","bulge","bycatch_A.csv"),low_memory=False)
treeB=cKDTree(xy(B.ra.values,B.dec.values))
db,ib=nearest(treeB,xy(cand.ra.values,cand.dec.values))
cand["bycatchA_sep"]=db; cand["bycatchA"]=db<=1.0
cand["unknown"]=(~cand.known_within1)&(~cand.lpv_within3)
cand.to_csv(os.path.join(WORK,"candidates.csv"),index=False)
P(f"unknown={int(cand.unknown.sum())} known={int((~cand.unknown).sum())}")
for lab,sub in cand.groupby(["unknown","tier","claim"]):
    P(f"unknown={lab[0]} tier={lab[1]} claim={lab[2]} n={len(sub)} bycatchA={int(sub.bycatchA.sum())}")
U=cand[cand.unknown]
P(f"unknown bycatchA overlap={int(U.bycatchA.sum())} of {len(U)}; unknown not in bycatchA={int((~U.bycatchA).sum())}")
# positive control: VSX P<1d varindex-matched (bulgecross matched_VSX), fraction in refit screen+pass_all by (unit,star)
V=pd.read_csv(os.path.join(ROOT,"work","muse_bulgecross","matched_VSX.csv"),low_memory=False)
Vp=V[(V.match_varindex==True)&(V.Period<1.0)&(V.Period>0)].copy()
key=lambda df: set(zip(df.unit.astype(str),df.star.astype(int)))
scr_all=R.copy()
in_screen=key(Vp)&key(scr_all)
passk=key(cand)
den=[k for k in key(Vp)]
P(f"positive control VSX P<1d varindex-matched n={len(den)} in_screen={len(in_screen)} pass_all={len(passk&set(den))} frac_of_matched={len(passk&set(den))/max(len(den),1):.3f}")
# bycatch S-track reproduction check
Sscr=R[R.track=="S"]
P(f"TrackS screen stars in refit={len(Sscr)} pass_all={int(Sscr.pass_all.sum())}")
open(os.path.join(WORK,"summary03.txt"),"w").write("\n".join(lines)+"\n")
