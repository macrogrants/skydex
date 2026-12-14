import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import gain1026_lib as gl

W = "work/muse_1026gain"; os.makedirs(W, exist_ok=True)
rows = []; store = {}; sh_rows = []
per_det = {}
for didx, det in enumerate(gl.DET_ORDER):
    G = gl.load_det(det, "G"); Gb = gl.load_det(det, "Gb")
    f = gl.fgrid(G); fb = gl.fgrid(Gb)
    p = gl.single_pipeline(f)
    pb = gl.single_pipeline(fb)
    # C1 shuffle: 200 realisations, identical pipeline incl halves/row axis
    sh_step = []; sh_rh = []; sh_row = []; sh_SL = []
    for real in range(gl.N_SHUF):
        fs = gl.shuffled_f(G, gl.SEED + 1000 * didx + real)
        ps = gl.single_pipeline(fs)
        sh_step.append(ps["stepRMS"]); sh_rh.append(ps["r_rowhalf"])
        sh_row.append(ps["rowStepRMS"]); sh_SL.append(ps["SL"])
        sh_rows.append(dict(det=det, realisation=real, stepRMS_sh=ps["stepRMS"],
                            r_rowhalf_sh=ps["r_rowhalf"], rowStepRMS_sh=ps["rowStepRMS"]))
    sh_step = np.array(sh_step); sh_rh = np.array(sh_rh); sh_row = np.array(sh_row)
    sh_SL = np.array(sh_SL)
    with np.errstate(invalid="ignore"):
        sigma_sh = np.nanstd(sh_SL, axis=0, ddof=1)
    med_sh = float(np.nanmedian(sh_step)); p95_rh = float(np.nanpercentile(sh_rh, 95))
    gate1 = bool(p["stepRMS"] > 2 * med_sh)
    gate2 = bool(np.isfinite(p["r_rowhalf"]) and p["r_rowhalf"] >= 0.5 and p["r_rowhalf"] > p95_rh)
    gate3 = bool(p["stepRMS"] >= 1.5 * p["rowStepRMS"])
    gate4 = bool(pb["stepRMS"] >= 0.5 * p["stepRMS"] and np.isfinite(pb["r_rowhalf"]) and pb["r_rowhalf"] >= 0.5)
    cand = bool(p["measurable"] and gate1 and gate2 and gate3 and gate4)
    # shuffle joint FP (gates 1-3 evaluated per realisation at the frozen
    # thresholds derived from this detector's shuffle ensemble; a
    # calibration diagnostic, stated as such)
    fp13 = int(np.sum((sh_step > 2 * med_sh) & (sh_rh >= 0.5) & (sh_rh > p95_rh) & (sh_step >= 1.5 * sh_row)))
    row = dict(prog=1026, filt="F146", det=det, exp=gl.EXP, date="2026-10-23",
               measurable=bool(p["measurable"]), n_bound=int(p["n_bound"]),
               stepRMS_seg=p["stepRMS"], stepRMS_raw=p["stepRMS_raw"],
               shuffle_med=med_sh, shuffle_p95_step=float(np.nanpercentile(sh_step, 95)),
               amp_ratio=(p["stepRMS"] / med_sh if med_sh else np.nan),
               detection_floor_2x=2 * med_sh,
               r_rowhalf=p["r_rowhalf"], r_rowhalf_sh_p95=p95_rh, r_rowhalf_sh_med=float(np.nanmedian(sh_rh)),
               r_rowpar=p["r_rowpar"],
               rowStepRMS_seg=p["rowStepRMS"], col_row_ratio=(p["stepRMS"] / p["rowStepRMS"] if p["rowStepRMS"] else np.nan),
               stepRMS_bright=pb["stepRMS"], r_rowhalf_bright=pb["r_rowhalf"],
               gate1_amp=gate1, gate2_rowhalf=gate2, gate3_coldom=gate3, gate4_bright=gate4,
               candidate=cand, shuffle_fp_gates13=fp13,
               median_sigma_sh=float(np.nanmedian(sigma_sh)),
               n_shuf_pass_amp=int(np.sum(sh_step > 2 * med_sh)),
               n_shuf_r_gt_p95=int(np.sum(sh_rh > p95_rh)))
    rows.append(row); per_det[det] = p
    for k in ("SL", "L", "P", "valid", "valid_b", "SL_top", "SL_bot", "SL_even", "SL_odd", "pseudoSE", "rowSL"):
        store[f"{det}__{k}"] = p[k]
    store[f"{det}__sigma_sh"] = sigma_sh
    store[f"{det}__SL_bright"] = pb["SL"]
    print(f"{det}: stepRMS {p['stepRMS']:.3e} sh_med {med_sh:.3e} ratio {row['amp_ratio']:.2f} "
          f"r_rowhalf {p['r_rowhalf']:.3f} (sh p95 {p95_rh:.3f}) col/row {row['col_row_ratio']:.2f} "
          f"bright {pb['stepRMS']:.3e}/{pb['r_rowhalf']:.3f} cand={cand}", flush=True)

M = pd.DataFrame(rows)
# r_xdet and classification
rx = {}
for det in gl.DET_ORDER:
    cs = [gl.pear(per_det[det]["SL"], per_det[o]["SL"]) for o in gl.DET_ORDER if o != det]
    cs = [c for c in cs if np.isfinite(c)]
    rx[det] = float(np.median(cs)) if cs else np.nan
M["r_xdet"] = M.det.map(rx)
M["r_xdet"] = M["r_xdet"].astype(float)
def classify(r):
    if not r["candidate"]:
        return ""
    if np.isfinite(r["r_xdet"]) and np.isfinite(r["r_rowhalf"]):
        if r["r_rowhalf"] - r["r_xdet"] >= 0.2: return "DETECTOR-SPECIFIC"
        if r["r_xdet"] >= r["r_rowhalf"] - 0.05: return "FIELD-COMMON"
    return "ORIGIN-UNRESOLVED"
M["classification"] = M.apply(classify, axis=1)
M["verdict"] = np.where(M["candidate"], "WITHIN-FRAME-STEP-CANDIDATE",
                        np.where(M["measurable"], "measured-null", "unmeasurable"))
M = M.sort_values("det").reset_index(drop=True)
M.to_csv(f"{W}/census.csv", index=False)
pd.DataFrame(sh_rows).to_csv(f"{W}/shuffle_dists.csv", index=False)
np.savez_compressed(f"{W}/step_store.npz", **store)

n_meas = int(M.measurable.sum()); n_cand = int(M.candidate.sum())
# leave-one-detector-out candidate count (dropping a detector cannot create
# candidates; it removes at most that detector's own candidate, and r_xdet
# classification is descriptive; count range reported as frozen)
loo = []
for det in gl.DET_ORDER:
    loo.append(int(M[(M.det != det)]["candidate"].sum()))
lines = [
    "muse_1026gain Stage A census (RULES.md frozen 2026-12-14T15:58Z; single frame per detector)",
    f"detectors {len(M)}; measurable {n_meas}; WITHIN-FRAME-STEP-CANDIDATE {n_cand}",
    f"gate singles (measurable): amp {int(M.gate1_amp.sum())}, rowhalf {int(M.gate2_rowhalf.sum())}, "
    f"coldom {int(M.gate3_coldom.sum())}, bright {int(M.gate4_bright.sum())}",
    f"median stepRMS_seg {M.stepRMS_seg.median():.4e} vs median shuffle floor {M.shuffle_med.median():.4e}",
    f"median r_rowhalf {M.r_rowhalf.median():.3f} vs median shuffle p95 {M.r_rowhalf_sh_p95.median():.3f}",
    f"median col/row {M.col_row_ratio.median():.3f}; median r_rowpar {M.r_rowpar.median():.3f}",
    f"median detection floor (2x shuffle med) {M.detection_floor_2x.median():.4e} "
    f"range {M.detection_floor_2x.min():.4e}-{M.detection_floor_2x.max():.4e}",
    f"median sigma_sh (per boundary) {M.median_sigma_sh.median():.4e}",
    f"shuffle calibration: pooled amp-gate passes {int(M.n_shuf_pass_amp.sum())} of {len(M)*gl.N_SHUF}; "
    f"r>p95 {int(M.n_shuf_r_gt_p95.sum())} of {len(M)*gl.N_SHUF}; joint FP gates1-3 {int(M.shuffle_fp_gates13.sum())}",
    f"leave-one-detector-out candidate count range {min(loo)}-{max(loo)}",
    "r_split/r_xfilt/epoch: NOT DEFINED (one exposure, one date, one filter); NOT measured, never a pass",
    "near-misses (>=3 of 4 gates, measurable):",
]
for r in M.itertuples():
    ng = int(r.gate1_amp) + int(r.gate2_rowhalf) + int(r.gate3_coldom) + int(r.gate4_bright)
    if r.measurable and ng >= 3 and not r.candidate:
        lines.append(f" {r.det}: gates {ng}/4 amp={r.gate1_amp} rh={r.gate2_rowhalf} coldom={r.gate3_coldom} "
                     f"bright={r.gate4_bright}; stepRMS {r.stepRMS_seg:.3e} x{r.amp_ratio:.2f} floor; "
                     f"r_rowhalf {r.r_rowhalf:.3f}; col/row {r.col_row_ratio:.2f}; bright {r.stepRMS_bright:.3e}/{r.r_rowhalf_bright:.3f}")
# pooled z
ztot = 0; ntot = 0; zmax = (0.0, "", -1)
allz = []
for det in gl.DET_ORDER:
    SL = store[f"{det}__SL"]; sg = store[f"{det}__sigma_sh"]
    z = SL / sg
    allz.extend(z[np.isfinite(z)].tolist())
    for c in range(31):
        if np.isfinite(z[c]):
            ntot += 1
            if abs(z[c]) > 3: ztot += 1
            if abs(z[c]) > abs(zmax[0]): zmax = (float(z[c]), det, c)
allz = np.array(allz)
lines.append(f"pooled per-boundary |z_sh|>3: {ztot} of {ntot} (expected {ntot*0.0027:.1f} if Gaussian "
             f"and shuffle sigma complete); real |z| p50/p95/p99 "
             f"{np.percentile(np.abs(allz),50):.2f}/{np.percentile(np.abs(allz),95):.2f}/{np.percentile(np.abs(allz),99):.2f}; "
             f"max z {zmax[0]:.2f} at {zmax[1]} boundary {zmax[2]}")
for det in gl.DET_ORDER:
    r = M[M.det == det].iloc[0]
    lines.append(f" {det}: verdict {r.verdict} class {r.classification} stepRMS {r.stepRMS_seg:.4e} "
                 f"floor2x {r.detection_floor_2x:.4e} r_rowhalf {r.r_rowhalf:.3f} r_rowpar {r.r_rowpar:.3f} "
                 f"r_xdet {r.r_xdet:.3f} col/row {r.col_row_ratio:.2f} bright {r.stepRMS_bright:.4e}/{r.r_rowhalf_bright:.3f}")
txt = "\n".join(lines) + "\n"
open(f"{W}/census_report.txt", "w").write(txt)
open(f"{W}/controls_summary.txt", "w").write(txt)
print(txt, flush=True)
