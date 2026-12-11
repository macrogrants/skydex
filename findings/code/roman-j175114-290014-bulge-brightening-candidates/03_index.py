"""Index of every catalogue unit used by the multi-date search, with its sky polygon and the sky tiles it touches.
A unit is one (exposure, detector) catalogue (F213, F184, F062, F087) or one exposure column of the earlier agent's
F146 light-curve matrices (work/bulge/lc/f<field>_n<night>_<det>.npz; all 10 exposures of 09-15, 7 of the 35 of 09-29/30).
Tiles: 0.1 deg x 0.1 deg in (RA cos(-29.3), Dec).
Output: work/bulge2/units.csv, work/bulge2/tiles.json"""
import os, sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from matplotlib.path import Path

TS = 0.1; RA0 = 264.3; DEC0 = -31.6
ex = exposures().set_index("exp")
idx = pd.read_csv(os.path.join(OLD, "cat/index_f213.csv"))
def to_frame(p, ra0, dec0, roll):
    xi = (p[:, 0] - ra0) * np.cos(np.radians(dec0)); eta = p[:, 1] - dec0
    a = np.radians(roll); c, s = np.cos(a), np.sin(a)
    return np.c_[c * xi - s * eta, s * xi + c * eta]
def from_frame(q, ra0, dec0, roll):
    a = np.radians(roll); c, s = np.cos(a), np.sin(a)
    xi = c * q[:, 0] + s * q[:, 1]; eta = -s * q[:, 0] + c * q[:, 1]
    return np.c_[ra0 + xi / np.cos(np.radians(dec0)), dec0 + eta]
e0 = ex.loc[idx.exp.iloc[0]]
tmpl = {r.det: to_frame(np.array(r.poly.split(), float).reshape(4, 2), e0.ra_ref, e0.dec_ref, e0.roll_ref) for r in idx[idx.exp == idx.exp.iloc[0]].itertuples()}

rows = []
for filt in ["F213", "F184", "F062", "F087"]:
    for e, r in ex[ex.filt == filt].iterrows():
        for det in DETS:
            p = catpath(e, det, filt)
            rows.append(dict(filt=filt, exp=e, det=det, mjd=r.mjd_mid, ep=r.ep, src="cat", path=p or "", col=-1))
for f in sorted(glob.glob(os.path.join(OLD, "lc/f?_n?_wfi??.npz"))):
    z = np.load(f); exps = [str(x) for x in z["exp"]]; det = os.path.basename(f)[6:11]
    cols = range(len(exps)) if "_n1_" in f else np.round(np.linspace(1, len(exps) - 2, 7)).astype(int)
    for j in cols:
        r = ex.loc[exps[j]]
        rows.append(dict(filt="F146", exp=exps[j], det=det, mjd=r.mjd_mid, ep=r.ep, src="lc", path=f, col=int(j)))
U = pd.DataFrame(rows)
print("units:", U.groupby(["filt", "ep"]).size().to_dict(), " missing catalogue files:", (U.path == "").sum())
# polygons + tiles
gx = (np.arange(9) + 0.5) / 9
tiles = {}
polys = []
for k, u in enumerate(U.itertuples()):
    r = ex.loc[u.exp]
    p = from_frame(tmpl[u.det], r.ra_ref, r.dec_ref, r.roll_ref)
    polys.append(" ".join("%.6f" % v for v in p.ravel()))
    path = Path(p)
    ix0, ix1 = int(np.floor((p[:, 0].min() - RA0) * C0 / TS)), int(np.floor((p[:, 0].max() - RA0) * C0 / TS))
    iy0, iy1 = int(np.floor((p[:, 1].min() - DEC0) / TS)), int(np.floor((p[:, 1].max() - DEC0) / TS))
    for ix in range(ix0, ix1 + 1):
        for iy in range(iy0, iy1 + 1):
            X, Y = np.meshgrid(RA0 + (ix + gx) * TS / C0, DEC0 + (iy + gx) * TS)
            if path.contains_points(np.c_[X.ravel(), Y.ravel()]).any():
                tiles.setdefault(f"{ix}_{iy}", []).append(k)
U["poly"] = polys
U.to_csv(os.path.join(WORK, "units.csv"), index=False)
json.dump(dict(TS=TS, RA0=RA0, DEC0=DEC0, tiles=tiles), open(os.path.join(WORK, "tiles.json"), "w"))
n213 = [sum(U.filt.values[k] == "F213" for k in v) for v in tiles.values()]
print(len(tiles), "tiles;", sum(n > 0 for n in n213), "with F213; median units per tile", np.median([len(v) for v in tiles.values()]))
