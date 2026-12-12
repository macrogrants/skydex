"""Nightly weighted-mean fluxes per band from a saved ALeRCE Rubin light curve (ext/rubin_lc/<id>_<diaObjectId>.json written by x02_brokers.py):
difference-image detections and forced photometry separately.  usage: x05_rubin_summary.py <json> <out.csv>"""
import os, sys, json
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd
J = json.load(open(sys.argv[1])); rows = []
for kind in J:
    if not isinstance(J[kind], list) or not J[kind]: continue
    d = pd.DataFrame(J[kind]); bm = d.band_map.iloc[0] if "band_map" in d else {"6": "u", "1": "g", "2": "r", "3": "i", "4": "z", "5": "y"}
    if "psfFlux" not in d: continue
    d["b"] = d.band.astype(int).astype(str).map(bm); d["night"] = np.floor(d.mjd).astype(int); d = d[np.isfinite(d.psfFlux) & (d.psfFluxErr > 0)]
    for (n, b), g in d.groupby(["night", "b"]):
        w = 1 / g.psfFluxErr ** 2; rows.append(dict(kind=kind, night_mjd=n, band=b, n=len(g), flux_nJy=float((g.psfFlux * w).sum() / w.sum()), err_nJy=float(1 / np.sqrt(w.sum())), mjd_mean=float(g.mjd.mean())))
R = pd.DataFrame(rows); R.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 200); print(R.round(1).to_string(index=False))
