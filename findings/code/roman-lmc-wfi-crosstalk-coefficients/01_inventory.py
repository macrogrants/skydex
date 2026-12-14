import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lmccrosstalk/"; os.makedirs(W,exist_ok=True)
E=pd.read_csv(ROOT+"/work/transients/followup/CT1_third_roman_visits.csv")
e=E[E.prog.astype(str)=="1006"].sort_values("mjd_mid").reset_index(drop=True)
rows=[]
for filt,g in e.groupby("filt"):
    for _,r in g.head(2).iterrows():
        rows.append(dict(prog="1006",exp=str(r.exp),filt=str(filt),mjd_mid=float(r.mjd_mid),start=str(r.start),exptime=float(r.exptime),ra_ref=float(r.ra_ref),dec_ref=float(r.dec_ref)))
E18=pd.read_csv(ROOT+"/data/index/exposures_1018.csv").sort_values("mjd_mid").reset_index(drop=True)
E18=E18[(E18.ra_ref>79)&(E18.ra_ref<82)]
seg=E18[E18.exp.str.startswith("r0101801003")].reset_index(drop=True)
for ix in (10,110):
    r=seg.iloc[ix]
    rows.append(dict(prog="1018",exp=str(r.exp),filt="f146",mjd_mid=float(r.mjd_mid),start=str(r.start),exptime=float(r.exptime),ra_ref=float(r.ra_ref),dec_ref=float(r.dec_ref)))
X=pd.DataFrame(rows).sort_values(["prog","mjd_mid"]).reset_index(drop=True)
X.to_csv(W+"exposures.csv",index=False)
print(X.to_string(index=False))
print("DONE inventory n=",len(X),flush=True)
