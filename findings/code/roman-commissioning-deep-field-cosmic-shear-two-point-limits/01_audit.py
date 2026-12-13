import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import csv, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Step-zero audit reuse (read-only): clustershear audit_stats for 1062/1084 only.
A=pd.read_csv("work/muse_clustershear/results/audit_stats.csv",dtype={"prog":str})
keep=A[A.prog.isin(["1062","1084"])].copy()
sel=["1062 point 17-20","1062 ext 20-22","1062 ext 22-23.5","1062 ext 23.5-25","1062 ext 25-26.5",
     "1084 point 17-20","1084 ext 20-22","1084 ext 22-23.5","1084 ext 23.5-25","1084 ext 25-26.5"]
sub=keep[keep.label.isin(sel)].sort_values(["prog","label"])
os.makedirs("work/muse_shear2pt/results",exist_ok=True)
sub.to_csv("work/muse_shear2pt/results/audit_reuse.csv",index=False)
print(sub[["prog","label","n","frac_ok","sigma_e","semi_med"]].to_string(index=False))
# Frozen exposure selection (index only)
rows=[]
for prog,mode in [("1062","all"),("1084","first12")]:
    r=[x for x in csv.DictReader(open(f"data/index/exposures_{prog}.csv")) if x["filt"]=="F158" and x["quality"]=="OK"]
    r=sorted(r,key=lambda x:x["exp"])
    chosen=r if mode=="all" else r[:12]
    for x in chosen: rows.append(dict(prog=prog,exp=x["exp"],ra_ref=x["ra_ref"],dec_ref=x["dec_ref"],start=x["start"],n_f158_ok=len(r),mode=mode))
    print(prog,"F158 OK total",len(r),"chosen",len(chosen),[x["exp"] for x in chosen])
pd.DataFrame(rows).to_csv("work/muse_shear2pt/results/exposure_selection.csv",index=False)
# PSF vector provenance summary (clustershear, all programs) and PA test summary
try:
    P=pd.read_csv("work/muse_clustershear/results/psf_vectors.csv")
    print("clustershear psf_vectors rows",len(P),"median psf_abs",float(P.psf_abs.median()))
    P2=P[P.prog.astype(str).isin(["1062","1084"])]
    print("1062/1084 psf_vectors rows",len(P2),"median",float(P2.psf_abs.median()),"p16/p84",float(P2.psf_abs.quantile(.16)),float(P2.psf_abs.quantile(.84)))
except Exception as e: print("psf_vectors reuse fail",e)
try:
    T=pd.read_csv("work/muse_clustershear/results/pa_test.csv")
    d=np.abs((T.pa_sky.values-T.astro_plus.values+90)%180-90)
    print("pa_test n",len(T),"median |pa_sky-astro_plus| deg",float(np.median(d)))
except Exception as e: print("pa_test reuse fail",e)
