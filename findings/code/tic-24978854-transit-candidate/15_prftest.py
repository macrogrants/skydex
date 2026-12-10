"""D9 step 15: two-hypothesis pixel test. Template = the star's own out-of-transit image (background removed), which
is an empirical PRF at the target position; for a neighbour the template is shifted by the neighbour's pixel offset
(cubic spline). The difference image of each sector is fitted with amplitude x template in a 7x7 window; pixel noise
is the robust scatter of the difference image away from the target. Summed chi-square over sectors is compared.
An injected-dip check shifts the template to the neighbour and asks the same question (must prefer the neighbour).
Usage: 15_prftest.py <tic> <P> <t0> <dur> <nb_dE> <nb_dN> (reads centroid_<tic>.json for the WCS Jacobians)"""
import sys, json, numpy as np, d9lib
from scipy.ndimage import shift as imshift
tic, P, t0, dur, dE, dN = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
C = json.load(open(f"centroid_{tic}.json")); tot = dict(target=0.0, neighbour=0.0, inj_target=0.0, inj_neighbour=0.0); res = {}; rng = np.random.default_rng(3)
for s in [k for k in C if k.isdigit()]:
    J = np.array(C[s]["J"]); dpix = np.linalg.solve(J, np.array([dE, dN]))            # neighbour offset in (x, y) pixels
    z = np.load(f"cube/{tic}_s{s}.npz"); t, F, xy = z["t"], z["F"].astype(float), z["xy"]; r = d9lib.diffimage(t, F, xy, P, t0, dur)
    if r is None: continue
    m = r["mean"] - np.median(r["mean"]); xi, yi = int(round(float(xy[0]))), int(round(float(xy[1]))); n = m.shape[0]
    gy, gx = np.mgrid[0:n, 0:n]; core = (np.abs(gy - yi) <= 2) & (np.abs(gx - xi) <= 2); tmpl_t = np.where(core, m, 0.0)        # the star itself, 5x5
    tmpl_n = imshift(tmpl_t, (dpix[1], dpix[0]), order=3, mode="constant")
    win = (np.abs(gy - yi) <= 3) & (np.abs(gx - xi) <= 3); far = ~win; d = r["diff"] - np.median(r["diff"][far]); sig = 1.4826 * np.median(np.abs(r["diff"][far] - np.median(r["diff"][far])))
    def chi(dimg, tm): a = (dimg[win] * tm[win]).sum() / (tm[win] ** 2).sum(); return float((((dimg[win] - a * tm[win]) / sig) ** 2).sum()), float(a)
    ct, at = chi(d, tmpl_t); cn, an = chi(d, tmpl_n)
    inj = at * tmpl_n * (tmpl_t[win].sum() / max(tmpl_n[win].sum(), 1e-9)) + rng.normal(0, sig, d.shape)          # same flux deficit placed on the neighbour, with noise
    it, _ = chi(inj, tmpl_t); inn, _ = chi(inj, tmpl_n)
    res[s] = dict(neighbour_offset_pix=[round(float(dpix[0]), 2), round(float(dpix[1]), 2)], chi2_target=round(ct, 1), chi2_neighbour=round(cn, 1), npix=int(win.sum()), frac_depth_target_fit_ppt=round(1e3 * at, 2),
                  injected_on_neighbour=dict(chi2_target=round(it, 1), chi2_neighbour=round(inn, 1)))
    tot["target"] += ct; tot["neighbour"] += cn; tot["inj_target"] += it; tot["inj_neighbour"] += inn; print(s, res[s])
res["sum"] = {k: round(v, 1) for k, v in tot.items()}; res["delta_chi2_neighbour_minus_target"] = round(tot["neighbour"] - tot["target"], 1); res["injection_delta_chi2_target_minus_neighbour"] = round(tot["inj_target"] - tot["inj_neighbour"], 1)
print(res["sum"], "delta chi2 (neighbour - target) =", res["delta_chi2_neighbour_minus_target"], "; injected on neighbour: (target - neighbour) =", res["injection_delta_chi2_target_minus_neighbour"])
json.dump(res, open(f"prftest_{tic}.json", "w"), indent=0)
