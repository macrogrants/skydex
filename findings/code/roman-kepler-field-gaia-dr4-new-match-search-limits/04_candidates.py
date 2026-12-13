import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import subprocess, numpy as np, pandas as pd

R=pd.read_parquet("work/muse_kepgaia4new/match_1087.parquet")
new=R[R.is_new_candidate].copy().sort_values("dr4_snr_max",ascending=False)
nosnr=R[R.is_new_nosnr].copy()
pmgain=R[R.pmgain].copy().sort_values("dr4_snr_max",ascending=False)
print("new",len(new),"new-nosnr",len(nosnr),"pmgain",len(pmgain))
cols=["rid","ra","dec","mag_f146","tier_mag","n_det","n_dates","n_detectors","nn_arcsec",
"dr4_id","dr4_gmag","dr4_bp_rp","dr4_pmra","dr4_pmdec","pm_tot_masyr","dr4_pm_snr",
"dr4_parallax","dr4_parallax_err","dr4_plx_snr","plx_dist_pc","dr4_ruwe",
"dr4_d_prop","dr3_d_prop","dr3_id","dr3_extended1_5","dedupe_match","best_exp","best_det","best_x","best_y"]
new[cols].to_csv("work/muse_kepgaia4new/new_candidates.csv",index=False)
pmgain[cols].to_csv("work/muse_kepgaia4new/pmgain_candidates.csv",index=False)
# ranked pixel subset (frozen): all parallax tier + top PM-SNR, max 24
plx=new[new.dr4_plx_tier]
rest=new[~new.dr4_plx_tier]
sel=pd.concat([plx,rest]).head(24)
sel[cols].to_csv("work/muse_kepgaia4new/pixel_subset.csv",index=False)
print("pixel subset",len(sel),"plx in subset",int(sel.dr4_plx_tier.sum()),"plx total new",len(plx))
# Skydex cones on new candidates via match.py --csv (10 arcsec)
if len(new):
    inp=new[["ra","dec","rid"]].copy(); inp.to_csv("work/muse_kepgaia4new/skydex_in.csv",index=False)
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_kepgaia4new/skydex_in.csv",
        "--ra-col","ra","--dec-col","dec","--id-col","rid","--radius","10",
        "--out","work/muse_kepgaia4new/skydex_matches.csv"],capture_output=True,text=True)
    open("work/muse_kepgaia4new/skydex_cones.txt","w").write(r.stdout+"\n"+r.stderr)
    print("match.py rc",r.returncode); print((r.stdout or "")[-2000:])
print("DONE")
