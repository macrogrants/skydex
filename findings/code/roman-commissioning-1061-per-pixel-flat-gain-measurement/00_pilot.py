"""muse_1061flatpix 00_pilot: MECHANICS ONLY, before RULES freeze and
before any per-pixel gain statistic (no stack/covariance/RMS map viewed).
Checks on one frame (F146 wfi07 P01): (1) diff-array primary/bright masks
== rectangle-stamp unions exactly; (2) frames_new plane == plane refit
from the stored 32x32 grid G (plane_from_grid verbatim from
muse_bulgeskyflat); (3) per-frame timing + usable fractions + fractional
scatter level (med/MAD of f) used only to set validity thresholds."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL, l3io

EXP = "r0106101001001007001_0002"  # F146 P01 from muse_1061skyflat sample
DET, FILT = "wfi07", "F146"
fl = FILT.lower()
t0 = time.time()
f, uP, uB, info = FL.frame_f(EXP, DET, FILT)
t_frame = time.time() - t0
print(f"frame_f {t_frame:.1f}s shape={f.shape} info={info}", flush=True)

# (1) mask equivalence on the same catalogue
ckey = f"roman/public/1061/L4/{EXP}_{DET}_{fl}_cat.parquet"
cat = FL.fetch_cat(ckey)
primary, bright = FL.catalogue_masks(f.shape, cat)
stampP = FL.stamp_mask(f.shape, cat, 2)
pf = cat.column("psf_flux").to_numpy().astype(float)
with np.errstate(invalid="ignore", divide="ignore"):
    mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
sel = np.where(np.isfinite(mag) & (mag < 19))[0]
stampB = stampP | FL.stamp_mask(f.shape, cat, 8, sel=sel)
eqP = int((primary != stampP).sum()); eqB = int((bright != stampB).sum())
print(f"MASK_EQUIV primary_diff_px={eqP} bright_diff_px={eqB} ncat={cat.num_rows}", flush=True)
del cat, primary, bright, stampP, stampB

# (2) plane refit from stored grid vs frames_new coefficients
g = np.load(f"work/muse_1061skyflat/grids/{EXP}_{DET}_{fl}.npz")
G = g["G"].astype(np.float64)
ys, xs = np.where(np.isfinite(G)); vals = G[ys, xs]
u = (xs * 128.0 + 64.0 - 2043.5) / 2043.5; v = (ys * 128.0 + 64.0 - 2043.5) / 2043.5
A = np.column_stack([np.ones_like(u), u, v])
coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
a2, bx2, by2 = (float(c) for c in coef)
print(f"PLANE_REFIT a={a2:.6f} bx={bx2:.6f} by={by2:.6f} "
      f"vs frames_new a={info['plane_a']:.6f} bx={info['plane_bx']:.6f} by={info['plane_by']:.6f} "
      f"da={abs(a2-info['plane_a']):.3e} dbx={abs(bx2-info['plane_bx']):.3e} dby={abs(by2-info['plane_by']):.3e}", flush=True)

# (3) fractional scatter level (mechanics only)
vals = f[uP][::7].astype(np.float64)
med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
print(f"F_LEVEL med={med:.3e} mad_sigma={1.4826*mad:.4f} fracP={info['fracP']:.4f} fracB={info['fracB']:.4f}", flush=True)
ok = (eqP == 0 and eqB == 0 and abs(a2 - info['plane_a']) < 1e-3 * abs(info['plane_a']))
print("PILOT_PASS" if ok else "PILOT_FAIL", flush=True)
