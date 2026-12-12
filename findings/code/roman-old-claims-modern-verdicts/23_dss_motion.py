"""Proper motion of a star from its position on the first-epoch Digitized Sky Survey plate (1950s for POSS-I) to Gaia DR3 (2016.0),
independent of the Gaia proper motion: the plate is tied to Gaia stars moved back to the plate epoch with their own motions.

Usage : 23_dss_motion.py <id> <ra> <dec> <claimed pm arcsec/yr> <claimed PA deg> [gaia pmra pmdec mas/yr | - -] [survey]
        (ra, dec: Gaia DR3 position of the star, epoch 2016.0)
Output: appends one row to work/oldpapers/luyten/dss_motion.csv and writes <id>_dss.png

Method: 7 x 7 arcmin cutout; sources = local maxima above 6 sigma of the smoothed plate density, centroids by moments in a 7-pixel box;
linear (six-parameter) fit of plate pixels to the tangent plane of the Gaia reference stars (G < 18.5, moved to the plate epoch),
clipped at 1 arcsec; the target is the unmatched plate source nearest to the position predicted by (a) the claimed motion and (b) the
Gaia or catalogue motion; both distances are reported, and the motion implied by the chosen source.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o, sheetlib as sl
import numpy as np, pandas as pd
from scipy import ndimage
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import warnings

OUT = os.path.join(o.W, "luyten"); os.makedirs(OUT, exist_ok=True)
tid, ra, dec, pmc, pac = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
gpm = None
if len(sys.argv) > 7 and sys.argv[6] != "-": gpm = (float(sys.argv[6]), float(sys.argv[7]))
survey = sys.argv[8] if len(sys.argv) > 8 else ("poss1_red" if dec > -30 else "poss2ukstu_red")
from astropy.wcs import WCS
from astropy.time import Time
d, h = sl.dss(ra, dec, 7.0, survey)
if d is None: print(tid, "no DSS image"); sys.exit(0)
with warnings.catch_warnings():
    warnings.simplefilter("ignore"); w = WCS(h, naxis=2)
ds = str(h.get("DATE-OBS", ""))[:10]
ep = float(Time(ds + "T00:00:00", format="isot").jyear)
sm = ndimage.gaussian_filter(d - ndimage.median_filter(d, 25), 1.0)
sig = 1.4826 * np.median(np.abs(sm - np.median(sm)))
mx = (sm == ndimage.maximum_filter(sm, 5)) & (sm > 6 * sig)
ys, xs = np.where(mx); src = []
for y, x in zip(ys, xs):
    if 4 <= x < d.shape[1] - 4 and 4 <= y < d.shape[0] - 4:
        b = sm[y - 3:y + 4, x - 3:x + 4]; b = np.clip(b - np.min(b), 0, None); yy, xx = np.mgrid[-3:4, -3:4]
        src.append((x + (b * xx).sum() / b.sum(), y + (b * yy).sum() / b.sum(), sm[y, x] / sig))
S = pd.DataFrame(src, columns=["x", "y", "snr"])
g = sl.gaia_cone(ra, dec, 215, "dssmot_" + tid, glim=18.5)
g = g[np.isfinite(g.pmra)].reset_index(drop=True)
gr, gd = sl.gaia_at(g, ep); gx, gy = o.tan_forward(gr, gd, ra, dec)
r0, d0 = w.all_pix2world(S.x.values, S.y.values, 0); sx, sy = o.tan_forward(r0, d0, ra, dec)       # first guess from the plate WCS
istarget = g.r < 1.0
from scipy.spatial import cKDTree
A = None
for tol in (4.0, 2.0, 1.0, 1.0):
    px, py = (sx, sy) if A is None else (A[0][0] * S.x + A[0][1] * S.y + A[0][2], A[1][0] * S.x + A[1][1] * S.y + A[1][2])
    t = cKDTree(np.c_[gx[~istarget], gy[~istarget]]); dd, j = t.query(np.c_[px, py]); m = dd < tol
    M = np.c_[S.x[m], S.y[m], np.ones(m.sum())]
    A = (np.linalg.lstsq(M, gx[~istarget][j[m]], rcond=None)[0], np.linalg.lstsq(M, gy[~istarget][j[m]], rcond=None)[0])
px = A[0][0] * S.x + A[0][1] * S.y + A[0][2]; py = A[1][0] * S.x + A[1][1] * S.y + A[1][2]
dd, j = cKDTree(np.c_[gx[~istarget], gy[~istarget]]).query(np.c_[px, py]); m = dd < 1.0
rms = float(np.sqrt(np.mean(dd[m] ** 2))); S["px"] = px; S["py"] = py; S["matched"] = dd < 1.5
dt = 2016.0 - ep
pred_claim = (-pmc * np.sin(np.radians(pac)) * dt, -pmc * np.cos(np.radians(pac)) * dt)
pred_gaia = (-gpm[0] / 1000 * dt, -gpm[1] / 1000 * dt) if gpm else None
U = S[~S.matched].copy()
U["d_claim"] = np.hypot(U.px - pred_claim[0], U.py - pred_claim[1])
U["d_gaia"] = np.hypot(U.px - pred_gaia[0], U.py - pred_gaia[1]) if gpm else np.nan
U["d_zero"] = np.hypot(U.px, U.py)
rec = dict(id=tid, survey=survey, plate_date=ds, plate_epoch=ep, baseline_yr=dt, n_ref=int(m.sum()), fit_rms_arcsec=rms, claim_pm=pmc, claim_pa=pac,
           pred_claim_east=pred_claim[0], pred_claim_north=pred_claim[1], pred_gaia_east=pred_gaia[0] if gpm else np.nan, pred_gaia_north=pred_gaia[1] if gpm else np.nan)
near = U[(U.d_claim < 6) | (U.d_gaia < 6) | (U.d_zero < 4)].sort_values("snr", ascending=False)
if len(near):
    b = near.iloc[0]
    rec.update(found_east=float(b.px), found_north=float(b.py), found_snr=float(b.snr), dist_from_claim=float(b.d_claim), dist_from_gaia=float(b.d_gaia) if gpm else np.nan,
               pm_measured_mas_yr=float(1000 * np.hypot(b.px, b.py) / dt), pa_measured=float(np.degrees(np.arctan2(-b.px, -b.py)) % 360), pm_err_mas_yr=float(1000 * rms * 1.4 / dt), n_candidates=int(len(near)))
else:
    rec.update(found_east=np.nan, note="no unmatched plate source within 6 arcsec of either prediction or 4 arcsec of the 2016 position (blended with another star or below the plate limit)")
f = os.path.join(OUT, "dss_motion.csv"); R = pd.read_csv(f) if os.path.exists(f) else pd.DataFrame()
R = pd.concat([R[R.id != tid] if len(R) else R, pd.DataFrame([rec])], ignore_index=True); R.to_csv(f, index=False)
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rec.items()})
half = max(25.0, 1.3 * np.hypot(*pred_claim))
im, _, lab = sl.dss_northup(ra, dec, half, survey, scale=0.85)
fig, ax = plt.subplots(figsize=(5.2, 5.4)); ax.imshow(sl.stretch(im, 2, 99.9, asinh=False), origin="lower", cmap="gray_r", extent=[half, -half, -half, half], interpolation="nearest")
ax.plot([0], [0], "+", color="cyan", ms=16, label="Gaia DR3 position 2016.0"); ax.plot([pred_claim[0]], [pred_claim[1]], "x", color="red", ms=12, label="where the claimed motion puts it at %s" % ds)
if gpm: ax.plot([pred_gaia[0]], [pred_gaia[1]], "o", mfc="none", color="lime", ms=12, label="where the modern motion puts it")
if np.isfinite(rec.get("found_east", np.nan)): ax.plot([rec["found_east"]], [rec["found_north"]], "s", mfc="none", color="orange", ms=16, label="plate source used")
ax.legend(fontsize=6, loc="upper right"); ax.set_title("%s  %s %s (N up, E left)" % (tid, lab, ds), fontsize=8); ax.set_xlabel("east offset (arcsec)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, tid + "_dss.png"), dpi=80); plt.close(fig)
