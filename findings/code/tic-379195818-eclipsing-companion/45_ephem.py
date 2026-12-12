"""Step 45 (sector-103 post-processing): ephemeris from the per-sector mid-times of 35_timing.py, written into cand/timing_<tic>.json
as "ephemeris" (the sector-101 batch added this block by hand; this script does the same computation): weighted straight line through
the mid-times (t0 + n P + best shift), errors = half the 1-sigma interval, floored at 1.5 min (grid step), scaled by sqrt(reduced
chi-square) when > 1. Reference epoch at the weighted centre and the last observed epoch. Usage: 45_ephem.py <tic>"""
import sys, json, numpy as np
fn = "cand/timing_%s.json" % sys.argv[1]; T = json.load(open(fn)); P, t0 = T["P"], T["t0"]
S = [s for s in T["sectors"] if "best_shift_min" in s and s.get("dchi2_no_transit", 0) >= 9]
n = np.array([s["epoch"] for s in S], float); tm = np.array([t0 + s["epoch"] * P + s["best_shift_min"] / 1440 for s in S])
e = np.array([max(0.5 * (s["hi_min"] - s["lo_min"]), 1.5) / 1440 for s in S]); w = 1 / e ** 2
nc = float(np.round(np.sum(w * n) / np.sum(w))); A = np.vstack([np.ones_like(n), n - nc]).T
C = np.linalg.inv(A.T @ (A * w[:, None])); b = C @ (A.T @ (w * tm)); r = tm - A @ b; chi2 = float(np.sum(w * r ** 2)); dof = max(len(n) - 2, 1)
sc = max(chi2 / dof, 1.0); C = C * sc; last = int(n.max()); Tl = b[0] + (last - nc) * b[1]; eTl = float(np.sqrt(C[0, 0] + (last - nc) ** 2 * C[1, 1] + 2 * (last - nc) * C[0, 1]))
T["ephemeris"] = dict(P=float(b[1]), P_err=float(np.sqrt(C[1, 1])), T0=float(b[0]), T0_err=float(np.sqrt(C[0, 0])), ref_epoch=nc, red_chi2=round(chi2 / dof, 2),
                      n_sectors=len(n), T_last=float(Tl), T_last_err=eTl, last_epoch=last, note="45_ephem.py: weighted line through per-sector mid-times (sectors with the transit at dchi2 >= 9), errors floored at 1.5 min, scaled by reduced chi-square if > 1; T0 at ref_epoch")
json.dump(T, open(fn, "w"), indent=1); print(json.dumps(T["ephemeris"]))
