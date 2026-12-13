import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
S="work/muse_deepvar/results/sample.csv"
L="work/muse_deepvar/results/ls_all.csv"
G="work/transients2/pfac1084/gaia.csv"
out="work/muse_gaiavars/audit_astrometry.txt"
s=pd.read_csv(S); ls=pd.read_csv(L); g=pd.read_csv(G); g=g.dropna(subset=[chr(114)+chr(97),chr(100)+chr(101)+chr(99),chr(112)+chr(109)+chr(114)+chr(97),chr(112)+chr(109)+chr(100)+chr(101)+chr(99),chr(103)+chr(109)+chr(97)+chr(103)]).copy()
lines=[]
lines.append(f"sample n={len(s)} ra {s.ra.min():.5f} {s.ra.max():.5f} dec {s.dec.min():.5f} {s.dec.max():.5f}")
lines.append(f"ls_all n={len(ls)} cols={list(ls.columns)}")
lines.append(f"gaia ondisk n={len(g)} cols={list(g.columns)} ra {g.ra.min():.4f} {g.ra.max():.4f} dec {g.dec.min():.4f} {g.dec.max():.4f} var counts={g[chr(118)+chr(97)+chr(114)].value_counts(dropna=False).to_dict()}")
# lightcurves schema
try:
    import pyarrow.parquet as pq
    pf=pq.ParquetFile("work/muse_deepvar/results/lightcurves.parquet")
    lines.append(f"lightcurves schema={pf.schema_arrow} rows={pf.metadata.num_rows}")
except Exception as e:
    lines.append(f"lightcurves schema FAILED {e!r}")
dec0=np.deg2rad(s.dec.median()); cosd=np.cos(dec0)
def xy(ra,dec):
    return np.column_stack([ra*cosd*3600.0, dec*3600.0])
tree=cKDTree(xy(s.ra.values, s.dec.values))
# Gaia positions: raw (epoch 2016.0) vs propagated to 2026.75 (10.75 yr), pmra is already pmra*cosdec in Gaia
for label, fac in [("raw2016",0.0),("pmprop2026.75",10.75)]:
    ra2=g.ra.values + (g.pmra.values*fac/3.6e6)/cosd
    dec2=g.dec.values + g.pmdec.values*fac/3.6e6
    d,idx=tree.query(xy(ra2,dec2), k=1)
    for rad in [0.3,0.5,1.0,2.0]:
        m=d<rad
        dra=(g.ra.values[m]+ (g.pmra.values[m]*fac/3.6e6)/cosd - s.ra.values[idx[m]])*cosd*3600
        ddec=(dec2[m]-s.dec.values[idx[m]])*3600
        lines.append(f"{label} rad={rad} nmatch={int(m.sum())} med_dra={np.median(dra) if m.sum() else np.nan:.4f} med_ddec={np.median(ddec) if m.sum() else np.nan:.4f} med_sep={np.median(d[m]) if m.sum() else np.nan:.4f} p90_sep={np.percentile(d[m],90) if m.sum() else np.nan:.4f}")
# known-pair style check: bright gaia sources in sample area, nearest sample star after prop
ra2=g.ra.values + (g.pmra.values*10.75/3.6e6)/cosd; dec2=g.dec.values + g.pmdec.values*10.75/3.6e6
d,idx=tree.query(xy(ra2,dec2), k=1)
m=(d<0.5)&(g.gmag.values<18)
lines.append(f"bright G<18 within0.5as prop n={int(m.sum())} medsep={np.median(d[m]):.4f}")
open(out,"w").write("\n".join(lines)+"\n")
print("\n".join(lines))
