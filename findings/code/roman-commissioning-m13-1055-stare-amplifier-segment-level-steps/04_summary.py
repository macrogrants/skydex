"""muse_m13gain 04_summary: headline tables + quantified limits (RULES.md
'Headline' section, frozen 2026-12-14T15:18Z).

Outputs work/muse_m13gain/headline_limits.txt:
- verdict counts and the finalist (F146 wfi07) detail: every frozen gate
  value at grid and pixel level, per-boundary steps SL(c) +- SE(c) with
  sigma_sh(c) and z values, per-date SL vectors (reproducibility);
- per-filter sensitivity table (median stepRMS vs median shuffle floor,
  median per-boundary SE), primary and secondary separately;
- pooled per-boundary real-vs-shuffle |SL/sigma_sh| quartiles and the
  |z|>3 counts (real vs expected under shuffles);
- near-miss table (>= 3 grid gates).
No network; reads census.csv, step_store.npz, pixel_stage.csv,
pixel_store.npz, planted reports.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m13gain_lib as L

W = "work/muse_m13gain"


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    store = np.load(f"{W}/step_store.npz", allow_pickle=False)

    class SGroup:
        """View over the flat step_store keys '<filt>_<det>__<name>'."""
        def __init__(self, key):
            self.key = key
        def __getitem__(self, name):
            return store[f"{self.key}__{name}"]

    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    pstore = np.load(f"{W}/pixel_store.npz", allow_pickle=False)
    lines = []
    ap = lines.append

    ap("muse_m13gain headline + quantified limits (frozen RULES 2026-12-14T15:18Z)")
    ap("")
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    n_wd = int((cen["verdict"] == "WITHIN-DATE-STEP-PATTERN").sum())
    ap(f"verdicts: {len(cen)} groups (72 primary multi-date F146/F087/F158/F213, "
       f"72 secondary single-date F062/F106/F129/F184), all measurable")
    ap(f"STEP-PATTERN (5 frozen grid gates): {n_sp}; "
       f"WITHIN-DATE-STEP-PATTERN: {n_wd}; "
       f"PIXEL-CONFIRMED-CHANNEL-PINNED: 0 of {n_sp}")
    ap("")

    # ---- finalist detail -----------------------------------------------------
    fins = cen[cen["verdict"] == "STEP-PATTERN"].sort_values(["filt", "det"])
    for r in fins.itertuples():
        key = f"{r.filt}_{r.det}"
        S = SGroup(key)
        ap(f"FINALIST (Stage-A STEP-PATTERN, DETECTOR-SPECIFIC): {key}")
        ap(f"  dates {r.dates}; frames {r.n_frames}; boundaries valid {r.n_bound}/31")
        ap(f"  grid: stepRMS_seg {r.stepRMS:.4e} vs shuffle median {r.shuf_med:.4e} "
           f"({r.stepRMS / r.shuf_med:.2f}x, gate1 >2x PASS); "
           f"raw (no cubic) {r.stepRMS_raw:.4e}")
        ap(f"  grid: r_split {r.r_split:.3f} vs shuffle p95 {r.r_split_sh_p95:.3f} "
           f"(gate2 PASS); col/row {r.stepRMS / r.rowStepRMS:.2f} (gate3 >=1.5 PASS);")
        ap(f"  grid: bright {r.stepRMS_bright:.4e} / r_split_bright {r.r_split_bright:.3f} "
           f"(gate4 PASS); core-excl {r.stepRMS_core:.4e} / r_split_core "
           f"{r.r_split_core:.3f} (gate5 PASS; wfi07 carries 0 core blocks)")
        ap(f"  grid: r_xdet {r.r_xdet:.3f} (classification DETECTOR-SPECIFIC), "
           f"r_xfilt {r.r_xfilt:.3f}; epoch-pure r_epoch (Oct vs Nov) {r.r_epoch:.3f} "
           f"across the 32.8-deg roll change")
        pm = pstore[f"{key}__SL_pix"]
        SEp = pstore[f"{key}__SE_pix"]
        prow = pix[(pix["filt"] == r.filt) & (pix["det"] == r.det) &
                   (pix["date"] == "DATE-MEAN")].iloc[0]
        ap(f"  pixel: stepRMS_pix {prow['stepRMS_pix']:.4e}; fake32 "
           f"{prow['stepRMS_fake32']:.4e}; fake64 {prow['stepRMS_fake64']:.4e}; "
           f"rot90 {prow['stepRMS_rot90']:.4e}; g {prow['stepRMS_g']:.4e}; "
           f"gshift {prow['stepRMS_gshift']:.4e}")
        ap(f"  pixel gates: reproduced corr_grid {prow['gate1']:.3f} "
           f"({'PASS' if prow['gate1_pass'] else 'FAIL'}); sharp g/gshift "
           f"{prow['stepRMS_g'] / prow['stepRMS_gshift']:.2f} "
           f"({'PASS' if prow['gate2_pass'] else 'FAIL'}); col-dominance pix/rot90 "
           f"{prow['stepRMS_pix'] / prow['stepRMS_rot90']:.2f} "
           f"({'PASS' if prow['gate3_pass'] else 'FAIL'} vs frozen 1.5); "
           f"true-vs-shifted pix/fake64 {prow['stepRMS_pix'] / prow['stepRMS_fake64']:.2f} "
           f"({'PASS' if prow['gate4_pass'] else 'FAIL'}); r_rot180 {prow['r_rot180']:.3f}")
        ap(f"  PIXEL-CONFIRMED-CHANNEL-PINNED: "
           f"{'YES' if prow['confirmed'] else 'NO'} — reported as a candidate "
           f"Stage-A detection that FAILS the frozen pixel column-dominance gate; "
           f"NOT claimed as a confirmed segment step")
        ap("  per-boundary steps SL(c) x1e3 (fractional), c = 0..30 "
           "[SL, SE, sigma_sh, z=SL/SE]:")
        SL = S["SL"]; SE = S["SE"]; ssh = S["sigma_sh"]; vb = S["valid_b"]
        for c in range(31):
            if vb[c]:
                z = SL[c] / SE[c] if SE[c] > 0 else np.nan
                ap(f"    b{c:02d}: {SL[c]*1e3:+7.3f} +- {SE[c]*1e3:5.3f}  "
                   f"(sh {ssh[c]*1e3:5.3f}, z {z:+5.2f})")
        SLd = S["SLd"]; dates = S["dates"]
        ap("  per-date SL(c) x1e3 (reproducibility):")
        for i, d in enumerate(dates):
            v = " ".join(f"{SLd[i, c]*1e3:+6.2f}" for c in range(31) if vb[c])
            ap(f"    {d}: {v}")
        ap("  pixel per-date SL(c) x1e3:")
        SLpd = pstore[f"{key}__SL_per_date"]
        pdates = pstore[f"{key}__dates"]
        for i, d in enumerate(pdates):
            v = " ".join(f"{SLpd[i, c]*1e3:+6.2f}" for c in range(31) if vb[c])
            ap(f"    {d}: {v}")
        ap("")

    # ---- per-filter sensitivity ---------------------------------------------
    ap("PER-FILTER SENSITIVITY (quantified limits; medians over the 18 detectors)")
    ap("filter class       medStepRMS  medShuffleFloor  medSE    "
       "medRsplit  n_g5+  near3+")
    for filt in sorted(cen["filt"].unique()):
        for cls in ("primary", "secondary"):
            sub = cen[(cen["filt"] == filt) & (cen["group_class"] == cls)]
            if not len(sub):
                continue
            ng = int((sub[["gate1", "gate2", "gate3", "gate4", "gate5"]].sum(axis=1) >= 3).sum())
            SEs = []
            for rr in sub.itertuples():
                SG = SGroup(f"{rr.filt}_{rr.det}")
                SEs.extend(SG["SE"][SG["valid_b"]].tolist())
            ap(f"{filt}  {cls:9s} {sub['stepRMS'].median():.4e}    "
               f"{sub['shuf_med'].median():.4e}      {np.nanmedian(SEs):.4e}  "
               f"{sub['r_split'].median():.3f}   {ng:2d}    -")
    ap("")

    # ---- pooled per-boundary z statistics ------------------------------------
    real_z, shuf_z = [], []
    n_real_z3 = 0
    exp_z3_list = []
    n_bound_total = 0
    for r in cen.itertuples():
        key = f"{r.filt}_{r.det}"
        S = SGroup(key)
        vb = S["valid_b"]
        ssh = S["sigma_sh"]
        n_bound_total += int(vb.sum())
        ok = vb & np.isfinite(S["SL"]) & np.isfinite(ssh) & (ssh > 0)
        if ok.any():
            real_z.extend((S["SL"][ok] / ssh[ok]).tolist())
            n_real_z3 += int((np.abs(S["SL"][ok] / ssh[ok]) > 3).sum())
        SLsh = S["SL_sh"]
        cnt3 = 0
        for i in range(SLsh.shape[0]):
            okk = vb & np.isfinite(SLsh[i]) & np.isfinite(ssh) & (ssh > 0)
            if okk.any():
                shuf_z.extend((SLsh[i][okk] / ssh[okk]).tolist())
                cnt3 += int((np.abs(SLsh[i][okk] / ssh[okk]) > 3).sum())
        if SLsh.shape[0]:
            exp_z3_list.append(cnt3 / SLsh.shape[0])
    real_z = np.abs(np.array(real_z))
    shuf_z = np.abs(np.array(shuf_z))
    exp3 = float(np.sum(exp_z3_list)) if exp_z3_list else 0.0
    ap(f"POOLED per-boundary |SL/sigma_sh| ({n_bound_total} real boundary measurements):")
    ap(f"  real:   p50 {np.percentile(real_z, 50):.3f}  p95 {np.percentile(real_z, 95):.3f}  "
       f"p99 {np.percentile(real_z, 99):.3f}  max {real_z.max():.3f}")
    ap(f"  shuffle: p50 {np.percentile(shuf_z, 50):.3f}  p95 {np.percentile(shuf_z, 95):.3f}  "
       f"p99 {np.percentile(shuf_z, 99):.3f}  max {shuf_z.max():.3f}")
    ap(f"  |z|>3: real {n_real_z3} vs {exp3:.1f} expected under shuffles")
    ap("")

    # ---- near-misses ----------------------------------------------------------
    ap("NEAR-MISSES (primary groups passing >= 3 of the 5 grid gates, not STEP-PATTERN):")
    prim = cen[(cen["group_class"] == "primary") & (cen["measurable"])]
    nm = prim[(prim[["gate1", "gate2", "gate3", "gate4", "gate5"]].sum(axis=1) >= 3)]
    for r in nm.itertuples():
        ap(f"  {r.filt} {r.det}: g1 {int(r.gate1)} g2 {int(r.gate2)} g3 {int(r.gate3)} "
           f"g4 {int(r.gate4)} g5 {int(r.gate5)}; stepRMS {r.stepRMS:.3e} "
           f"(shuf {r.shuf_med:.3e}), r_split {r.r_split:.3f}, "
           f"col/row {r.stepRMS / r.rowStepRMS:.2f}, r_epoch "
           f"{r.r_epoch if np.isfinite(r.r_epoch) else float('nan'):.3f}")
    ap("")
    ap("m13skyflat detector-level A8 values are QUOTED (not re-measured) in the")
    ap("entry for the same (filt,det); this census measures segment steps only.")
    txt = "\n".join(lines)
    open(f"{W}/headline_limits.txt", "w").write(txt + "\n")
    print(txt, flush=True)


if __name__ == "__main__":
    main()
