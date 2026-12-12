"""[p99 copy: T14 read from deep/deep.csv (trap_T14_d) instead of the sector-93 value 0.07 d. Original p93 header: added 2026-12-11 after seeing per_transit_chi2 = 416 for 276 dof from 30_candidate.py] Calibration of that statistic: the same
per-transit box (in-transit |dt| < 0.35 T14, out-of-transit 0.75-3 T14, errors as in 30_candidate.py) is measured at 200 random phase
offsets away from transit (and secondary), and the chi-square of those null depths about their mean is computed. If the null reduced
chi-square is also about 1.5, the excess comes from the error estimate (red noise), not from depth changes. Also reports the
chi-square of the per-sector means. Usage: 43_pertransit_null_p99.py <tic> out.json"""
import sys, json, numpy as np
tic = sys.argv[1]; E = json.load(open("cand/timing_%s.json" % tic))["ephemeris"]; P, T0 = E["P"], E["T0"]; import csv as _csv; T14 = float({r["tic"]: r for r in _csv.DictReader(open("deep/deep.csv"))}[tic]["trap_T14_d"])
z = np.load("deep/lc_%s.npz" % tic); t, f, sc = z["t"], z["f"].astype(float), z["sc"]
def per_transit(shift):
    t0 = T0 + shift * P; ep = np.round((t - t0) / P).astype(int); ph = t - (t0 + ep * P); D, Er, S = [], [], []
    for n in np.unique(ep):
        k = ep == n; i = k & (np.abs(ph) < 0.35 * T14); o = k & (np.abs(ph) > 0.75 * T14) & (np.abs(ph) < 3 * T14)
        if i.sum() < 3 or o.sum() < 6: continue
        D.append(np.mean(f[o]) - np.mean(f[i])); Er.append(np.hypot(np.std(f[i]) / np.sqrt(i.sum()), np.std(f[o]) / np.sqrt(o.sum()))); S.append(int(sc[k][0]))
    D, Er, S = np.array(D), np.array(Er), np.array(S); w = 1 / Er ** 2; m = np.sum(w * D) / w.sum()
    return D, Er, S, float(np.sum(((D - m) / Er) ** 2)), len(D) - 1, float(m)
D, Er, S, c2, dof, m = per_transit(0.0)
rng = np.random.default_rng(11); nul = []
while len(nul) < 200:
    s = rng.uniform(0.1, 0.9)
    if abs(s - 0.5) < 0.1: continue
    d, e, _, c, df, _ = per_transit(s); nul.append(c / df)
nul = np.array(nul)
sec = []
for s in np.unique(S):
    k = S == s; w = 1 / Er[k] ** 2; sec.append((int(s), float(np.sum(w * D[k]) / w.sum()), float(w.sum() ** -0.5), int(k.sum())))
sm = np.array([x[1] for x in sec]); se = np.array([x[2] for x in sec]); ws = 1 / se ** 2; mm = np.sum(ws * sm) / ws.sum()
out = dict(tic=int(tic), P=P, T0=T0, n_transits=int(len(D)), chi2=round(c2, 1), dof=int(dof), reduced_chi2=round(c2 / dof, 3), mean_depth_ppt=round(1e3 * m, 3),
           null_reduced_chi2_median=round(float(np.median(nul)), 3), null_reduced_chi2_16_84=[round(float(x), 3) for x in np.percentile(nul, [16, 84])], frac_null_ge_real=round(float(np.mean(nul >= c2 / dof)), 3),
           ratio_real_over_null_median=round(float(c2 / dof / np.median(nul)), 3), sector_means=[dict(sector=a, depth_ppt=round(1e3 * b, 3), err_ppt=round(1e3 * c, 3), n=d) for a, b, c, d in sec],
           sector_chi2=round(float(np.sum(((sm - mm) / se) ** 2)), 1), sector_dof=len(sec) - 1)
out["sector_chi2_rescaled_by_null"] = round(out["sector_chi2"] / out["null_reduced_chi2_median"], 1)
print(json.dumps({k: v for k, v in out.items() if k != "sector_means"})); json.dump(out, open(sys.argv[2], "w"), indent=1)
