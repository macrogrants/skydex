import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import gain1026_lib as gl

W = "work/muse_1026gain"
M = pd.read_csv(f"{W}/census.csv")
store = np.load(f"{W}/step_store.npz")
try:
    P = pd.read_csv(f"{W}/pixel_stage.csv")
except Exception:
    P = pd.DataFrame()
lines = []
lines.append("muse_1026gain headline limits (RULES.md frozen 2026-12-14T15:58Z)")
lines.append(f"measurable {int(M.measurable.sum())}/18; WITHIN-FRAME-STEP-CANDIDATE {int(M.candidate.sum())}")
lines.append(f"gate singles: amp {int(M.gate1_amp.sum())}, rowhalf {int(M.gate2_rowhalf.sum())}, "
             f"coldom {int(M.gate3_coldom.sum())}, bright {int(M.gate4_bright.sum())}")
lines.append(f"median stepRMS_seg {M.stepRMS_seg.median():.4e} fractional; median shuffle floor "
             f"{M.shuffle_med.median():.4e}; median detection floor 2x {M.detection_floor_2x.median():.4e} "
             f"(range {M.detection_floor_2x.min():.4e}-{M.detection_floor_2x.max():.4e})")
lines.append(f"median per-boundary sigma_sh {M.median_sigma_sh.median():.4e}; median r_rowhalf "
             f"{M.r_rowhalf.median():.3f}; median r_rowpar {M.r_rowpar.median():.3f}; median col/row {M.col_row_ratio.median():.3f}")
lines.append(f"shuffle FP: amp passes {int(M.n_shuf_pass_amp.sum())}/{len(M)*gl.N_SHUF}; "
             f"r>p95 {int(M.n_shuf_r_gt_p95.sum())}/{len(M)*gl.N_SHUF}; joint gates1-3 {int(M.shuffle_fp_gates13.sum())}")
# pooled z
allz = []
for det in gl.DET_ORDER:
    z = store[f"{det}__SL"] / store[f"{det}__sigma_sh"]
    allz.extend(z[np.isfinite(z)].tolist())
allz = np.array(allz)
for q in (50, 95, 99):
    lines.append(f"pooled |z_sh| p{q} {np.percentile(np.abs(allz), q):.2f}")
lines.append(f"pooled |z_sh|>3 {int(np.sum(np.abs(allz)>3))} of {len(allz)} (Gaussian expected {len(allz)*0.0027:.1f})")
if len(P):
    for r in P.itertuples():
        lines.append(f"pixel {r.det} mode={r.mode}: pix {r.stepRMS_pix:.4e} fake32 {r.stepRMS_fake32:.4e} "
                     f"fake64 {r.stepRMS_fake64:.4e} rot90 {r.stepRMS_rot90:.4e} g {r.stepRMS_g:.4e} gshift {r.stepRMS_gshift:.4e} "
                     f"corr_grid {r.gate1_corr_grid:.3f} r_rowhalf_pix {r.r_rowhalf_pix:.3f} r_rot180 {r.r_rot180:.3f} "
                     f"gates {int(r.gate1_pass)}{int(r.gate2_pass)}{int(r.gate3_pass)}{int(r.gate4_pass)} confirmed={r.confirmed}")
lines.append("per-detector limits (stepRMS_seg, 2x shuffle floor = detection floor, median sigma_sh):")
for r in M.itertuples():
    lines.append(f" {r.det}: stepRMS {r.stepRMS_seg:.4e} floor2x {r.detection_floor_2x:.4e} med_sig_sh {r.median_sigma_sh:.4e} "
                 f"r_rowhalf {r.r_rowhalf:.3f} r_rowpar {r.r_rowpar:.3f} r_xdet {r.r_xdet:.3f} col/row {r.col_row_ratio:.2f}")
open(f"{W}/headline_limits.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines), flush=True)
