"""Group C, measurement (i) of the amendment of 2026-12-12 05:31 UTC: Roman 2026 position minus Gaia DR3 (2016.0) position.

Input : a 22_phot.py output (rows for <C>_target, <C>_ref*, optional <C>_claimpos) and the positions file that seeded it.
Method: for each exposure covering the target, the target offset from its seeded position (dx, dy, arcsec east/north) is
        corrected by the median offset of the reference stars measured in the same exposure (their own Gaia motions applied),
        then the seeding motion x (epoch - 2016.0) is added back. Motion = offset / (epoch - 2016.0).
        Uncertainty: scatter of the reference-star offsets in that exposure (standard error of their median, at least
        0.02 arcsec per coordinate for the Gaia position and centroid of a single exposure), divided by the time base.
Rule  : (as written 05:31 UTC) "confirmed" if |measured - claimed| < 25 per cent of the claim; "refined" if the star is the
        right one but differs by more; "refuted" if the only star at the place moves less than half the claim and no star
        within 1 degree has the claimed motion.
Usage : 32_roman_motion.py <phot.csv> <positions.csv> <C id> <claim mas/yr> <claim PA deg> [out.csv]
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import sys
import numpy as np, pandas as pd

ph, pos, cid, mu, pa = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
out = sys.argv[6] if len(sys.argv) > 6 else None
R = pd.read_csv(ph); P = pd.read_csv(pos).set_index("id")
R = R.dropna(subset=["dx_arcsec"])
tgt = R[R.id == cid + "_target"]; refs = R[R.id.str.startswith(cid + "_ref")]
cl = np.array([mu * np.sin(np.radians(pa)), mu * np.cos(np.radians(pa))])
seed = P.loc[cid + "_target", ["pmra", "pmdec"]].astype(float).values
rows = []
for t in tgt.itertuples():
    rr = refs[refs.exp == t.exp]
    n = len(rr)
    cx, cy = (rr.dx_arcsec.median(), rr.dy_arcsec.median()) if n else (0.0, 0.0)
    sx = max(1.2533 * rr.dx_arcsec.std() / np.sqrt(n), 0.02) if n > 1 else 0.05
    sy = max(1.2533 * rr.dy_arcsec.std() / np.sqrt(n), 0.02) if n > 1 else 0.05
    dt = t.epoch - 2016.0
    oe = seed[0] * dt / 1e3 + t.dx_arcsec - cx; on = seed[1] * dt / 1e3 + t.dy_arcsec - cy
    pmx, pmy = oe / dt * 1e3, on / dt * 1e3
    m = np.hypot(pmx, pmy); a = np.degrees(np.arctan2(pmx, pmy)) % 360
    d = np.hypot(pmx - cl[0], pmy - cl[1])
    rows.append(dict(id=cid, exp=t.exp, det=t.det, filt=t.filt, epoch=round(t.epoch, 4), n_ref=n, ref_corr_e=round(cx, 4), ref_corr_n=round(cy, 4),
                     sat=t.sat, offset_e_arcsec=round(oe, 3), offset_n_arcsec=round(on, 3), err_e_arcsec=round(sx, 3), err_n_arcsec=round(sy, 3),
                     pmra_mas_yr=round(pmx, 1), pmdec_mas_yr=round(pmy, 1), pm_mas_yr=round(m, 1), pa_deg=round(a, 1),
                     pm_err_mas_yr=round(np.hypot(sx, sy) / np.sqrt(2) / dt * 1e3, 1), claim_mas_yr=mu, claim_pa=pa,
                     diff_from_claim_frac=round(d / mu, 3)))
T = pd.DataFrame(rows)
pd.set_option("display.width", 250); print(T.to_string(index=False))
if len(T) > 1:
    w = 1 / T.pm_err_mas_yr ** 2
    pmx = (T.pmra_mas_yr * w).sum() / w.sum(); pmy = (T.pmdec_mas_yr * w).sum() / w.sum()
    print("weighted mean: pm %.1f mas/yr at PA %.1f deg, +/- %.1f; |diff from claim| = %.0f%% of the claim" % (
        np.hypot(pmx, pmy), np.degrees(np.arctan2(pmx, pmy)) % 360, 1 / np.sqrt(w.sum()), 100 * np.hypot(pmx - cl[0], pmy - cl[1]) / mu))
cp = R[R.id == cid + "_claimpos"]
if len(cp):
    print("\nAt the position predicted by the claim (centroid starts there and may wander to the nearest light):")
    print(cp[["exp", "filt", "ab", "dx_arcsec", "dy_arcsec", "conc", "peak"]].to_string(index=False))
if out: T.to_csv(out, index=False)
