"""D11b step 13: is the sector-to-sector depth change of TIC 355579149 significant once every sector is reduced the same way?
Reads aper_<tic>.json (11_aper.py) and contam_<tic>.json (12_contam.py). For each reduction (QLP SAP; own cutout photometry with
1-pixel, 3x3 and 5x5 apertures and two background estimates) the chi-square of the per-sector box depths about their weighted
mean and its p-value; the correlation of depth with the background share of the aperture flux and with the PSF fraction inside 3x3.
Sectors whose cutout is unusable (flux near zero) are dropped. Usage: 13_depth_sectors.py <tic>"""
import sys, json, numpy as np
from scipy.stats import chi2 as C2, pearsonr
tic = sys.argv[1]; A = json.load(open(f"aper_{tic}.json")); out = dict(tic=tic, reductions={})
S = [s for s in A["sectors"] if s.get("bg30_flux_3x3_e_s", 0) > 50]; out["sectors_used"] = [s["sector"] for s in S]; out["sectors_dropped"] = [s["sector"] for s in A["sectors"] if s not in S]
for key in ("QLP_SAP", "bg30_r0", "bg30_r1", "bg30_r2", "bg10_r0", "bg10_r1", "bg10_r2"):
    for lab, sub in (("all", S), ("3.3min", [s for s in S if s.get("cadence_min", 30) < 4])):
        v = [(s["sector"], s[key][0], s[key][1]) for s in sub if key in s]
        if len(v) < 3: continue
        d, e = np.array([x[1] for x in v]), np.array([x[2] for x in v]); w = 1 / e ** 2; m = float((d * w).sum() / w.sum()); c = float((((d - m) / e) ** 2).sum()); n = len(v)
        r = dict(n=n, weighted_mean_ppt=round(m, 2), err_ppt=round(float(w.sum() ** -0.5), 2), chi2=round(c, 1), dof=n - 1, p=round(float(C2.sf(c, n - 1)), 3), by_sector={x[0]: [x[1], x[2]] for x in v})
        if key.startswith("bg") and n >= 4:
            bgf = np.array([s[key[:4] + "_bg_over_3x3_flux"] for s in sub if key in s]); fr = np.array([s[key[:4] + "_frac_3x3_of_5x5"] for s in sub if key in s])
            r["pearson_depth_vs_bg_share"] = [round(float(x), 3) for x in pearsonr(d, bgf)]; r["pearson_depth_vs_frac3x3"] = [round(float(x), 3) for x in pearsonr(d, fr)]
        out["reductions"][f"{key}_{lab}"] = r
# QLP minus own 3x3 per sector
dd = [(s["sector"], s["QLP_SAP"][0] - s["bg30_r1"][0], float(np.hypot(s["QLP_SAP"][1], s["bg30_r1"][1]))) for s in S if "QLP_SAP" in s]
out["QLP_minus_own3x3"] = {a: [round(b, 2), round(c, 2)] for a, b, c in dd}
try: out["contamination"] = json.load(open(f"contam_{tic}.json"))["contamination_ratio_by_aperture_radius"]
except Exception as e: out["contamination"] = "not available: " + repr(e)[:80]
json.dump(out, open(f"depth_sectors_{tic}.json", "w"), indent=1)
for k, v in out["reductions"].items(): print(k, {x: v[x] for x in v if x != "by_sector"})
print("QLP-own", out["QLP_minus_own3x3"]); print("contam", out["contamination"])
