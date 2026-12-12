"""Gaia DR3 download for the second real Roman field: program 1083 (Orion Nebula region), all sources inside the
bounding box of the detector footprints padded by 4 arcmin (so isolation annuli are complete).

Inputs : work/trapezium/l2_index_1083.csv (from 04_l2_index.py 1083 r0108303)
Outputs: work/trapezium/queries/gaia_tiles_orion/*.csv (raw, logged), work/trapezium/gaia_orion.parquet
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/16_orion_gaia.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import qlog
import pandas as pd

d = pd.read_csv(os.path.join(W, "l2_index_1083.csv"))
d = d[d.file.str.startswith("r0108303")]
P = np.concatenate([np.array([float(x) for x in s.replace("POLYGON ICRS", "").split()]).reshape(-1, 2) for s in d.s_region])
pad = 4 / 60.0
r1, r2 = P[:, 0].min() - pad / np.cos(np.radians(P[:, 1].mean())), P[:, 0].max() + pad / np.cos(np.radians(P[:, 1].mean()))
d1, d2 = P[:, 1].min() - pad, P[:, 1].max() + pad
print("bounding box: ra %.4f..%.4f dec %.4f..%.4f" % (r1, r2, d1, d2))
cols = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "02_gaia_download.py")).read().split('cols = """')[1].split('"""')[0]
cols = " ".join(cols.split())
os.makedirs(os.path.join(qlog.QDIR, "gaia_tiles_orion"), exist_ok=True)
ra_e = np.linspace(r1, r2, 4); dec_e = np.linspace(d1, d2, 5)
frames = []
for i in range(len(ra_e) - 1):
    for j in range(len(dec_e) - 1):
        q = "SELECT %s FROM gaiadr3.gaia_source WHERE ra >= %.5f AND ra < %.5f AND dec >= %.5f AND dec < %.5f" % (cols, ra_e[i], ra_e[i + 1], dec_e[j], dec_e[j + 1])
        p = qlog.tap_async(qlog.GAIA_TAP, q, "gaia_tiles_orion/gaia_orion_tile_%d_%d" % (i, j), maxrec=400000)
        t = pd.read_csv(p); assert len(t) < 400000
        print(i, j, len(t), flush=True); frames.append(t)
g = pd.concat(frames, ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
g.to_parquet(os.path.join(W, "gaia_orion.parquet"))
qlog.note("gaia_orion", "merged %d Gaia tiles -> %d unique sources (Orion, program 1083 bounding box + 4')" % (len(frames), len(g)), file="work/trapezium/gaia_orion.parquet")
print(len(g), "sources;", g.astrometric_params_solved.value_counts().to_dict())
