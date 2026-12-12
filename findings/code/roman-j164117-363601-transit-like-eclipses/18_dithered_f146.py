#!/usr/bin/env python
"""Per-exposure photometry of the M13 candidate in the dithered F146 blocks taken just before each series.

  18_dithered_f146.py <out prefix>
The 8 dithered F146 exposures of 2026-10-02 (03:49 to 04:00 UT) lie 9.47 to 9.27 h before the first event: an
eclipse would fall on them for periods of 33.23884 d / N with N = 82 to 86.  The 12 dithered exposures of
2026-11-04 (7.99 to 7.68 h before the second event) are a null block (no allowed period puts an eclipse there).
Controls measured the same way from the per-exposure L4 catalogues: 12 series exposures right after each block
(baseline), and 10 series exposures at mid-event on each date (must show the dip).
Photometry: catalogue fluxes of the star divided by a zero point from comparison stars (within 100 arcsec,
0.5 to 6 times the star's flux, on the same detector in that exposure), all relative to the baseline exposures.
The same statistic is computed for every comparison star to give the empirical scatter.
Read-only range requests to the public bucket; one process, sequential.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "m13"))
from common import read_remote_parquet_columns, INDEX          # generic helpers (read-only import)
RA, DEC = 250.322290, 36.600407
T0 = {0: 61315.55366, 1: 61348.79345}
PROG = "roman/public/1055/"
COLS = ["ra", "dec", "psf_flux", "aper02_flux", "aper04_flux", "nn_distance"]
DETS = [f"wfi{i:02d}" for i in range(1, 19)]
SIZES = {}
with open(os.path.join(INDEX, "keys.tsv")) as f:
    for line in f:
        if line.startswith(PROG + "L4/") and "_f146_cat.parquet" in line and "_p_" not in line:
            k, m, s = line.rstrip("\n").split("\t"); SIZES[k] = int(s)


def read(exp, det):
    key = f"{PROG}L4/{exp}_{det}_f146_cat.parquet"
    if key not in SIZES: return None
    c, meta, nb = read_remote_parquet_columns(key, SIZES[key], COLS)
    d = pd.DataFrame(c); d["x"] = (d.ra - RA) * np.cos(np.radians(DEC)) * 3600; d["y"] = (d.dec - DEC) * 3600
    return d[np.hypot(d.x, d.y) < 110].reset_index(drop=True)


def find(exp, order):
    for det in order:
        d = read(exp, det)
        if d is not None and len(d) and np.hypot(d.x, d.y).min() < 0.15: return det, d
    return None, None


e = pd.read_csv(os.path.join(INDEX, "exposures_1055.csv")); e = e[e.filt == "F146"].sort_values("mjd_mid").reset_index(drop=True)
e["date"] = np.where(e.exp.str.startswith("r0105501"), 0, 1)
e["h"] = (e.mjd_mid - e.date.map(T0)) * 24.0
sets = []
for date, det in ((0, "wfi12"), (1, "wfi15")):
    g = e[e.date == date]; ser = g[g.dither == "NONE"]
    for _, r in g[g.dither != "NONE"].iterrows(): sets.append((r.exp, date, "dithered_block", r.h, None))
    for _, r in ser.iloc[:12].iterrows(): sets.append((r.exp, date, "baseline", r.h, det))
    for _, r in ser.iloc[(ser.h.abs()).argsort()[:10]].iterrows(): sets.append((r.exp, date, "mid_event", r.h, det))
cats = {}; order = list(DETS)
for exp, date, kind, h, det in sets:
    if det is None:
        det, d = find(exp, order)
        if det is None: print(exp, kind, "star not found on any detector", flush=True); continue
        order = [det] + [x for x in order if x != det]
    else:
        d = read(exp, det)
        if d is None or not len(d) or np.hypot(d.x, d.y).min() > 0.15: print(exp, kind, det, "star not matched", flush=True); continue
    cats[exp] = (date, kind, h, det, d); print(exp, date, kind, f"{h:.3f}", det, len(d), flush=True)

rows = []
for date in (0, 1):
    base = [v[4] for v in cats.values() if v[0] == date and v[1] == "baseline"]
    ref = base[0]; it = int(np.hypot(ref.x, ref.y).argmin())
    for col in ("psf_flux", "aper02_flux", "aper04_flux"):
        f0 = ref[col].values
        sel = np.where((f0 > 0.5 * f0[it]) & (f0 < 6 * f0[it]) & (ref.nn_distance.values > 0.8))[0]
        sel = np.array([it] + [i for i in sel if i != it]); xy = np.c_[ref.x.values[sel], ref.y.values[sel]]
        F = {}
        for exp, (dt, kind, h, det, d) in cats.items():
            if dt != date: continue
            dd, j = cKDTree(np.c_[d.x, d.y]).query(xy, distance_upper_bound=0.12)
            F[exp] = np.where(np.isfinite(dd), d[col].values[np.where(np.isfinite(dd), j, 0)], np.nan)
        B = np.nanmedian(np.array([F[x] for x, v in cats.items() if v[0] == date and v[1] == "baseline"]), axis=0)
        for exp, (dt, kind, h, det, d) in cats.items():
            if dt != date: continue
            rel = F[exp] / B; comp = rel[1:]; ok = np.isfinite(comp) & (comp > 0.3) & (comp < 3)
            if ok.sum() < 8 or not np.isfinite(rel[0]): rows.append(dict(exp=exp, date=date, kind=kind, h=h, det=det, flux=col, n_comp=int(ok.sum()))); continue
            z = np.median(comp[ok]); s = 1.4826 * np.median(np.abs(comp[ok] / z - 1))
            rows.append(dict(exp=exp, date=date, kind=kind, h=h, det=det, flux=col, n_comp=int(ok.sum()), zero_point=z, star_rel=rel[0] / z, comp_scatter=s))
R = pd.DataFrame(rows); R.to_csv(sys.argv[1] + ".csv", index=False)
S = R.dropna(subset=["star_rel"]).groupby(["date", "kind", "flux"]).agg(n=("star_rel", "size"), h_min=("h", "min"), h_max=("h", "max"), mean=("star_rel", "mean"),
                                                                       sd=("star_rel", "std"), comp_scatter=("comp_scatter", "median"), dets=("det", lambda x: ",".join(sorted(set(x))))).reset_index()
S["err_mean"] = np.maximum(S.sd, S.comp_scatter) / np.sqrt(S.n)
S.to_csv(sys.argv[1] + "_summary.csv", index=False)
pd.set_option("display.width", 220); print(S.round(4).to_string())
