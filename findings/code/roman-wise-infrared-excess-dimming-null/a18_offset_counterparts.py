"""Channel A descriptive test (not a cut): for excess stars whose W3 (or W4) centroid is displaced from the W1 centroid,
does the Roman catalogue show a source at the displaced position? The W3-minus-W1 centroid vector (unWISE, epoch 2010.5)
is carried to the Roman epoch (the star moves by its Gaia proper motion over 16.3 yr; a background source does not) and
Roman catalogue sources within 2.0 arcsec of the predicted position are counted (sources within 0.7 arcsec of the star
excluded). Control: the same count at the position mirrored through the star (vector reversed), and at +-90 degrees.
Only stars with an offset of 3 to 10 arcsec are used so that test and control positions are distinct from the star."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *
S = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}); W = pd.read_csv(OUT + "/wise_image_checks.csv", dtype={"id": str}); M = S.merge(W, left_on="source_id", right_on="id"); rows = []
for r in M.itertuples():
    b = 3 if r.ex3 else 4; ra_c, dec_c = getattr(r, "w%d_ra" % b), getattr(r, "w%d_dec" % b)
    if not (np.isfinite(ra_c) and np.isfinite(r.w1_ra)): continue
    dE = (ra_c - r.w1_ra) * np.cos(np.radians(r.dec)) * 3600; dN = (dec_c - r.w1_dec) * 3600; off = np.hypot(dE, dN)
    if not (3.0 <= off <= 10.0): continue
    fn = OUT + "/roman/%s_neighbours.csv" % r.source_id
    if not os.path.exists(fn): continue
    N = pd.read_csv(fn); N = N[np.isfinite(N.sep) & (N.sep > 0.7)]; nE = N.sep * np.sin(np.radians(N.pa)); nN = N.sep * np.cos(np.radians(N.pa))
    pmE = (r.pmra if np.isfinite(r.pmra) else 0) * 16.3e-3; pmN = (r.pmdec if np.isfinite(r.pmdec) else 0) * 16.3e-3; o = dict(id=r.source_id, band=b, off=off, peak_snr=getattr(r, "w%d_peak_snr" % b))
    for nm, (vE, vN) in (("test", (dE, dN)), ("mirror", (-dE, -dN)), ("plus90", (-dN, dE)), ("minus90", (dN, -dE))):
        d = np.hypot(nE - (vE - pmE), nN - (vN - pmN)); k = d < 2.0; o["n_" + nm] = int(N[k].drop_duplicates("exp").shape[0] > 0) if False else int(k.any()); o["ab_" + nm] = float(N.ab[k].min()) if k.any() else np.nan
        o["ab20_" + nm] = int((k & (N.ab < 22.5)).any())
    rows.append(o)
R = pd.DataFrame(rows); R.to_csv(OUT + "/offset_counterparts.csv", index=False)
print("stars with centroid offset 3-10 arcsec and a Roman catalogue:", len(R))
for nm in ("test", "mirror", "plus90", "minus90"): print("%-8s any Roman source within 2 arcsec: %4d (%.1f%%)   brighter than AB 22.5: %4d (%.1f%%)" % (nm, R["n_" + nm].sum(), 100 * R["n_" + nm].mean(), R["ab20_" + nm].sum(), 100 * R["ab20_" + nm].mean()))
