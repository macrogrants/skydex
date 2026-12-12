"""Step 41 (added in sector-103 post-processing): impact-parameter posterior from the 28_fit.py grid.
Profile-likelihood approximation: on the b grid of deep/fit_<tic>.json, p(b) proportional to exp(-dchi2/2) (dchi2 already scaled by the
reduced chi-square when > 1), uniform prior on b in [0, 1.3], linear interpolation between grid points (step 0.005).
Reports median and 68/95 per cent intervals of b, the posterior probability of a non-grazing geometry (b + k < 1, k interpolated),
the best grazing and best non-grazing dchi2 and radii. Usage: 41_bpost.py <tic> out.json"""
import sys, json, numpy as np
tic = sys.argv[1]; F = json.load(open("deep/fit_%s.json" % tic)); G = sorted(F["grid"], key=lambda r: r["b"])
b = np.array([r["b"] for r in G]); dc = np.array([r["dchi2"] for r in G]); k = np.array([r["k"] for r in G]); rp = np.array([r["rp_rjup"] for r in G])
x = np.arange(0, b.max() + 1e-9, 0.005); w = np.exp(-0.5 * np.interp(x, b, dc)); w /= w.sum(); c = np.cumsum(w)
q = lambda p: float(x[np.searchsorted(c, p)]); kx = np.interp(x, b, k); ng = x + kx < 1
gr = [r for r in G if r["grazing"]]; ngr = [r for r in G if not r["grazing"]]
out = dict(tic=int(tic), method="profile likelihood on the 28_fit.py b grid, uniform prior on b", b_median=q(0.5), b_68=[q(0.16), q(0.84)], b_95=[q(0.025), q(0.975)],
           p_non_grazing=float(w[ng].sum()), p_b_lt_0p7=float(w[x < 0.7].sum()),
           best_non_grazing=min(ngr, key=lambda r: r["dchi2"]) if ngr else None, best_grazing=min(gr, key=lambda r: r["dchi2"]) if gr else None,
           rp_rjup_posterior_median=float(np.interp(q(0.5), b, rp)), rp_rjup_68=[float(np.interp(q(0.16), b, rp)), float(np.interp(q(0.84), b, rp))])
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out))
