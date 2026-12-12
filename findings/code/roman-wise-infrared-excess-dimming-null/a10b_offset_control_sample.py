"""Channel A control for the WISE centroid-offset test: 400 non-excess stars of the main sample (W3 quality, |Sigma3| < 1.5,
0.8 < R3 < 1.2, W3 S/N >= 5) drawn to match the W3 S/N distribution of the W3-excess stars (seeded).
Output: offset_control_cand.csv (then a10_wise_images.py on it -> wise_image_checks_offset_control.csv)"""
import sys, numpy as np, pandas as pd
from astropy.coordinates import SkyCoord; import astropy.units as u
sys.path.insert(0, "code/dyson"); from a_lib import OUT
T = pd.read_parquet(OUT + "/matched.parquet"); T = T[T.region == "CLEAN"]; T = T[np.abs(SkyCoord(T.ra.values * u.deg, T.dec.values * u.deg).galactic.b.deg) >= 11]
E = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}); E = E[E.ex3]; N = T[T.q3 & (T.S3.abs() < 1.5) & (T.R3 > 0.8) & (T.R3 < 1.2) & (T.w3snr >= 5)].copy()
rng = np.random.default_rng(7); N = N.sample(frac=1, random_state=7).sort_values("w3snr"); sn = N.w3snr.values; used = set(); pick = []
for s in rng.choice(E.w3snr.values, 400, replace=False):
    j = np.searchsorted(sn, s)
    for d in range(0, 2000):
        hit = [jj for jj in (j + d, j - d) if 0 <= jj < len(sn) and jj not in used]
        if hit: used.add(hit[0]); pick.append(hit[0]); break
C = N.iloc[pick]; C = C.assign(id=C.source_id.astype(str))[["id", "ra", "dec", "pmra", "pmdec", "w3snr", "R3", "S3", "w1mpro", "w3mpro"]]; C.to_csv(OUT + "/offset_control_cand.csv", index=False); print(len(C), "control stars; W3 S/N median %.1f (excess stars %.1f)" % (C.w3snr.median(), E.w3snr.median()))
