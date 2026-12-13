import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd
M=pd.read_csv("work/muse_metalpoorstars/adjudicated_pixel.csv",dtype={"prog":str})
rows=[]
for _,r in M.iterrows():
    if r.pixel_group=="supported_top60" and bool(r.claimed):
        v="PASS_visual_point_at_cross_both_filters"
    elif str(r.prog)=="1084" and r.pixel_group=="inconclusive_top15" and bool(r.claimed):
        v="PASS_visual_compact_at_cross_all_filters"
    elif str(r.prog)=="1062" and r.pixel_group=="inconclusive_top15":
        v="FAIL_visual_no_source_at_cross_both_runs_A3_A5"
    elif bool(r.pixel_pass):
        v="automated_pass_not_individually_viewed"
    else:
        v="automated_fail_not_viewed"
    rows.append(dict(cid=r.cid,prog=r.prog,ra=r.ra,dec=r.dec,pixel_group=r.pixel_group,gaia_tier=r.gaia_tier,claimed_automated=bool(r.claimed),visual=v,cutout=r.cutout))
pd.DataFrame(rows).to_csv("work/muse_metalpoorstars/visual_verdicts.csv",index=False)
print(pd.DataFrame(rows).visual.value_counts().to_string())
# final claims: automated claimed AND visual PASS
V=pd.DataFrame(rows); M=M.merge(V[["cid","visual"]],on="cid",how="left")
M["claimed_final"]=M.apply(lambda r: bool(r.claimed) and str(r.visual).startswith("PASS"),axis=1)
M.to_csv("work/muse_metalpoorstars/final_claims.csv",index=False)
print("FINAL CLAIMED",int(M.claimed_final.sum()))
print(M[M.claimed_final].groupby(["prog","pixel_group"]).size().to_string())
