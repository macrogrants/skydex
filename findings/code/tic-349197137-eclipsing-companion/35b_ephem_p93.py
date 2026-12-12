"""[p93, written 2026-12-11 after the sector-101 timing files were seen] Adds the "ephemeris" block that 37_gaia_epochs.py and 38_fig.py
read to cand/timing_<tic>.json: weighted straight line through the per-sector mid-times of 35_timing.py (shift errors = half the
delta-chi-square-1 interval, floored at 1.5 min = grid step), covariance scaled by the reduced chi-square when > 1. T0 is quoted at the
epoch nearest the error-weighted mean epoch (smallest T0 error) and at the last observed epoch. Usage: 35b_ephem_p93.py <tic>"""
import sys, json, numpy as np
tic = sys.argv[1]; fn = "cand/timing_%s.json" % tic; o = json.load(open(fn)); P0, t00 = o["P"], o["t0"]
E = np.array([s["epoch"] for s in o["sectors"]], float); X = np.array([s["best_shift_min"] for s in o["sectors"]]) / 1440
W = np.array([max((s["hi_min"] - s["lo_min"]) / 2, 1.5) for s in o["sectors"]]) / 1440
Tm = t00 + E * P0 + X; em = np.sum(E / W ** 2) / np.sum(1 / W ** 2); n0 = round(em)
A = np.vstack([E - n0, np.ones(len(E))]).T / W[:, None]; cov = np.linalg.inv(A.T @ A); p = cov @ A.T @ (Tm / W)
red = float(np.sum(((Tm - p[0] * (E - n0) - p[1]) / W) ** 2) / max(len(E) - 2, 1)); sc = max(red, 1.0); cov *= sc
L = int(E.max()); TL = p[1] + p[0] * (L - n0); eTL = float(np.sqrt(cov[1, 1] + (L - n0) ** 2 * cov[0, 0] + 2 * (L - n0) * cov[0, 1]))
o["ephemeris"] = dict(P=float(p[0]), P_err=float(np.sqrt(cov[0, 0])), T0=float(p[1]), T0_err=float(np.sqrt(cov[1, 1])), ref_epoch=int(n0), red_chi2=round(red, 2),
                      T_last=float(TL), T_last_err=eTL, last_epoch=L, note=__doc__.split("\n")[0][:60] + " ... line through per-sector mid-times, errors floored at 1.5 min, scaled by reduced chi-square")
json.dump(o, open(fn, "w"), indent=1); print(json.dumps(o["ephemeris"]))
