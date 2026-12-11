"""Units of the single-date filters of 2026-10-12 (F106, F129, F158) for the pixel stage only (no catalogue use).
Output: work/bulge2/units_e4.csv (same columns as units.csv)."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
ex = exposures().set_index("exp"); idx = pd.read_csv(os.path.join(OLD, "cat/index_f213.csv"))
def to_frame(p, ra0, dec0, roll):
    xi = (p[:, 0] - ra0) * np.cos(np.radians(dec0)); eta = p[:, 1] - dec0; a = np.radians(roll); c, s = np.cos(a), np.sin(a)
    return np.c_[c * xi - s * eta, s * xi + c * eta]
def from_frame(q, ra0, dec0, roll):
    a = np.radians(roll); c, s = np.cos(a), np.sin(a); xi = c * q[:, 0] + s * q[:, 1]; eta = -s * q[:, 0] + c * q[:, 1]
    return np.c_[ra0 + xi / np.cos(np.radians(dec0)), dec0 + eta]
e0 = ex.loc[idx.exp.iloc[0]]
tmpl = {r.det: to_frame(np.array(r.poly.split(), float).reshape(4, 2), e0.ra_ref, e0.dec_ref, e0.roll_ref) for r in idx[idx.exp == idx.exp.iloc[0]].itertuples()}
rows = []
for filt in ("F106", "F129", "F158"):
    for e, r in ex[ex.filt == filt].iterrows():
        for det in DETS:
            p = from_frame(tmpl[det], r.ra_ref, r.dec_ref, r.roll_ref)
            rows.append(dict(filt=filt, exp=e, det=det, mjd=r.mjd_mid, ep=r.ep, src="none", path="", col=-1, poly=" ".join("%.6f" % v for v in p.ravel())))
pd.DataFrame(rows).to_csv(os.path.join(WORK, "units_e4.csv"), index=False); print(len(rows), "units")
