import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Summary text for muse_voidgal from CSVs (no new computation of property stats)."""
import numpy as np, pandas as pd
S=pd.read_csv("work/muse_voidgal/stats.csv"); R=pd.read_csv("work/muse_voidgal/reconciliation.csv")
M=pd.read_csv("work/muse_voidgal/matched_counts.csv"); P=pd.read_csv("work/muse_voidgal/planted.csv")
ROT=pd.read_csv("work/muse_voidgal/rotated_stats.csv"); RA=pd.read_csv("work/muse_voidgal/random_aperture_stats.csv")
try:
    SC=pd.read_csv("work/muse_voidgal/stats_corrected.csv")
except Exception:
    SC=None
try:
    CS=pd.read_csv("work/muse_voidgal/centre_strata.csv")
except Exception:
    CS=None
L=[]
L.append("muse_voidgal summary (RULES.md frozen 2026-12-13 before any void-vs-field property comparison)")
L.append("2D projected underdensities ONLY (PR851 apertures): most sources have no redshift; not 3D voids; no environmental claim beyond frozen tests.")
L.append("")
for _,r in R.iterrows():
    L.append(f"prog={int(r.prog)} parent={int(r.n_parent)} eligible_centres={int(r.n_eligible)} void_centres={int(r.n_void_centres)} void_union={int(r.n_void_union)} searched={int(r.n_searched)} control={int(r.n_control)} depth_lt2_rows={int(r.depth_lt2)}")
L.append("")
L.append("== PRIMARY (9 tests: median void-control; claim iff perm_p<0.0056 AND random_p<0.05 AND matched sign agrees) ==")
for _,r in S[S.primary==1].iterrows():
    L.append(f"{int(r.prog)} {r.variable}: n_void={int(r.n_void)} n_ctrl={int(r.n_ctrl)} med_void={r.median_void:.4f} med_ctrl={r.median_ctrl:.4f} diff={r.median_diff:+.4f} matched_diff={r.matched_median_diff:+.4f} pairs={int(r.n_matched_pairs)} KS={r.ks_stat:.4f} perm_sd={r.perm_sd:.4f} perm_p={r.perm_p:.4f} detect95={r.detect95:.4f} random_p={r.random_p:.4f} random_med={r.random_trial_median:+.4f} random_sd={r.random_trial_sd:.4f} claim={r.claim_pass}")
L.append("")
L.append("== SENSITIVITY (descriptive, uncorrected, never claimed) ==")
for _,r in S[S.primary==0].iterrows():
    L.append(f"{int(r.prog)} {r.variable}: n_void={int(r.n_void)} n_ctrl={int(r.n_ctrl)} diff={r.median_diff:+.4f} matched_diff={r.matched_median_diff:+.4f} KS={r.ks_stat:.4f} perm_sd={r.perm_sd:.4f} perm_p_uncorr={r.perm_p:.4f}")
L.append("")
L.append("== FINITE/MATCHED FRACTIONS ==")
for _,r in M.iterrows():
    L.append(f"{int(r.prog)} {r.variable}: finite_frac void={r.finite_frac_void:.3f} ctrl={r.finite_frac_ctrl:.3f} pairs={int(r.n_matched_pairs)}")
L.append("")
L.append("== RANDOM APERTURES (200/field, depth-matched) ==")
for _,r in RA.iterrows():
    L.append(f"{int(r.prog)} {r.variable}: trial_med={r.trial_median_diff:+.4f} sd={r.trial_sd:.4f} q025={r.trial_q025:+.4f} q975={r.trial_q975:+.4f} fallback_trials={int(r.fallback_trials)}")
L.append("")
L.append("== ROTATED FIELDS (7 dihedral, descriptive) ==")
for _,r in ROT.iterrows():
    L.append(f"{int(r.prog)} {r["transform"]}: snapped={int(r.n_snapped)} dropped={int(r.n_dropped)} med_snap={r.median_snap_arcmin:.2f} diff_m158={r.diff_m158:+.4f} diff_C1={r.diff_C1:+.4f} diff_log10r50={r.diff_log10r50:+.4f}")
L.append("")
L.append("== PLANTED RECOVERY (1062, pipeline only) ==")
for _,r in P.iterrows():
    L.append(f"{r.variable}: planted={r.planted_shift:+.2f} recovered={r.recovered_diff:+.4f} perm_p={r.perm_p:.4f} pass={r.pass_recovery}")
L.append("")
nclaim=int(S[S.primary==1].claim_pass.sum()) if str(S.claim_pass.dtype)!="object" else int((S[S.primary==1].claim_pass.astype(str)=="True").sum())
L.append(f"primary_claims_passing={nclaim} of 9")
if SC is not None:
    L.append("")
    L.append("== CORRECTED (amendment A5; within-stratum weighted median diff; claim basis) ==")
    for _,r in SC.iterrows():
        L.append(f"{int(r.prog)} {r.variable}: wdiff={r.wstat_diff:+.4f} strata={int(r.n_strata_used)} perm_sd={r.perm_sd_corr:.4f} perm_p={r.perm_p_corr:.4f} random_p={r.random_p_corr:.4f} random_med={r.random_median_corr:+.4f} fallback={int(r.fallback_trials)}")
if CS is not None:
    L.append("")
    L.append("== CENTRE DEPTH STRATA (void vs non-void eligible) ==")
    for _,r in CS.iterrows():
        L.append(f"{int(r.prog)} depth_bin={int(r.depth_bin)}: void_centres={int(r.n_void_centres)} nonvoid={int(r.n_nonvoid_centres)}")
open("work/muse_voidgal/summary.txt","w").write("\n".join(L)+"\n")
print("\n".join(L))
