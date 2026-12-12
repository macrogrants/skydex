"""Step 34: secondary eclipse and odd/even on the joined QLP light curve (deep/lc_<tic>.npz), fitted ephemeris (deep/fit_<tic>.json).
(1) box depth at phase 0.5 (width = T14) with its error; (2) the deepest box between phase 0.15 and 0.85 (the 25_deep.py statistic)
calibrated by the same scan on 200 copies of the light curve with the out-of-transit data circularly shifted in time by random
amounts (signal of the primary masked), giving the probability of a scan maximum at least as significant by chance;
(3) odd and even box depths. Usage: 34_secondary.py <tic> <T14_d> out.json"""
import sys, json, numpy as np
tic, T14 = sys.argv[1], float(sys.argv[2]); F = json.load(open("deep/fit_%s.json" % tic)); P, t0 = F["P"], F["t0"]
z = np.load("deep/lc_%s.npz" % tic); t, f = z["t"], z["f"].astype(float)
ph = ((t - t0) / P) % 1.0; prim = (ph < 1.5 * T14 / P) | (ph > 1 - 1.5 * T14 / P)
def box(phase, tt, ff):
    p = ((tt - t0) / P - phase + 0.5) % 1.0 - 0.5; i = np.abs(p) < 0.5 * T14 / P; o = (np.abs(p) > 0.75 * T14 / P) & (np.abs(p) < 3 * T14 / P)
    if i.sum() < 10 or o.sum() < 20: return np.nan, np.nan
    return np.mean(ff[o]) - np.mean(ff[i]), np.hypot(np.std(ff[i]) / np.sqrt(i.sum()), np.std(ff[o]) / np.sqrt(o.sum()))
grid = np.arange(0.15, 0.8501, 0.01)
def scan(tt, ff):
    s = [box(g, tt, ff) for g in grid]; snr = [d / e for d, e in s if np.isfinite(d)]
    return max(snr)
d5, e5 = box(0.5, t, f); real = scan(t[~prim], f[~prim]); rng = np.random.default_rng(2); null = []
tt, ff = t[~prim], f[~prim]
for k in range(200):
    null.append(scan(tt, np.roll(ff, int(rng.integers(len(ff) // 10, len(ff) - len(ff) // 10)))))
null = np.array(null)
ep = np.round((t - t0) / P).astype(int); pp = ((t - t0 + 0.5 * P) % P) - 0.5 * P; inn = np.abs(pp) < 0.35 * T14; oo = (np.abs(pp) > 0.75 * T14) & (np.abs(pp) < 3 * T14)
def dep(sel):
    return np.mean(f[oo & sel]) - np.mean(f[inn & sel]), np.hypot(np.std(f[inn & sel]) / np.sqrt((inn & sel).sum()), np.std(f[oo & sel]) / np.sqrt((oo & sel).sum()))
do, eo = dep(ep % 2 == 1); de, ee = dep(ep % 2 == 0)
o = dict(tic=int(tic), P=P, t0=t0, secondary_phase05_ppt=round(1e3 * d5, 3), secondary_phase05_err_ppt=round(1e3 * e5, 3), secondary_phase05_sigma=round(d5 / e5, 2),
         secondary_3sigma_upper_ppt=round(1e3 * (max(d5, 0) + 3 * e5), 3), scan_max_sigma_real=round(real, 2), scan_max_sigma_null_median=round(float(np.median(null)), 2),
         scan_p_value=round(float(np.mean(null >= real)), 3), odd_ppt=round(1e3 * do, 3), odd_err_ppt=round(1e3 * eo, 3), even_ppt=round(1e3 * de, 3), even_err_ppt=round(1e3 * ee, 3),
         odd_even_sigma=round(abs(do - de) / np.hypot(eo, ee), 2))
print(json.dumps(o)); json.dump(o, open(sys.argv[3], "w"), indent=1)
