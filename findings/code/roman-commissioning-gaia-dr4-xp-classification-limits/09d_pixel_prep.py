import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import pandas as pd, pathlib
OUT=pathlib.Path("work/muse_gaia4xp")
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)].copy(); strong["pixel_group"]="strongHR_WDdiag"
parts=[strong]
for prog,g in U[U.claimed_unusual&(~U.overlap_any_prior)&(U.xp_class=="subdwarf-like")].groupby("prog"):
    t=g.sort_values("plxsn",ascending=False).head(15).copy(); t["pixel_group"]="subdwarf_top15_plxsn"; parts.append(t)
P=pd.concat(parts).drop_duplicates(["ra","dec"])
P.to_csv(OUT/"pixel_set_gaia4xp.csv",index=False)
print(len(P), P.groupby(["prog","pixel_group"]).size().to_dict())
print(P[["prog","ra","dec","xp_class","pixel_group","MG_plx","plxsn"]].to_string())
