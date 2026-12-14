import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Step-zero aggregates ONLY (no Gaia matching, no orphan list):
# parent counts per F158 mag tier under candidate point-like cuts,
# neighbour distances, coverage/detection counts, exposure cadence,
# Gaia cone cache sizes. Read-only sibling caches.
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT = "work/muse_1061orphan"; os.makedirs(OUT, exist_ok=True)
EE158 = 0.6184147  # aper02 encircled-energy fraction, roman213excess audit
res = {}
D = pd.read_parquet("work/muse_roman213excess/parent1061_dedup.parquet",
                    columns=["cell", "x", "y", "ra", "dec", "f2_f158", "e2_f158", "fwhm_f158",
                             "ext_f158", "r50_f158", "ndet_f158", "nsn5_f158", "ncov_f158",
                             "f2_f062", "e2_f062", "f2_f213", "e2_f213"])
res["dedup_rows"] = int(len(D))
with np.errstate(divide="ignore", invalid="ignore"):
    flux = D.f2_f158.to_numpy(float) / EE158
    D["mag158"] = np.where(flux > 0, 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan)), np.nan)
    D["sn158"] = D.f2_f158.to_numpy(float) / D.e2_f158.to_numpy(float)
for c in ("fwhm_f158", "ext_f158", "r50_f158"):
    v = D[c].to_numpy(float); v = v[np.isfinite(v)]
    res[f"{c}_pct"] = {p: float(np.percentile(v, q)) for p, q in
                       [("p1", 1), ("p10", 10), ("p50", 50), ("p90", 90), ("p99", 99)]}
tiers = [("<=17", -np.inf, 17.0), ("17-18", 17.0, 18.0), ("18-19", 18.0, 19.0),
         ("19-19.5", 19.0, 19.5), ("19.5-20", 19.5, 20.0), ("20-20.5", 20.0, 20.5),
         ("20.5-21.5", 20.5, 21.5), ("21.5-23", 21.5, 23.0)]
res["by_mag158"] = {}
for name, lo, hi in tiers:
    m = (D.mag158 > lo) & (D.mag158 <= hi) if np.isfinite(lo) else (D.mag158 <= hi)
    res["by_mag158"][name] = int(m.sum())
def cnt(mask):
    return int(np.sum(mask))
bright = D.mag158 <= 20.0
faint = (D.mag158 > 20.0) & (D.mag158 <= 21.5)
base_pt = (D.sn158 >= 10) & np.isfinite(D.mag158)
res["bright_le20"] = cnt(bright)
res["bright_sn10"] = cnt(bright & base_pt)
res["bright_sn10_ext_le0.5"] = cnt(bright & base_pt & (D.ext_f158 <= 0.5))
res["bright_sn10_ext_le0.5_fwhm_le0.6"] = cnt(bright & base_pt & (D.ext_f158 <= 0.5) & (D.fwhm_f158 <= 0.6))
res["bright_sn10_ext_le0.5_fwhm_0.3_1.3"] = cnt(bright & base_pt & (D.ext_f158 <= 0.5) & D.fwhm_f158.between(0.3, 1.3))
res["faint20_21.5_sn10_ext0.5_fwhm0.6"] = cnt(faint & base_pt & (D.ext_f158 <= 0.5) & (D.fwhm_f158 <= 0.6))
res["bright_ndet_f158"] = {str(k): int(v) for k, v in
                           D.loc[bright & base_pt, "ndet_f158"].value_counts().sort_index().items()}
res["bright_ncov_f158"] = {str(k): int(v) for k, v in
                           D.loc[bright & base_pt, "ncov_f158"].value_counts().sort_index().items()}
res["bright_edge200_4800"] = cnt(bright & base_pt & D.x.between(200, 4800) & D.y.between(200, 4800))
# nearest-neighbour distances on the deduped master (tangent plane)
ra = D.ra.to_numpy(float); dec = D.dec.to_numpy(float)
ra0 = np.deg2rad(np.nanmedian(ra)); dec0 = np.deg2rad(np.nanmedian(dec))
X = np.degrees(np.deg2rad(ra) * np.cos(dec0)) * 3600; Y = np.degrees(np.deg2rad(dec)) * 3600
pts = np.column_stack([X, Y]); ok = np.isfinite(pts).all(axis=1)
tree = cKDTree(pts[ok]); dd, _ = tree.query(pts[ok], k=2)
nn = np.full(len(D), np.nan); nn[ok] = dd[:, 1]; D["nn_arcsec"] = nn
sub = D[bright & base_pt & (D.ext_f158 <= 0.5) & (D.fwhm_f158 <= 0.6)]
res["bright_pt_nn_ge2"] = cnt(sub.nn_arcsec >= 2.0)
res["bright_pt_nn_ge1"] = cnt(sub.nn_arcsec >= 1.0)
res["bright_pt_nn_lt2"] = cnt(sub.nn_arcsec < 2.0)
res["bright_pt_strata"] = {}
for name, lo, hi in tiers[:5]:
    m = (sub.mag158 > lo) & (sub.mag158 <= hi) if np.isfinite(lo) else (sub.mag158 <= hi)
    res["bright_pt_strata"][name] = int(m.sum())
# Abell 3128 centre split (catalogue centre used by siblings)
dcl = np.hypot((ra - 52.725) * np.cos(np.radians(dec)), dec + 52.39) * 3600
res["bright_pt_inner600as"] = cnt((sub.assign(d=dcl[sub.index]).d <= 600).values) if len(sub) else 0
# exposures (local index, audit only)
E = pd.read_csv("data/index/exposures_1061.csv")
res["exposures_by_filt"] = {str(k): int(v) for k, v in E.filt.value_counts().items()}
img = E[E.filt.isin(["F062", "F106", "F146", "F158", "F213"])]
res["imaging_span_mjd"] = [float(img.mjd_mid.min()), float(img.mjd_mid.max())]
for f in ["F062", "F106", "F146", "F158", "F213"]:
    s = E[E.filt == f]
    res[f"{f}_n"] = int(len(s)); res[f"{f}_mjd_med"] = float(s.mjd_mid.median()) if len(s) else None
    res[f"{f}_span_d"] = float(s.mjd_mid.max() - s.mjd_mid.min()) if len(s) else None
# Gaia cone caches (sizes only; no matching here)
for f in ("work/muse_roman213excess/gaia_DR3_1061cone.csv",
          "work/muse_roman213excess/gaia_DR4_1061cone.csv"):
    res[f] = {"rows": int(sum(1 for _ in open(f)) - 1)}
with open(f"{OUT}/stepzero.json", "w") as fh:
    json.dump(res, fh, indent=2)
print(json.dumps(res, indent=2))
