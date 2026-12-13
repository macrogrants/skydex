import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd
# Visual verdicts recorded 2026-12-13 by viewing work/muse_halogiants/sheets/
# claimed_<prog>_sheet*.png (07_sheets output; asinh stamps, red cross = catalogue position):
# - 1049: all 8 automated claimed show a clean compact point source at the cross in F062 and F158.
# - 1084: all 10 automated claimed show a compact point source at the cross in F087, F158 and F184.
# - 1062: all 13 automated claimed show NO source at the cross in any filter (growth ~1.00,
#   empty apertures; bright neighbours appear off-cross in several stamps) — the same unresolved
#   stamp failure recorded for metalpoorstars in 1062 (their Amendments A3/A5). Automated growth
#   pass at zero flux is spurious; visual FAIL stands, no 1062 candidate is claimed.
M=pd.read_csv("work/muse_halogiants/adjudicated_pixel.csv",dtype={"prog":str})
rows=[]
for _,r in M.iterrows():
    if bool(r.claimed) and str(r.prog) in ("1049","1084"):
        v="PASS_visual_point_at_cross_all_checked_filters"
    elif bool(r.claimed) and str(r.prog)=="1062":
        v="FAIL_visual_no_source_at_cross_automated_growth_spurious"
    elif bool(r.pixel_pass):
        v="automated_pass_not_claimed_skydex_lt2as_not_viewed_as_candidate"
    else:
        v="automated_fail_not_viewed"
    rows.append(dict(cid=r.cid,prog=r.prog,ra=r.ra,dec=r.dec,pixel_group=r.pixel_group,gaia_tier=r.gaia_tier,claimed_automated=bool(r.claimed),visual=v,cutout=r.cutout))
V=pd.DataFrame(rows); V.to_csv("work/muse_halogiants/visual_verdicts.csv",index=False)
print(V.visual.value_counts().to_string())
M2=M.merge(V[["cid","visual"]],on="cid",how="left")
M2["claimed_final"]=M2.apply(lambda r: bool(r.claimed) and str(r.visual).startswith("PASS"),axis=1)
cols=["prog","ra","dec","m_f158","_tier","gaia_tier","tierP_eligible","pixel_group","gaia_G","gaia_bp_rp","gaia_MG","gaia_plx","gaia_plxsn","gaia_pm_tot","c_f062","c_f087","c_f106","c_f184c","cid","visual","claimed_final"]
cols=[c for c in cols if c in M2.columns]
M2[cols].to_csv("work/muse_halogiants/final_claims.csv",index=False)
print("FINAL CLAIMED",int(M2.claimed_final.sum()))
print(M2[M2.claimed_final].groupby(["prog","gaia_tier"]).size().to_string())
print(M2[M2.claimed_final][cols].to_string())
