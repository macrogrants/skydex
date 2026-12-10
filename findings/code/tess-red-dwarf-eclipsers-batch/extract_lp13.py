"""Phase-folded light curve of LP 13-133 (TIC 435680606) for the Skydex batch graph, from the cached VSX-package
photometry in oddball-worlds data/vsx/lc (TESS-SPOC, ZTF r). Elements = the VSX submission (analysis json).
Writes CSV: series, phase, rel_flux, rel_flux_err. Run with oddball-worlds' uv env, cwd = repo."""
import json, sys
import numpy as np
import pandas as pd
an = json.load(open("data/vsx/analysis_435680606.json"))
P, T0b, T0h, ph2 = an["period"], an["epoch_bjd_tdb"], an["epoch_hjd_utc"], an["ph2"]
def ph(t, t0):
    x = ((t - t0) / P) % 1.0
    return np.where(x >= 0.75, x - 1.0, x)  # range [-0.25, 0.75)
def ooe(p):
    return (np.abs(p) > 0.02) & (np.abs(p - ph2) > 0.02)
rows = []
d = pd.read_parquet("data/vsx/lc/tess/565629811152693376.parquet")
d = d[(d["product"] == "TESS-SPOC") & (d.quality == 0) & (d.exptime < 700) & np.isfinite(d.flux)].copy()
d["ph"] = ph(d.time.to_numpy() + 2457000.0, T0b)
d["rel"] = np.nan
for s, g in d.groupby("sector"):
    d.loc[g.index, "rel"] = g.flux / np.median(g.flux[ooe(g.ph.to_numpy())])
edges = np.arange(-0.25, 0.7500001, 0.002)
idx = np.digitize(d.ph, edges) - 1
for i in range(len(edges) - 1):
    v = d.rel.to_numpy()[idx == i]
    if len(v) >= 3:
        rows.append(("TESS-SPOC", round(0.5 * (edges[i] + edges[i + 1]), 4), round(float(np.median(v)), 5),
                     round(float(1.2533 * np.std(v) / np.sqrt(len(v))), 5)))
z = pd.read_parquet("data/vsx/lc/ztf/565629811152693376.parquet")
z = z[(z.filtercode == "zr") & (z.catflags == 0)].copy()
zp = ph(z.hjd.to_numpy(), T0h)
m0 = np.median(z.mag.to_numpy()[ooe(zp)])
for p_, mg, e in zip(zp, z.mag, z.magerr):
    f = 10 ** (-0.4 * (mg - m0))
    rows.append(("ZTF r", round(float(p_), 4), round(float(f), 4), round(float(0.921 * f * e), 4)))
out = pd.DataFrame(rows, columns=["series", "phase", "rel_flux", "rel_flux_err"])
out.to_csv(sys.argv[1], index=False)
print(out.groupby("series").agg(n=("phase", "size"), min_flux=("rel_flux", "min")).to_string())
print("sectors", sorted(d.sector.unique()), "P", P, "T0 BJD_TDB", T0b, "ph2", ph2)
