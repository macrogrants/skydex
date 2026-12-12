#!/usr/bin/env python
"""Do the multi-filter mosaic blocks that bracket the two F146 series show the candidate dimmed?

  17_bracket_blocks.py <out json>
Program 1055 took short dithered blocks in other filters (and 8 + 12 F146 exposures) before and after each series.
For the filters observed on both dates (F146, F087, F213) the star's flux ratio date 0 / date 1 in the per-visit
coadd catalogues (work/m13/colors, read-only) is compared with the same ratio for comparison stars within 90 arcsec
and a factor 2.5 in flux.  A block that fell in an eclipse would lower the star's ratio relative to the comparison
stars.  The table also gives, for each block, its time relative to the event of that date and which period aliases
(33.23884 d / N) would put an eclipse (half-width 0.46 h) on it.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np, pandas as pd
from astropy.time import Time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
COL = os.path.join(ROOT, "work", "m13", "colors")
RA, DEC = 250.322290, 36.600407
T0 = {0: 61315.55366, 1: 61348.79345}        # mid-event MJD (UTC)
DT = 33.23884 * 24.0; HALF = 0.46
vis = pd.read_csv(os.path.join(ROOT, "work", "m13", "results", "datamap_visits.csv"))
blocks = []
for _, r in vis.iterrows():
    if r.dither == "NONE": continue
    date = 0 if r.obs.startswith("r01055010") else 1
    a = (Time(r.start).mjd - T0[date]) * 24.0; b = (Time(r["last"]).mjd + r.exptime / 86400.0 - T0[date]) * 24.0
    Ns = [N for N in range(1, 87) if any(abs(abs(t) - DT / N * m) < HALF for t in np.linspace(a, b, 9) for m in (1,))]
    blocks.append(dict(obs=r.obs, date=date, filt=r.filt.lower(), n_exp=int(r.n_exp), h_from_event=[round(a, 3), round(b, 3)], aliases_N_with_eclipse_on_block=Ns))


def load(v, f):
    p = os.path.join(COL, f"{v}_{f}.parquet")
    return pd.read_parquet(p) if os.path.exists(p) else None


def near(d, rad):
    s = np.hypot((d.ra_psf - RA) * np.cos(np.radians(DEC)), d.dec_psf - DEC) * 3600
    return d[s < rad].assign(sep=s[s < rad])


out = dict(blocks=blocks, ratios={})
pairs = {"f146": ("v01001001003001", "v02001001007001"), "f087": ("v01001001002001", "v02001001016001"), "f213": ("v01001001001001", "v02001001001001")}
for f, (v0, v1) in pairs.items():
    a = near(load(v0, f), 90); b = near(load(v1, f), 90)
    # match date 0 to date 1 within 0.08 arcsec
    from scipy.spatial import cKDTree
    xa = np.c_[(a.ra_psf - RA) * np.cos(np.radians(DEC)) * 3600, (a.dec_psf - DEC) * 3600]; xb = np.c_[(b.ra_psf - RA) * np.cos(np.radians(DEC)) * 3600, (b.dec_psf - DEC) * 3600]
    dd, j = cKDTree(xb).query(xa, distance_upper_bound=0.08); ok = np.isfinite(dd)
    A = a[ok].reset_index(drop=True); B = b.iloc[j[ok]].reset_index(drop=True)
    it = int(np.argmin(A.sep.values)); assert A.sep.values[it] < 0.1
    res = {}
    for col in ("psf_flux", "aper02_flux", "aper04_flux", "kron_flux"):
        r = (A[col] / B[col]).values; fl = A[col].values
        comp = (np.arange(len(A)) != it) & (fl > fl[it] / 2.5) & (fl < fl[it] * 2.5) & (A.nn_distance.values > 1.0) & np.isfinite(r) & (r > 0)
        med = np.median(r[comp]); sc = 1.4826 * np.median(np.abs(r[comp] - med))
        res[col] = dict(star_ratio=float(r[it]), comp_median=float(med), comp_scatter=float(sc), n_comp=int(comp.sum()),
                        star_over_comp=float(r[it] / med), err=float(sc / med), percentile=float((r[comp] < r[it]).mean()))
    out["ratios"][f] = res
    print(f, json.dumps(res, indent=0).replace("\n", " "))
for b in blocks: print(b)
json.dump(out, open(sys.argv[1], "w"), indent=1)
