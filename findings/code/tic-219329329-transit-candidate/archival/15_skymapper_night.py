"""D11b step 15: combine the SkyMapper DR4 points that fall inside a predicted transit (ground_summary_<tic>.json, 09_ground_summary.py)
into one inverse-variance mean per band set, with the model expectation, and the date of the night. Usage: 15_skymapper_night.py <tic>"""
import sys, json, numpy as np
tic = sys.argv[1]; G = json.load(open(f"ground_summary_{tic}.json")); P = [(b.split(":")[1], p) for b, v in G.items() if b.startswith("SkyMapper") for p in v["points"]]
out = dict(tic=tic, n=len(P))
if P:
    d = np.array([p["dip_ppt"] for _, p in P]); e = np.array([p["err_ppt"] for _, p in P]); m = np.array([p["model_ppt"] for _, p in P]); w = 1 / e ** 2
    out.update(mjd=sorted({round(p["mjd"], 3) for _, p in P}), bands=sorted({b for b, _ in P}), mean_dip_ppt=[round(float((d * w).sum() / w.sum()), 1), round(float(w.sum() ** -0.5), 1)], model_mean_ppt=round(float((m * w).sum() / w.sum()), 1),
               chi2_vs_model=round(float((((d - m) / e) ** 2).sum()), 1), chi2_vs_zero=round(float(((d / e) ** 2).sum()), 1), dof=len(P), dt_h_range=[min(p["dt_h"] for _, p in P), max(p["dt_h"] for _, p in P)])
print(out); json.dump(out, open(f"skymapper_night_{tic}.json", "w"), indent=1)
