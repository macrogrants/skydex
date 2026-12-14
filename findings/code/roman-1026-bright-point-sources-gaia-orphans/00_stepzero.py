import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY (no Gaia matching, no orphan list): counts per
# mag tier / S/N / sharpness / nearest-neighbour from the sibling 1026
# single-exposure catalogue cache (read-only reuse of
# work/muse_1026varnative/results/sources_snr5.parquet).
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT="work/muse_1026orphan"; os.makedirs(OUT, exist_ok=True)
ARCSEC=206264.80624709636
P=pd.read_parquet("work/muse_1026varnative/results/sources_snr5.parquet")
res={"cache_rows":int(len(P)), "cols":list(P.columns)}
res["det_counts"]={str(k):int(v) for k,v in P.det.value_counts().sort_index().items()}
pt=P[~P.is_extended.astype(bool)].copy()
res["pointlike_snr5"]=int(len(pt))
res["snr_ge10_pointlike"]=int((pt.snr>=10).sum())
res["sharp_in_03_13_pointlike_snr10"]=int(((pt.snr>=10)&pt.sharpness.between(0.3,1.3)).sum())
bins=[(0,17),(17,18),(18,19),(19,19.5),(19.5,20),(20,21.5),(21.5,22.5)]
base=pt[(pt.snr>=10)&pt.sharpness.between(0.3,1.3)]
res["by_mag_snr10_sharp_pointlike"]={}
for a,b in bins:
    if a==0: n=int((base.mag<=b).sum())
    else: n=int(((base.mag>a)&(base.mag<=b)).sum())
    res["by_mag_snr10_sharp_pointlike"][f"{a}-{b}"]=n
res["bright_le20_snr10_sharp_pointlike"]=int((base.mag<=20).sum())
res["faint_20_21p5_snr10_sharp_pointlike"]=int(((base.mag>20)&(base.mag<=21.5)).sum())
# nearest neighbour within the point-like S/N>=5 set (blend diagnostic only)
ra=np.radians(pt.ra_psf.values); dec=np.radians(pt.dec_psf.values)
U=np.column_stack([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)])
tree=cKDTree(U); d,_=tree.query(U,k=2,workers=1)
nn=2*np.arcsin(np.clip(d[:,1]/2,0,1))*ARCSEC
pt2=pt.assign(nn_arcsec=nn)
b2=pt2[(pt2.snr>=10)&pt2.sharpness.between(0.3,1.3)&(pt2.mag<=20)]
res["bright_nn_lt2"]=int((b2.nn_arcsec<2).sum()); res["bright_nn_lt1p5"]=int((b2.nn_arcsec<1.5).sum())
res["mag_min_bright_sample"]=float(b2.mag.min()) if len(b2) else None
res["epoch_note"]="single F146 exposure 2026-10-23 (1026varnative audit)"
with open(f"{OUT}/stepzero.json","w") as fh: json.dump(res,fh,indent=2)
print(json.dumps(res,indent=2))
