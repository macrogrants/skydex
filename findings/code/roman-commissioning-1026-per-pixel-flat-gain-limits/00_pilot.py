"""muse_1026flatpix 00_pilot: MECHANICS ONLY, after RULES freeze and
before any per-pixel gain statistic (no H8 map/RMS/excess viewed).
Checks on one frame (F146 wfi07, the single 1026 exposure):
(1) frame measured twice through the identical path gives identical
usable masks and max|f1-f2| == 0, and identical e;
(2) diff-array primary mask == stamp-union mask exactly, and bright
mask == primary stamp UNION disc stamps exactly;
(3) plane lookup returns the frames_new.csv coefficients.
Levels printed (usable fractions) are mechanics only."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time
sys.path.insert(0, "code/muse_1026flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL

EXP = "r0102601001001001001_0001"
DET, FILT = "wfi07", "F146"
fl = FILT.lower()
t0 = time.time()
f1, uP1, uB1, e1, info1 = FL.frame_f(EXP, DET, FILT)
f2, uP2, uB2, e2, info2 = FL.frame_f(EXP, DET, FILT)
t_frame = time.time() - t0
_fin = np.isfinite(f1) & np.isfinite(f2)
maxdf = float(np.max(np.abs(f1[_fin].astype(np.float64) - f2[_fin].astype(np.float64)))) if f1.size else np.nan
maxde = float(np.max(np.abs(e1[_fin].astype(np.float64) - e2[_fin].astype(np.float64)))) if e1 is not None else np.nan
mask_eq = bool((uP1 == uP2).all() and (uB1 == uB2).all())
print(f"frame_f x2 {t_frame:.1f}s shape={f1.shape} info={info1}", flush=True)
print(f"REPEAT max|df|={maxdf:.3e} max|de|={maxde:.3e} masks_identical={mask_eq}", flush=True)
del f2, uP2, uB2, e2

ckey = f"roman/public/1026/L4/{EXP}_{DET}_{fl}_cat.parquet"
cat = FL.fetch_cat(ckey)
primary, bright = FL.catalogue_masks(f1.shape, cat)
stampP = FL.stamp_mask(f1.shape, cat, 2)
pf = FL._catcol(cat, "psf_flux").astype(float)
with np.errstate(invalid="ignore", divide="ignore"):
    mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
sel = np.where(np.isfinite(mag) & (mag < 19))[0]
stampB = stampP | FL.stamp_discs(f1.shape, cat, sel)
eqP = int((primary != stampP).sum()); eqB = int((bright != stampB).sum())
print(f"MASK_EQUIV primary_diff_px={eqP} bright_diff_px={eqB} ncat={cat.num_rows} nbright_disc={len(sel)}", flush=True)
del cat, primary, bright, stampP, stampB

a, bx, by, status, badq = FL.plane_lookup(EXP, DET, FILT)
print(f"PLANE_LOOKUP a={a:.6f} bx={bx:.6f} by={by:.6f} status={status} badq={badq!r} "
      f"vs info a={info1['plane_a']:.6f} bx={info1['plane_bx']:.6f} by={info1['plane_by']:.6f}", flush=True)
ok = (maxdf == 0.0 and maxde == 0.0 and mask_eq and eqP == 0 and eqB == 0
      and a == info1["plane_a"] and bx == info1["plane_bx"] and by == info1["plane_by"]
      and status == "OK")
print("PILOT_PASS" if ok else "PILOT_FAIL", flush=True)
