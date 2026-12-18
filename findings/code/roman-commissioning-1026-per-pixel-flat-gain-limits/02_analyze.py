"""muse_1026flatpix 02_analyze: cross-detector descriptives and the
frozen Branch-B summaries (RULES.md). Reads detectors.csv, bands.csv
and stride-4 H maps; writes analyzed_detectors.csv (detectors +
r_xdet) and controls_summary.txt. No new pixel reads. Reproducibility
verdicts are 0/18 by construction (n_exp=1) and are not recomputed
from these descriptives."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1026flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL

OUT = "work/muse_1026flatpix"
FILT = "F146"

D = pd.read_csv(f"{OUT}/detectors.csv", dtype={"exp": str})
B = pd.read_csv(f"{OUT}/bands.csv")
maps = {}
for det in D.det.astype(str):
    z = np.load(f"{OUT}/stride4/{FILT}_{det}.npz")
    maps[det] = (z["H_s4"].astype(np.float64), z["hv_s4"])
r_xdet = {}
r_xdet_all = []
for det, (m, v) in maps.items():
    rs = []
    for det2, (m2, v2) in maps.items():
        if det2 == det:
            continue
        r = FL.pearson(m, m2, v & v2)
        rs.append(r)
    r_xdet[det] = float(np.nanmedian(rs)) if rs else np.nan
    r_xdet_all.append(r_xdet[det])
D["r_xdet"] = D.det.astype(str).map(r_xdet)
D.to_csv(f"{OUT}/analyzed_detectors.csv", index=False)

ok = D[D.status == "OK"] if "status" in D else D
msf = ok[ok.measurable_singleframe.astype(str).isin(["True", "true", "1"])] if "measurable_singleframe" in ok else ok
def med(c, df=msf):
    return float(np.nanmedian(df[c])) if len(df) and c in df else np.nan
def rng(c, df=msf):
    return (float(np.nanmin(df[c])), float(np.nanmax(df[c]))) if len(df) and c in df else (np.nan, np.nan)
def tiles():
    t = B[B.band_kind == "tile"] if len(B) else B
    out = {}
    for det, g in t.groupby("det"):
        out[str(det)] = int(((g.a_pix ** 2) > (g.a_err ** 2)).sum())
    return out
TL = tiles()
lines = []
lines.append("muse_1026flatpix controls summary (Branch B descriptive; RULES frozen 2026-12-14T16:43Z)")
lines.append(f"detectors measured OK: {len(ok)}; measurable-singleframe: {len(msf)}; "
             f"REPRODUCIBLE-PERPIXEL-FLAT: 0/{len(D)} BY CONSTRUCTION (n_exp=1, r_split undefined)")
for c in ("A_pix", "A_err", "A_ex", "A_ex_lo", "A_ex_hi", "UL_total", "A_pix_b", "A_ex_b",
          "r_brightcorr", "r_xdet", "r_rot", "abs_r_roll_med", "abs_r_roll_max",
          "C1_Verr_shuffle_std", "C2_perm_rms_maxdev", "tiles_excess_pos"):
    lo, hi = rng(c)
    lines.append(f"{c}: median {med(c):.6g} range [{lo:.6g}, {hi:.6g}] (n={len(msf)})")
lines.append(f"tile breadth (tiles with var>A_err^2 of 16): {TL}")
lines.append("C1 err-shuffle: V_err std over 20 permutations (expected 0: mean(e^2) is permutation-invariant; degenerate mechanics check).")
lines.append("C2 pixel permutation: max |RMS_perm - RMS_raw| over 5 permutations (expected 0: permutation cannot change an RMS).")
lines.append("C3 rolls: |corr(H, roll(H))| medians/maxima above are spatial-correlation descriptives, not RMS floors.")
txt = "\n".join(lines) + "\n"
open(f"{OUT}/controls_summary.txt", "w").write(txt)
print(txt)
print(D[["det", "status", "verdict", "A_pix", "A_err", "A_ex", "A_ex_lo", "A_ex_hi", "r_xdet", "tiles_excess_pos"]].to_string(index=False))
