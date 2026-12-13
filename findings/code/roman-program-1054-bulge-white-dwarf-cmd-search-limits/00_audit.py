import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import glob, numpy as np, pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT=f"{ROOT}/work/muse_wdbulge/results"; os.makedirs(OUT,exist_ok=True)
L=[]
d=pd.read_csv(f"{ROOT}/data/index/exposures_1054.csv"); d["date"]=d.start.str[:10]
L.append(f"exposures_1054 rows={len(d)} quality={d.quality.value_counts().to_dict()}")
ct=pd.crosstab(d.date,d.filt)
L.append("date x filt:\n"+ct.to_string())
L.append("filt totals: "+str(d.filt.value_counts().to_dict()))
for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]:
    files=sorted(glob.glob(f"{ROOT}/work/bulge/cat/{f}/*.npz"))
    exps=sorted(set(os.path.basename(p).rsplit("_wfi",1)[0] for p in files))
    L.append(f"cat {f}: {len(files)} det-files, {len(exps)} exposures")
# F062/F184 pairing via index polys
def cen(p):
    v=np.array(str(p).split(),float).reshape(4,2); return v.mean(0)
for fa,fb in [("f062","f184")]:
    a=pd.read_csv(f"{ROOT}/work/bulge/cat/index_{fa}.csv"); b=pd.read_csv(f"{ROOT}/work/bulge/cat/index_{fb}.csv")
    ca=np.array([cen(p) for p in a.poly]); cb=np.array([cen(p) for p in b.poly])
    from scipy.spatial import cKDTree
    dd,j=cKDTree(cb*np.array([0.87,1.0])).query(ca*np.array([0.87,1.0]))
    L.append(f"pairing {fa}-{fb}: {int((dd*3600<2).sum())}/{len(a)} det pointings <2as; mjd {a.mjd.min():.1f}-{a.mjd.max():.1f} vs {b.mjd.min():.1f}-{b.mjd.max():.1f}")
# Oct12 trio on disk
for f in ["f106","f129","f158"]:
    files=[os.path.basename(p) for p in sorted(glob.glob(f"{ROOT}/work/bulge/cat/{f}/*.npz"))]
    L.append(f"{f} files: "+",".join(files))
# per-detector source counts (crowding gauge), one file per filter
for f in ["f062","f146","f158","f184"]:
    files=sorted(glob.glob(f"{ROOT}/work/bulge/cat/{f}/*.npz"))
    if files:
        z=np.load(files[0]); nn=z["nn_distance"]
        L.append(f"{f} sample {os.path.basename(files[0])}: n={len(z[chr(39)+chr(39)] ) if False else len(nn)} nn_arcsec median={np.nanmedian(nn):.2f} p10={np.nanpercentile(nn,10):.2f}")
txt="\n".join(L); open(f"{OUT}/audit.txt","w").write(txt+"\n"); print(txt)
