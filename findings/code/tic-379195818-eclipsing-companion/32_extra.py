"""Step 32: period uncertainty and what the Gaia radial-velocity scatter allows.
Period: one mid-time per sector (best shift of the fitted model shape approximated by a box of the trapezoid duration, chi-square
scan, 1-sigma from delta chi-square = 1), then a weighted straight line; the error is from the fit covariance, scaled by the
reduced chi-square when that exceeds 1.
Radial velocity: Gaia publishes the error of the median velocity; with the DR3 relation error^2 = (pi/2) sigma^2 / N + 0.11^2 this
gives the epoch scatter sigma. A circular companion of semi-amplitude K adds K/sqrt(2) in quadrature, so K <= sqrt(2) sigma if ALL
the scatter were orbital. This is a rough bound (it assumes the DR3 relation holds for the DR4 value and even phase coverage).
Usage: 32_extra.py <tic> <deep dir> <Mstar> <rv_err> <rv_n> out.json"""
import sys, json, csv, os, numpy as np
tic, d, M, rve, rvn, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
F = json.load(open(os.path.join(d, "fit_%s.json" % tic))); D = {r["tic"]: r for r in csv.DictReader(open(os.path.join(d, "deep.csv")))}[tic]
P, t0, T14 = F["P"], F["t0"], float(D["trap_T14_d"]); z = np.load(os.path.join(d, "lc_%s.npz" % tic)); T, Fx, SC = z["t"], z["f"].astype(float), z["sc"]
E, Tm, Er = [], [], []
for s in np.unique(SC):
    m = SC == s; t, f = T[m], Fx[m]; n0 = round((np.median(t) - t0) / P); sh = np.arange(-0.06, 0.0601, 0.0005); c2 = []
    sig = 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2)
    for x in sh:
        ph = ((t - t0 - x + 0.5 * P) % P) - 0.5 * P; k = np.abs(ph) < 3 * T14; i = np.abs(ph[k]) < 0.35 * T14; y = f[k]
        if i.sum() < 5: c2.append(np.inf); continue
        dep = np.mean(y[~i]) - np.mean(y[i]); mod = np.where(i, np.mean(y[~i]) - dep, np.mean(y[~i])); c2.append(np.sum(((y - mod) / sig) ** 2))
    c2 = np.array(c2); j = int(np.argmin(c2)); ok = sh[c2 <= c2[j] + 1]; E.append(n0); Tm.append(t0 + n0 * P + sh[j]); Er.append(max(0.5 * (ok.max() - ok.min()), 0.0005))
E, Tm, Er = np.array(E), np.array(Tm), np.array(Er); A = np.vstack([E, np.ones(len(E))]).T / Er[:, None]
cov = np.linalg.inv(A.T @ A); p = cov @ A.T @ (Tm / Er); res = (Tm - p[0] * E - p[1]) / Er; red = float(np.sum(res ** 2) / max(len(E) - 2, 1)); sc = max(red, 1.0)
sig_rv = float(np.sqrt(max(rve ** 2 - 0.11 ** 2, 0) * 2 * rvn / np.pi)); Kmax = np.sqrt(2) * sig_rv; kj = 0.2032 * M ** (-2 / 3) * P ** (-1 / 3)      # km/s per Mjup, sin i = 1, small mass ratio
o = dict(tic=int(tic), P_line=float(p[0]), P_err=float(np.sqrt(cov[0, 0] * sc)), T0_line=float(p[1]), n_sectors=len(E), timing_reduced_chi2=round(red, 2), midtime_residuals_min=[round(float(x) * 1440, 1) for x in (Tm - p[0] * E - p[1])],
         midtime_errors_min=[round(float(x) * 1440, 1) for x in Er], rv_epoch_scatter_kms=round(sig_rv, 2), K_max_if_all_scatter_orbital_kms=round(float(Kmax), 2), K_per_Mjup_kms=round(float(kj), 4),
         companion_mass_at_Kmax_Mjup=round(float(Kmax / kj), 0), K_for_0p1_Msun_kms=round(float(kj * 104.7), 1), scatter_expected_from_0p1_Msun_kms=round(float(kj * 104.7 / np.sqrt(2)), 1))
o["p_text"] = "Period error from a straight line through %d per-sector mid-times: +- %.6f d (timing reduced chi-square %.1f; residuals up to %.1f min)." % (len(E), o["P_err"], red, max(abs(x) for x in o["midtime_residuals_min"]))
json.dump(o, open(out, "w"), indent=1); print(json.dumps(o))
