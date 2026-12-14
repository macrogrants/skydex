import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
W="work/muse_1007flare"
p=pd.read_parquet("work/muse_1007varnative/points_parts/part00000.parquet")
cosd=np.cos(np.radians(46.39))
out={}
for det in (1,2,5):
    v=p[(p.expid<=3)&(p.det==det)]
    base=v[v.expid==0]; bx=base.ra.values*cosd*3600; by=base.dec.values*3600
    tree=cKDTree(np.c_[bx,by])
    rec={}
    for e in (1,2,3):
        q=v[v.expid==e]; qx=q.ra.values*cosd*3600; qy=q.dec.values*3600
        d,idx=tree.query(np.c_[qx,qy])
        rec[str(e)]=dict(nq=len(q),frac_lt0p5arcsec=float((d<0.5).mean()),frac_lt1arcsec=float((d<1.0).mean()),
                         med_d=float(np.median(d)),
                         med_dx_arcsec=float(np.median(qx-bx[idx])), med_dy_arcsec=float(np.median(qy-by[idx])),
                         med_dx_px=float(np.median(q.x.values-base.x.values[idx])), med_dy_px=float(np.median(q.y.values-base.y.values[idx])))
    out[f"det{det}"]=rec
    out[f"det{det}_med_ra"]={str(e):float(v[v.expid==e].ra.median()) for e in range(4)}
    out[f"det{det}_med_x"]={str(e):float(v[v.expid==e].x.median()) for e in range(4)}
json.dump(out,open(W+"/results/audit00b.json","w"),indent=1)
print(json.dumps(out,indent=1))
