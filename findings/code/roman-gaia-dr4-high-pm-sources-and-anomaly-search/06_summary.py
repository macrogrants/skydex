import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
rows=[]
for prog in ("1049","1062","1084"):
    R=pd.read_parquet(f"work/muse_gaia4pm/match_{prog}.parquet")
    P=pd.read_parquet(f"work/muse_gaia4pm/romanpm_{prog}.parquet")
    M=R.merge(P,on=["rid","prog"],how="left")
    # LONG subclass vs SHORT
    def sub(r):
        if not r.long_anomaly: return ""
        if not np.isfinite(r.get("diff_snr2d",np.nan)) or r.get("roman_pm_snr",np.nan)<3: return "LONG-only_SHORT_unmeasured_or_weak"
        if r.diff_snr2d>5: return "LONG+SHORT_disagree"
        if r.diff_snr2d<=3: return "LONG+SHORT_agree(constant_offset)"
        return "LONG_SHORT_mid"
    M["long_subclass"]=M.apply(sub,axis=1)
    M["plx_tier"]=np.where(M.g_plx_snr>=5,"plx>=5","") 
    M.loc[(M.g_plx_snr>=3)&(M.g_plx_snr<5),"plx_tier"]="plx3-5"
    M.loc[(M.g_plx_snr<3),"plx_tier"]="plx<3"
    M.loc[~np.isfinite(M.g_plx_snr),"plx_tier"]="plx_missing"
    M.to_parquet(f"work/muse_gaia4pm/merged_{prog}.parquet",index=False)
    print(prog,"primary",int(M.primary.sum()),"highpm_new",int(M.highpm_new.sum()),
          "long_new",int(M.long_anomaly_new.sum()),"short_anom",int(M.short_anomaly.sum()),flush=True)
    for lab,sel in [("highpm_new",M.highpm_new),("long_new",M.long_anomaly_new)]:
        subdf=M[sel]
        for r in subdf.itertuples():
            rows.append(dict(prog=prog,rid=int(r.rid),label=lab,ra=r.ra,dec=r.dec,mag_f158=r.mag_f158,
                g_id=int(r.g_id) if np.isfinite(r.g_id) else r.g_id,
                pmra=r.g_pmra,pmdec=r.g_pmdec,pm_tot=r.pm_tot,pm_snr=r.pm_snr,
                plx=r.g_plx,plx_err=r.g_plx_err,plx_snr=r.g_plx_snr,plx_tier=r.plx_tier,
                G=r.g_gmag,bp_rp=r.g_bprp,ruwe=r.g_ruwe,
                d_prop=r.d_prop,d_cat=r.d_cat,resid=r.resid_arcsec,resid_snr=r.resid_snr,
                long_subclass=r.long_subclass,
                pmx_roman=getattr(r,"pmx_roman",np.nan),pmy_roman=getattr(r,"pmy_roman",np.nan),
                pmx_roman_err=getattr(r,"pmx_roman_err",np.nan),pmy_roman_err=getattr(r,"pmy_roman_err",np.nan),
                roman_pm_snr=getattr(r,"roman_pm_snr",np.nan),diff_snr2d=getattr(r,"diff_snr2d",np.nan),
                nep_used=getattr(r,"nep_used",np.nan),
                nexp=getattr(r,"nexp",np.nan),nep=getattr(r,"nep",np.nan),nvis=getattr(r,"nvis",np.nan),
                known=bool(r.known_pm_or_astrompm),gaiaorphan_prior=getattr(r,"gaiaorphan_prior","")))
C=pd.DataFrame(rows)
C.to_csv("work/muse_gaia4pm/candidates_raw.csv",index=False)
print(C.to_string(index=False) if len(C) else "NO CANDIDATES")
print("wrote candidates_raw.csv rows",len(C))
