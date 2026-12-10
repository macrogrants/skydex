"""D11 step 9: in-transit points of the ground surveys (04_ground.py) against the TESS model: per survey and band, the
weighted mean dip of the in-transit points in ppt, with each point's error = max(catalogue error, robust scatter of that band),
and the model's mean dip at the same times. Usage: 09_ground_summary.py <tic>"""
import sys, json, numpy as np
sys.path.insert(0, "pylib")
import batman
tic = sys.argv[1]; G = json.load(open(f"ground_{tic}.json")); fp = json.load(open(f"fit_{tic}.json"))["density_prior"]; P = fp["P_d"][0]
pm = batman.TransitParams(); pm.t0 = 0.0; pm.per = P; pm.rp = fp["best"]["k"]; a = 4.2066 * (fp["best"]["rho"] * P ** 2) ** (1 / 3); pm.a = a; pm.inc = float(np.degrees(np.arccos(fp["best"]["b"] / a))); pm.ecc = 0.0; pm.w = 90.0; pm.u = [0.28, 0.35]; pm.limb_dark = "quadratic"
mdl = lambda dt_h: 1e3 * (1.0 - batman.TransitModel(pm, np.asarray(dt_h, float) / 24).light_curve(pm)); out = {}
for sv, d in G.items():
    if not isinstance(d, dict) or "filters" not in d: continue
    for band, fs in d["filters"].items():
        pts = [p for p in d["in_transit"] + d["near_transit"] if p["filter"] == band]
        if not pts: continue
        dt = np.array([p["dt_h"] for p in pts]); m = mdl(dt); sc = fs["robust_scatter_mag"] if fs["robust_scatter_mag"] == fs["robust_scatter_mag"] else 0.0
        dip = 921.0 * np.array([p["dmag_vs_median"] for p in pts]); er = 921.0 * np.array([max(p["err"] if p["err"] == p["err"] else 0, sc, 0.003) for p in pts]); w = (m > 0.25 * mdl([0.0])[0])
        rec = dict(n_points_in_or_near=len(pts), n_model_in_transit=int(w.sum()), band_n=fs["n"], band_scatter_mmag=round(1e3 * sc, 1), points=[dict(mjd=p["mjd"], dt_h=p["dt_h"], dip_ppt=round(float(a_), 1), err_ppt=round(float(b_), 1), model_ppt=round(float(c_), 1)) for p, a_, b_, c_ in zip(pts, dip, er, m)])
        if w.sum(): ww = 1 / er[w] ** 2; rec.update(mean_dip_ppt=[round(float((dip[w] * ww).sum() / ww.sum()), 1), round(float(1 / np.sqrt(ww.sum())), 1)], model_mean_dip_ppt=round(float((m[w] * ww).sum() / ww.sum()), 1))
        out[f"{sv}:{band}"] = rec
json.dump(out, open(f"ground_summary_{tic}.json", "w"), indent=1)
for k, v in out.items(): print(k, {x: v[x] for x in v if x != "points"}, [(p["dt_h"], p["dip_ppt"], p["err_ppt"], p["model_ppt"]) for p in v["points"]][:12])
