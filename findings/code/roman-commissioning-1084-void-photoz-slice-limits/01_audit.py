import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Data-availability audit for 1049/1062/1084 photoz products.
Frozen in work/muse_voidpz/RULES.md 2026-12-12 BEFORE any void-redshift join.
Records rows/columns/z-range of candidate files; joins nothing to voids."""
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
cands=[
 ("muse_photoz_1084_census","work/muse_photoz/sample_photoz.parquet"),
 ("muse_photoz_1084_sample_nophotoz","work/muse_photoz/sample.parquet"),
 ("highz_1062_dropout_sed","work/highz/photoz/real_1062_photoz.csv"),
 ("highz_1084_dropout_sed","work/highz/photoz/real_1084_photoz.csv"),
 ("highz_final_dropout_sed","work/highz/photoz/final_photoz.csv"),
 ("highz_b45","work/highz/sel/b45_photoz.csv"),
 ("lens_1049_duncan_checks","work/lens/checks/cosmos_surv_lsdr8_photoz_duncan22.csv"),
 ("lens_1084_duncan_checks","work/lens/checks/pfac_surv_lsdr8_photoz_duncan22.csv"),
 ("desi_1084_local_spec","work/highz/spec/field_redshifts_desi.csv"),
]
rows=[]
for label,path in cands:
    try:
        if path.endswith(".parquet"):
            df=pd.read_parquet(path)
        else:
            df=pd.read_csv(path)
        cols=list(df.columns)
        zc=[c for c in cols if c.lower() in ("z_phot","zphot","z_best","z")]
        zrng=""
        if zc:
            v=pd.to_numeric(df[zc[0]],errors="coerce")
            zrng=f"{zc[0]}:{v.min():.3f}-{v.max():.3f} nfinite={int(v.notna().sum())}"
        rows.append(dict(label=label,path=path,nrows=len(df),ncols=len(cols),columns=";".join(cols),zrange=zrng))
        print(label,len(df),zrng,flush=True)
    except Exception as e:
        rows.append(dict(label=label,path=path,nrows=-1,ncols=0,columns="",zrange=f"ERROR {e}"))
        print(label,"ERROR",e,flush=True)
eq={"muse_photoz_1084_census":"EQUIVALENT_CENSUS_1084_ONLY",
    "highz_1062_dropout_sed":"NOT_EQUIVALENT_tens_of_rows_highz_SED_candidates",
    "highz_1084_dropout_sed":"NOT_EQUIVALENT_tens_of_rows_highz_SED_candidates",
    "highz_final_dropout_sed":"NOT_EQUIVALENT_tens_of_rows_highz_SED_candidates",
    "lens_1049_duncan_checks":"NOT_EQUIVALENT_few_rows_per_candidate_external_checks",
    "lens_1084_duncan_checks":"NOT_EQUIVALENT_few_rows_per_candidate_external_checks"}
out=pd.DataFrame(rows); out["verdict"]=out.label.map(lambda x: eq.get(x,"see_notes_not_a_census_product"))
out.to_csv("work/muse_voidpz/audit.csv",index=False)
d=pd.read_csv("work/highz/spec/field_redshifts_desi.csv")
print("DESI1084 rows",len(d),"spectype",d.spectype.value_counts().to_dict(),flush=True)
print("DESI wave1-primary:",int(((d.zwarn==0)&(d.spectype=="GALAXY")&(d.z>0.05)&(d.z<0.5)&(d.deltachi2>100)).sum()),flush=True)
print("wrote work/muse_voidpz/audit.csv",flush=True)
