"""Task 1 (geometric part): footprint of every filter/epoch of program 1054 and the area with N dates per filter.
Detector outlines are taken from the s_region polygons of one F213 exposure, expressed in the frame of that exposure's
(ra_ref, dec_ref, roll_ref), and applied to every exposure (checked against real polygons of exposures at other rolls).
Output: work/bulge2/map_filter_epoch.csv, map_area_ndates.csv, map_footprint.png, footprint_grid.npz"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from matplotlib.path import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ex = exposures()
idx = pd.read_csv(os.path.join(OLD, "cat/index_f213.csv"))
def polys_of(exp):
    g = idx[idx.exp == exp]
    return {r.det: np.array(r.poly.split(), float).reshape(4, 2) for r in g.itertuples()}
def to_frame(p, ra0, dec0, roll):
    xi = (p[:, 0] - ra0) * np.cos(np.radians(dec0)); eta = p[:, 1] - dec0
    a = np.radians(roll); c, s = np.cos(a), np.sin(a)
    return np.c_[c * xi - s * eta, s * xi + c * eta]
def from_frame(q, ra0, dec0, roll):
    a = np.radians(roll); c, s = np.cos(a), np.sin(a)
    xi = c * q[:, 0] + s * q[:, 1]; eta = -s * q[:, 0] + c * q[:, 1]
    return np.c_[ra0 + xi / np.cos(np.radians(dec0)), dec0 + eta]
e0 = ex[ex.exp == idx.exp.iloc[0]].iloc[0]
tmpl = {d: to_frame(p, e0.ra_ref, e0.dec_ref, e0.roll_ref) for d, p in polys_of(e0.exp).items()}
# check on the F213 exposure with the most different roll
f213 = ex[ex.filt == "F213"]; e1 = f213.iloc[(f213.roll_ref - e0.roll_ref).abs().values.argmax()]
worst = max(np.abs(from_frame(tmpl[d], e1.ra_ref, e1.dec_ref, e1.roll_ref) - p).max() for d, p in polys_of(e1.exp).items())
print(f"template check: roll {e0.roll_ref:.2f} -> {e1.roll_ref:.2f}, worst corner error {worst*3600:.2f} arcsec")
assert worst * 3600 < 3
# raster
STEP = 0.004
ra_g = np.arange(264.3, 269.6, STEP / C0); dec_g = np.arange(-31.6, -26.8, STEP)
RA, DEC = np.meshgrid(ra_g, dec_g); pts = np.c_[RA.ravel(), DEC.ravel()]
cell = STEP * STEP                                  # deg^2 per grid cell
cnt = {}
for (f, ep), g in ex.groupby(["filt", "ep"]):
    c = np.zeros(len(pts), np.int16)
    for r in g.itertuples():
        for d, q in tmpl.items():
            p = from_frame(q, r.ra_ref, r.dec_ref, r.roll_ref)
            m = (pts[:, 0] > p[:, 0].min()) & (pts[:, 0] < p[:, 0].max()) & (pts[:, 1] > p[:, 1].min()) & (pts[:, 1] < p[:, 1].max())
            ii = np.nonzero(m)[0]
            c[ii[Path(p).contains_points(pts[ii])]] += 1
    cnt[(f, ep)] = c.reshape(RA.shape)
rows = []
for (f, ep), c in cnt.items():
    g = ex[(ex.filt == f) & (ex.ep == ep)]
    rows.append(dict(filt=f, epoch=ep, date=EP_DATE[ep], n_exp=len(g), exptime=g.exptime.median(), mjd_first=g.mjd_mid.min(), mjd_last=g.mjd_mid.max(),
                     n_pointings=len(np.unique(np.round(g.ra_ref, 2).astype(str) + np.round(g.dec_ref, 2).astype(str))),
                     area_deg2=(c > 0).sum() * cell, area_ge2exp=(c > 1).sum() * cell, median_nexp=np.median(c[c > 0])))
T = pd.DataFrame(rows).sort_values(["filt", "epoch"]); T.to_csv(os.path.join(WORK, "map_filter_epoch.csv"), index=False)
pd.set_option("display.width", 200); print(T.round(3).to_string(index=False))
rows = []
for f in sorted(set(k[0] for k in cnt)):
    nd = sum((c > 0).astype(int) for (ff, ep), c in cnt.items() if ff == f)
    rows.append(dict(filt=f, **{f"area_{n}dates": (nd == n).sum() * cell for n in (1, 2, 3, 4)}, area_ge2=(nd >= 2).sum() * cell))
A = pd.DataFrame(rows); A.to_csv(os.path.join(WORK, "map_area_ndates.csv"), index=False); print(A.round(3).to_string(index=False))
np.savez_compressed(os.path.join(WORK, "footprint_grid.npz"), ra=ra_g, dec=dec_g, **{f"{f}_{ep}": c for (f, ep), c in cnt.items()})
fig, ax = plt.subplots(2, 4, figsize=(20, 9.5))
for a, f in zip(ax.ravel(), ["F213", "F184", "F062", "F146", "F087", "F106", "F129", "F158"]):
    nd = sum((c > 0).astype(int) for (ff, ep), c in cnt.items() if ff == f)
    im = a.imshow(nd, origin="lower", extent=[ra_g[0], ra_g[-1], dec_g[0], dec_g[-1]], vmin=0, vmax=4, cmap="viridis", aspect=1 / C0)
    a.invert_xaxis(); a.set_title(f"{f}: number of dates (" + ", ".join(ep for (ff, ep) in cnt if ff == f) + ")"); a.set_xlabel("RA"); a.set_ylabel("Dec")
    plt.colorbar(im, ax=a, shrink=0.8)
plt.tight_layout(); plt.savefig(os.path.join(WORK, "map_footprint.png"), dpi=70)
