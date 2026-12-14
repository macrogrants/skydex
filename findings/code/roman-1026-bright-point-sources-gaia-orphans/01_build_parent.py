import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen parent (RULES.md 2026-12-13): point-like, S/N>=10, sharpness
# [0.3,1.3]; bright tier mag<=20 headline, faint control 20-21.5.
# nn_arcsec vs full point-like S/N>=5 set. Read-only sibling cache.
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT="work/muse_1026orphan"; ARCSEC=206264.80624709636
P=pd.read_parquet("work/muse_1026varnative/results/sources_snr5.parquet")
pt=P[~P.is_extended.astype(bool)].copy()
ra=np.radians(pt.ra_psf.values); dec=np.radians(pt.dec_psf.values)
U=np.column_stack([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)])
tree=cKDTree(U); d,_=tree.query(U,k=2,workers=1)
pt["nn_arcsec"]=2*np.arcsin(np.clip(d[:,1]/2,0,1))*ARCSEC
base=pt[(pt.snr>=10)&pt.sharpness.between(0.3,1.3)].copy()
base["parent"]=np.where(base.mag<=20.0,"bright","faint")
base=base[base.mag<=21.5].copy()
base["rid"]=np.arange(len(base))
def stratum(m,p):
    if p=="faint": return "F20-21.5"
    if m<=18: return "S1<=18"
    if m<=19: return "S2 18-19"
    if m<=19.5: return "S3 19-19.5"
    return "S4 19.5-20"
base["stratum"]=[stratum(m,p) for m,p in zip(base.mag,base.parent)]
base=base.rename(columns={"ra_psf":"ra","dec_psf":"dec"})[["rid","ra","dec","mag","snr","sharpness","det","x_psf","y_psf","nn_arcsec","parent","stratum"]]
base.to_parquet(f"{OUT}/parent.parquet",compression="zstd")
print(base.parent.value_counts().to_dict()); print(base.stratum.value_counts().to_dict())
json.dump({"bright":int((base.parent=="bright").sum()),"faint":int((base.parent=="faint").sum())},open(f"{OUT}/parent_log.json","w"),indent=2)
