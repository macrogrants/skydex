import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Match SIMBAD cone objects to F146 sources (footprint = sources at the grism pointing).
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
C=pd.read_csv("work/muse_grism_lmc/simbad_cone.csv")
S=pd.read_parquet("work/muse_grism_lmc/spec/sources.parquet")
cd=np.cos(np.radians(-69.431))
tree=cKDTree(np.c_[S.ra.values*cd,S.dec.values])
d,i=tree.query(np.c_[C.ra.values*cd,C.dec.values])
C["sep_arcsec"]=d*3600; C["src_idx"]=i; C["m_f146"]=S.m_f146.values[i]; C["det_src"]=S.det.values[i]; C["is_extended"]=S.is_extended.values[i]; C["r50"]=S.r50_f158.values[i]
M=C[C.sep_arcsec<2.0].copy().sort_values("m_f146")
M.to_csv("work/muse_grism_lmc/simbad_matched.csv",index=False)
print("cone",len(C),"matched<2arcsec",len(M))
print(M.groupby("otype").size().to_string())
print(M.head(40)[["main_id","otype","ra","dec","sep_arcsec","m_f146","det_src","is_extended"]].to_string(index=False))
# control objects: matched PN/HII/WR/Em*/Be* with m_f146<21
ctrl=M[(M.otype.isin(["PN","HII","WR","Em*","Be*"]))].copy()  # all matched emitters (amended 2026-12-12 pre-extraction: brightest matched PN is m22.6; mag cut removed, recovery judged vs mag/detector)
ctrl["cid"]=["ctrl_%04d"%k for k in range(len(ctrl))]
ctrl["kind"]="ctrl"
ctrl.to_csv("work/muse_grism_lmc/controls_list.csv",index=False)
objs=ctrl[["cid","ra","dec","kind"]].copy()
for c in ("m_f106","m_f129","m_f146","m_f158","m_f184"): objs[c]=ctrl[c].values if c in ctrl else np.nan
objs["m_f158"]=ctrl.m_f146.values
objs.to_csv("work/muse_grism_lmc/spec/objects_ctrl.csv",index=False)
print("controls for extraction:",len(objs)); print(objs.head(20).to_string(index=False))
