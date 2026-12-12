import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Merge A3 passers + known matches + pixel classes into final verdicts (RULES SS9).
# Latent applicability: single_date passers (1061) require the predecessor-exposure
# latent test before any claim; multi-date/multi-visit passers (1049, 1084) not applicable.
import json, glob
import numpy as np, pandas as pd
A = pd.read_csv("work/muse_compactgal/results/candidates_A3pass.csv", dtype={"prog": str})
K = pd.read_csv("work/muse_compactgal/results/known_matches.csv", dtype={"prog": str})
pix = []
for f in sorted(glob.glob("work/muse_compactgal/results/pixel_*.csv")):
    if f.endswith("pixel_all.csv"):
        continue
    pix.append(pd.read_csv(f, dtype={"prog": str}))
X = pd.concat(pix, ignore_index=True) if pix else pd.DataFrame()
if len(X):
    X.to_csv("work/muse_compactgal/results/pixel_all.csv", index=False)
M = A.merge(K, on=["prog", "ra", "dec"], how="left", suffixes=("", "_k"))
if len(X):
    X2 = X[["prog", "ra", "dec", "pixel_class", "growth", "star_growth_med", "star_growth_sig",
            "frac18", "neighbour_min_arcsec", "bright_star_dist_arcsec", "spike_align"]].copy()
    M = M.merge(X2, on=["prog", "ra", "dec"], how="left")
else:
    for c in ["pixel_class", "growth", "star_growth_med", "frac18", "neighbour_min_arcsec"]:
        M[c] = "NOT RUN"
def any5(v):
    try: return int(v) > 0
    except Exception: return False
M["known5_any"] = M.simbad5.map(any5) | M.ned5.map(any5) | M.skydex5.map(any5)
M["latent_applicability"] = np.where(M.single_date == True,
    "REQUIRED: single-date/single-visit coadd (1061); latent test must pass before any claim",
    "not applicable: >=2 visit coadds / multi-date coadd")
def verdict(r):
    if str(r.pixel_class) != "compact-galaxy candidate":
        return "rejected_pixel_%s" % str(r.pixel_class)
    if r.known5_any:
        return "known_object_match"
    if str(r.simbad5) == "NOT CHECKED" or str(r.ned5) == "NOT CHECKED":
        return "compact_pixel_but_catalogue_not_checked"
    if r.single_date == True:
        return "compact_pixel_unknown_pending_latent_test"
    return "SURVIVOR_compact_pixel_unknown_multi_date"
M["verdict"] = M.apply(verdict, axis=1)
M.to_csv("work/muse_compactgal/results/verdicts.csv", index=False)
summ = {"n_A3pass": int(len(M)),
        "by_prog_verdict": M.groupby(["prog", "verdict"]).size().to_dict(),
        "known5_by_prog": M.groupby("prog").known5_any.sum().to_dict(),
        "pixel_by_prog": M.groupby(["prog", "pixel_class"]).size().to_dict() if "pixel_class" in M else {}}
# json keys must be strings
summ["by_prog_verdict"] = {"%s|%s" % k: int(v) for k, v in summ["by_prog_verdict"].items()}
summ["pixel_by_prog"] = {"%s|%s" % k: int(v) for k, v in summ["pixel_by_prog"].items()}
summ["known5_by_prog"] = {k: int(v) for k, v in summ["known5_by_prog"].items()}
json.dump(summ, open("work/muse_compactgal/results/verdict_summary.json", "w"), indent=1, default=str)
print(json.dumps(summ, indent=1, default=str)[:6000])
S = M[M.verdict.str.startswith("SURVIVOR")]
print("SURVIVORS", len(S))
if len(S):
    print(S[["prog", "ra", "dec", "m158_ap", "r50_f158", "q_f158", "cluster_name", "cluster_z", "re_dec_kpc", "M158_cond", "growth"]].to_string(index=False))
L = M[M.verdict == "compact_pixel_unknown_pending_latent_test"]
print("PENDING LATENT (1061 compact unknown)", len(L))
