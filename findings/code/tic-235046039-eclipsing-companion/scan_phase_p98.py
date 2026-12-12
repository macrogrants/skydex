"""P98 diagnostic (added after 34_secondary.py gave scan p = 0.005): where in phase is the deepest out-of-transit box of the
34_secondary.py scan, how deep is it, and is it in both QLP sectors? Same box definition as 34_secondary.py. Usage: scan_phase_p98.py <tic> <T14_d> <out.json>"""
import sys, json, numpy as np
tic, T14 = sys.argv[1], float(sys.argv[2]); F = json.load(open("deep/fit_%s.json" % tic)); P, t0 = F["P"], F["t0"]
z = np.load("deep/lc_%s.npz" % tic); t, f = z["t"], z["f"].astype(float)
ph = ((t - t0) / P) % 1.0; prim = (ph < 1.5 * T14 / P) | (ph > 1 - 1.5 * T14 / P); t, f = t[~prim], f[~prim]
def box(phase, tt, ff):
    p = ((tt - t0) / P - phase + 0.5) % 1.0 - 0.5; i = np.abs(p) < 0.5 * T14 / P; o = (np.abs(p) > 0.75 * T14 / P) & (np.abs(p) < 3 * T14 / P)
    if i.sum() < 10 or o.sum() < 20: return np.nan, np.nan
    return np.mean(ff[o]) - np.mean(ff[i]), np.hypot(np.std(ff[i]) / np.sqrt(i.sum()), np.std(ff[o]) / np.sqrt(o.sum()))
grid = np.arange(0.15, 0.8501, 0.01); out = dict(tic=int(tic), all=[], by_half=[])
r = [(g,) + box(g, t, f) for g in grid]; r = [(g, d, e, d / e) for g, d, e in r if np.isfinite(d)]; r.sort(key=lambda x: -x[3])
out["all"] = [dict(phase=round(g, 2), depth_ppt=round(1e3 * d, 3), err_ppt=round(1e3 * e, 3), sigma=round(s, 2)) for g, d, e, s in r[:5]]
g0 = r[0][0]; cut = 0.5 * (t.min() + t.max())  # the two QLP sectors (87, 98) are separated by about ten months
for name, sel in (("sector 87 (t<%.0f)" % cut, t < cut), ("sector 98 (t>=%.0f)" % cut, t >= cut)):
    d, e = box(g0, t[sel], f[sel]); out["by_half"].append(dict(part=name, phase=round(g0, 2), depth_ppt=round(1e3 * d, 3), err_ppt=round(1e3 * e, 3)))
print(json.dumps(out)); json.dump(out, open(sys.argv[3], "w"), indent=1)
