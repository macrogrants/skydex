import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd

outs=[]
for prog in ("1049","1062","1084"):
    R=pd.read_parquet(f"work/muse_gaia4new/match_{prog}.parquet")
    N=R[R.is_new_candidate].copy() if "is_new_candidate" in R else R.iloc[0:0]
    N["prog"]=prog
    N["plx_dist_pc"]=np.where(N.dr4_plx_snr>=3,1000.0/N.dr4_parallax,np.nan)
    N["abs_G"]=N.dr4_gmag-5*np.log10(np.where(N.plx_dist_pc>0,N.plx_dist_pc,np.nan))+5
    N["pm_tot_masyr"]=np.hypot(N.dr4_pmra,N.dr4_pmdec)
    # Roman colours
    if prog=="1084":
        N["colour_roman"]=N.get("mag_f106",np.nan)-N.mag_f158
        N["colour_name"]="F106-F158"
    else:
        N["colour_roman"]=N.get("mag_f062",np.nan)-N.mag_f158
        N["colour_name"]="F062-F158"
    N["single_visit_flag"]=(N.nexp<=2)|((N.get("nep",np.nan)==1))
    print(prog,"new candidates",len(N),"materially_improved(both matched, snr crosses 3)",int(R.materially_improved.sum()) if "materially_improved" in R else -1,flush=True)
    if len(N):
        cols=["prog","rid","ra","dec","mag_f158","tier_mag","colour_roman","dr4_id","dr4_d_prop","dr3_d_prop","dr3_d_cat",
              "dr4_gmag","dr4_bp_rp","dr4_parallax","dr4_parallax_err","dr4_plx_snr","dr4_pmra","dr4_pmdec",
              "dr4_pmra_err","dr4_pmdec_err","dr4_pm_snr","plx_dist_pc","abs_G","pm_tot_masyr",
              "gaiaorphan_prior","pm_list_match","nexp","nep","sharp","ext","fwhm","ell","single_visit_flag"]
        cols=[c for c in cols if c in N]
        print(N[cols].sort_values("mag_f158").to_string(index=False),flush=True)
    outs.append(N)
ALL=pd.concat(outs,ignore_index=True) if outs else pd.DataFrame()
ALL.to_csv("work/muse_gaia4new/new_candidates.csv",index=False)
ALL.to_parquet("work/muse_gaia4new/new_candidates.parquet",index=False)
print("TOTAL new",len(ALL))
# materially improved list (both matched; DR4 supported, DR3 not) - recorded separately, not new
rows=[]
for prog in ("1049","1062","1084"):
    R=pd.read_parquet(f"work/muse_gaia4new/match_{prog}.parquet")
    M=R[R.materially_improved].copy() if "materially_improved" in R else R.iloc[0:0]
    M["prog"]=prog; rows.append(M)
    print(prog,"materially improved",len(M))
MI=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
MI.to_csv("work/muse_gaia4new/materially_improved.csv",index=False)
print("TOTAL materially improved",len(MI))
