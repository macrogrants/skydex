#!/usr/bin/env python3
"""Offline check of the key numbers in findings/tic-235941358-01.md from the small frozen inputs next to this file.

Needs only Python 3 and numpy.  Run from the repository root:
    python3 findings/code/tic-235941358-01/verify.py
What it re-derives (and compares with the values quoted in the entry):
  1. transit signal: chi-square improvement of the frozen best model over "no transit" on the 30 transit windows
     (lc_windows.csv), S/N, per-transit depths (best-model shape scaled per transit), odd/even, halves, cadences;
  2. an independent transit model (numerical integration over the planet disk, quadratic limb darkening, written
     here, not batman) at the best-fit parameters, compared with the frozen batman model column;
  3. the binned light curve plotted on skydex.org (binned_lightcurve.csv);
  4. the 2027 transit windows from the ephemeris and its covariance (transit_times_2027.csv);
  5. Gaia DR4 epoch RVs (gaia_epoch_rv.csv): semi-amplitude at the transit period and the 3-sigma mass limit;
     CfA 1982-1991 RVs (cfa_rv.csv, Latham et al. 2002) and the 31-year velocity difference;
  6. depth by reduction (depth_by_reduction.csv): mean depth per light-curve product and era (SPOC 2-min, TESS-SPOC,
     QLP; 2019-20 vs 2021-24), the test of whether the first-half/second-half depth difference is astrophysical;
  7. Gaia DR4 epoch G photometry (gaia_epoch_phot_fold.csv): how many of the 88 Gaia transits fall inside a transit;
  8. Keck/HIRES velocities measured here from the 1997 and 2000 archival spectra (hires_rv.csv): nightly means and errors,
     the offset from the Gaia DR4 mean, and K at the transit period from Gaia DR4 + CfA + HIRES (one zero point shared by
     the two HIRES nights);
  9. null-calibrated S/N (null_phase_snr.csv: the fit's window procedure repeated at 369 null ephemerides), compared with
     the independent critique's value; the depth-by-cadence chi-square;
 10. mass limits without the HIRES zero-point assumption: Gaia DR4 + CfA, circular and eccentric (e <= 0.5, any omega);
 11. checks of the numbers adopted from the independent critique (independent_review.json): the Hipparcos-Gaia proper-
     motion anomaly from the catalogue row, the reflex a bound companion would cause, the survey look-elsewhere estimate
     from the scrambled-search maxima, the 20,000 FFI null maxima, odd/even timing, and which predicted transits fall in
     TESS sectors 14 and 119.
 12. the earlier public listings credited in the entry (prior_listings.csv: ExoMiner++ catalogues, eumemic/exoplanets,
     A. Claybrook's survey): each period within 1% of ours, each quoted score, rank and date found in the entry.
Not re-derived here (they need archives or long runs): the MCMC itself, TRICERATOPS, the POSS-I plate photometry and
the pixel-level test; their outputs are in summary.json and the analysis/ scripts show how they were made.
Exit code 0 if every check agrees within its tolerance.
"""
import csv, json, math, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
S = json.load(open(HERE / "summary.json"))
FIT = S["fit_rho"]
fails = []


def check(label, got, want, tol):
    ok = abs(got - want) <= tol
    print(f"  [{'ok' if ok else 'MISMATCH'}] {label}: {got:.6g} (entry: {want:.6g}, tolerance {tol:g})")
    if not ok: fails.append(label)


def wavg(x, s):
    w = 1 / s ** 2
    return float((w * x).sum() / w.sum()), float(1 / math.sqrt(w.sum()))


# ---------------------------------------------------------------- 1. the signal in the frozen windows
rows = [r for r in csv.reader(l for l in open(HERE / "lc_windows.csv") if not l.startswith("#"))][1:]
cad = np.array([r[0] for r in rows]); ep = np.array([int(r[2]) for r in rows])
t = np.array([float(r[3]) for r in rows]); y = np.array([float(r[4]) for r in rows])
e = np.array([float(r[5]) for r in rows]); m = np.array([float(r[6]) for r in rows])
B = FIT["best"]; P, T0 = B["P"], B["t0"]
ph = (t - T0 + 0.5 * P) % P - 0.5 * P
win = np.abs(ph) < 0.16                       # the model window used by the MCMC
d_chi2 = float((((y / e) ** 2)[win]).sum() - (((y - m) / e) ** 2)[win].sum())
print(f"1. {len(np.unique(ep))} transits, {win.sum()} points in the +-0.16 d model window")
check("delta chi2 (no transit -> best model)", d_chi2, FIT["dchi2"], 2.0)
print(f"     -> transit S/N = sqrt(delta chi2) = {math.sqrt(d_chi2):.1f}")
dmax = -float(np.loadtxt(HERE / "model_curve.csv", delimiter=",", skiprows=1)[:, 1].min())
depths = []
for n in np.unique(ep):
    s = ep == n; w = 1 / e[s] ** 2
    a = (y[s] * m[s] * w).sum() / (m[s] ** 2 * w).sum(); sa = 1 / math.sqrt((m[s] ** 2 * w).sum())
    depths.append((n, a * dmax, sa * dmax, cad[s][0]))
d = np.array([x[1] for x in depths]); sd = np.array([x[2] for x in depths]); n_ = np.array([x[0] for x in depths])
mean, mean_e = wavg(d, sd)
chi = float((((d - mean) / sd) ** 2).sum())
print(f"   per-transit depths: {int((d > 0).sum())} of {d.size} positive, mean {mean:.0f} +- {mean_e:.0f} ppm, chi2 {chi:.1f} for {d.size - 1} dof")
check("transits with positive depth", float((d > 0).sum()), float(S["per_transit"]["n_positive"]), 0)
check("per-transit chi2", chi, S["per_transit"]["chi2"], 0.5)
odd, even = wavg(d[n_ % 2 == 1], sd[n_ % 2 == 1]), wavg(d[n_ % 2 == 0], sd[n_ % 2 == 0])
print(f"   odd {odd[0]:.0f} +- {odd[1]:.0f}, even {even[0]:.0f} +- {even[1]:.0f} ppm: difference {(odd[0] - even[0]) / math.hypot(odd[1], even[1]):+.1f} sigma")
h1, h2 = wavg(d[: d.size // 2], sd[: d.size // 2]), wavg(d[d.size // 2:], sd[d.size // 2:])
print(f"   first 15 transits {h1[0]:.0f} +- {h1[1]:.0f}, last 15 {h2[0]:.0f} +- {h2[1]:.0f} ppm: difference {(h1[0] - h2[0]) / math.hypot(h1[1], h2[1]):+.1f} sigma")
for c in ("2min", "200s", "10min"):
    s = np.array([x[3] == c for x in depths])
    a = wavg(d[s], sd[s]); print(f"   {c:>5}: {s.sum():2d} transits, {a[0]:.0f} +- {a[1]:.0f} ppm")

# ---------------------------------------------------------------- 2. independent transit model
G = 6.674e-8
rho = 10 ** B["log10_rho"]; aR = (G * rho * (P * 86400) ** 2 / (3 * math.pi)) ** (1 / 3)
k, b = B["k"], B["b"]; inc = math.acos(b / aR)
sq = math.sqrt(B["q1"]); u1, u2 = 2 * sq * B["q2"], sq * (1 - 2 * B["q2"])
nr, nt = 80, 160
rr = (np.arange(nr) + 0.5) / nr * k; tt = (np.arange(nt) + 0.5) / nt * 2 * math.pi
RR, TT = np.meshgrid(rr, tt); dA = (k / nr) * (2 * math.pi / nt) * RR
norm = math.pi * (1 - u1 / 3 - u2 / 6)


def flux_drop(z):
    x = z + RR * np.cos(TT); yy = RR * np.sin(TT); r2 = x * x + yy * yy
    inside = r2 < 1
    mu = np.sqrt(np.clip(1 - r2, 0, 1))
    I = 1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2
    return float((I * dA)[inside].sum()) / norm


def my_model(tt_, exp_s):
    nsub = max(1, int(round(exp_s / 120)))
    offs = (np.arange(nsub) + 0.5) / nsub * exp_s / 86400 - exp_s / 172800 if nsub > 1 else np.array([0.0])
    out = []
    for t_ in tt_:
        v = 0.0
        for o in offs:
            phi = 2 * math.pi * ((t_ + o - T0) / P)
            z = aR * math.sqrt(math.sin(phi) ** 2 + (math.cos(inc) * math.cos(phi)) ** 2)
            v += flux_drop(z) if (z < 1 + k and math.cos(phi) > 0) else 0.0
        out.append(-v / len(offs) * 1e6)
    return np.array(out)


sel = np.where(win & (np.abs(ph) < 0.04))[0][::7]
exp = np.array([{"2min": 120, "200s": 200, "10min": 600}[c] for c in cad[sel]])
mine = np.concatenate([my_model(t[sel][exp == x], x) for x in (120, 200, 600)])
theirs = np.concatenate([m[sel][exp == x] for x in (120, 200, 600)])
print(f"2. independent model at the best fit (k={k:.4f}, b={b:.3f}, a/R*={aR:.1f}, u=[{u1:.2f}, {u2:.2f}]) on {sel.size} in-transit points:")
print(f"   max |difference| from the frozen batman model {np.abs(mine - theirs).max():.1f} ppm (model depth {dmax:.0f} ppm)")
check("independent model max difference (ppm)", float(np.abs(mine - theirs).max()), 0.0, 15.0)

# ---------------------------------------------------------------- 3. the plotted binned light curve
bl = np.loadtxt(HERE / "binned_lightcurve.csv", delimiter=",", skiprows=1)
edges = np.arange(-0.25, 0.25 + 1e-9, 10 / 1440); idx = np.digitize(ph, edges) - 1
worst = 0.0
for row in bl:
    i = int(np.argmin(np.abs((edges[:-1] + edges[1:]) / 2 * 24 - row[0]))); s = idx == i
    worst = max(worst, abs(wavg(y[s], e[s])[0] - row[1]))
check("binned light curve: max difference from the plotted bins (ppm)", worst, 0.0, 0.2)

# ---------------------------------------------------------------- 4. 2027 transit windows
sT0 = FIT["sigma_T0_min"] / 1440; sP = FIT["sigma_P_s"] / 86400; rho_tp = S["t0_p_correlation"]
T0m, Pm = FIT["T0_btjd"][1], FIT["P_d"][1]
tw = list(csv.DictReader(open(HERE / "transit_times_2027.csv")))
worst_t, worst_s = 0.0, 0.0
for r in tw:
    n = int(r["epoch_from_ref"]); tn = T0m + n * Pm + 2457000
    sig = math.sqrt(sT0 ** 2 + (n * sP) ** 2 + 2 * n * rho_tp * sT0 * sP) * 1440
    worst_t = max(worst_t, abs(tn - float(r["mid_bjd_tdb"])) * 1440); worst_s = max(worst_s, abs(sig - float(r["sigma_min"])))
print(f"4. {len(tw)} transits in 2027, first {tw[0]['mid_bjd_tdb']} BJD_TDB +- {tw[0]['sigma_min']} min, last {tw[-1]['mid_bjd_tdb']} +- {tw[-1]['sigma_min']} min")
check("2027 mid-times: max difference (min)", worst_t, 0.0, 1.0)
check("2027 sigma: max difference (min)", worst_s, 0.0, 0.5)

# ---------------------------------------------------------------- 5. radial velocities
g = np.loadtxt(HERE / "gaia_epoch_rv.csv", delimiter=",", skiprows=1)
c = np.loadtxt(HERE / "cfa_rv.csv", delimiter=",", skiprows=1)
mg, smg = wavg(g[:, 1], g[:, 2]); mc, smc = wavg(c[:, 1], c[:, 2])
chig = float((((g[:, 1] - mg) / g[:, 2]) ** 2).sum())
phs = ((g[:, 0] - 2457000 - T0m) / Pm) % 1
A = np.c_[np.ones(len(g)), -np.sin(2 * np.pi * phs)]; w = 1 / g[:, 2] ** 2
cov = np.linalg.inv(A.T @ (A * w[:, None])); beta = cov @ (A.T @ (w * g[:, 1]))
chi_o = float((w * (g[:, 1] - A @ beta) ** 2).sum()); sK = math.sqrt(cov[1, 1]) * max(1, math.sqrt(chi_o / (len(g) - 2)))
K3 = abs(beta[1]) + 3 * sK
kfac = 28.4329 * (Pm / 365.25) ** (-1 / 3) * S["gaia"]["rv"]["mstar_assumed"] ** (-2 / 3) / 1000
print(f"5. Gaia DR4: {len(g)} RVs, mean {mg:.2f} +- {smg:.2f} km/s, chi2 {chig:.1f} for {len(g) - 1}; K at P = {beta[1]:+.3f} +- {sK:.3f} km/s")
print(f"   3-sigma K < {K3:.2f} km/s -> transiting body < {K3 / kfac:.1f} M_Jup (13 M_Jup would give {13 * kfac:.2f} km/s, 80 M_Jup {80 * kfac:.1f} km/s)")
print(f"   CfA 1982-91: {len(c)} RVs, mean {mc:.2f} +- {smc:.2f}; CfA - Gaia = {mc - mg:+.2f} +- {math.hypot(smc, smg):.2f} km/s")
check("RV 3-sigma mass limit (M_Jup)", K3 / kfac, S["gaia"]["rv"]["Mp_max_mjup_3sigma"], 0.05)

# ---------------------------------------------------------------- 6. depth by reduction
rows = [r for r in csv.DictReader(l for l in open(HERE / "depth_by_reduction.csv") if not l.startswith("#"))]
print("6. depth by light-curve product (ppm, 2-min-equivalent; errors inflated by sqrt(chi2/dof) when > 1):")
for key, want in S["crossdata"]["depth_by_reduction"]["groups"].items():
    prod, era = key.split(" | ")
    lo, hi = (0, 30) if era.startswith("2019") else (30, 100)
    sel = [r for r in rows if r["product"] == prod and lo <= int(r["sector"]) < hi]
    d = np.array([float(r["depth_ppm"]) for r in sel]); sd = np.array([float(r["err_ppm"]) for r in sel])
    m, e = wavg(d, sd); chi = float((((d - m) / sd) ** 2).sum()); e *= max(1.0, math.sqrt(chi / (d.size - 1))) if d.size > 1 else 1.0
    print(f"   {key:42s} {m:5.0f} +- {e:3.0f}  ({d.size} transits)")
    check(f"depth {key}", m, want["mean"], 1.0)

# ---------------------------------------------------------------- 7. Gaia epoch photometry
gp = [r for r in csv.DictReader(l for l in open(HERE / "gaia_epoch_phot_fold.csv") if not l.startswith("#"))]
tgp = np.array([float(r["bjd_tcb_minus_2457000"]) for r in gp]); rel = np.array([float(r["g_rel_ppm"]) for r in gp])
ph = (tgp - T0m + 0.5 * Pm) % Pm - 0.5 * Pm
nin = int((np.abs(ph) < FIT["T14_h"][1] / 48).sum())
rob = 1.4826 * np.median(np.abs(rel - np.median(rel)))
print(f"7. Gaia DR4 G: {len(gp)} transits, {nin} inside a transit window (expected {len(gp) * FIT['T14_h'][1] / 24 / Pm:.2f}); "
      f"closest {np.abs(ph).min() * 24:.2f} h from mid-transit; robust scatter {rob:.0f} ppm per Gaia transit")
check("Gaia transits inside a transit", float(nin), float(S["crossdata"]["gaia_epoch_photometry"]["n_in_transit"]), 0)

# ---------------------------------------------------------------- 8. Keck/HIRES velocities
HR = S["hires"]; CB = HR["combined"]; ZP = HR["zero_point"]
hr = list(csv.DictReader(open(HERE / "hires_rv.csv")))
th, vh, eh = [], [], []
for night in ("19971001", "20001130"):
    rr = [r for r in hr if r["koaid"].split(".")[1] == night]
    v = np.array([float(r["rv_kms"]) for r in rr]); e = np.array([float(r["rv_err_internal_kms"]) for r in rr])
    err = math.sqrt((e ** 2).sum() / len(e) ** 2 + np.std(v, ddof=1) ** 2 / len(v) + CB["sys_per_night"] ** 2)
    th.append(np.mean([float(r["bjd_tdb"]) for r in rr])); vh.append(float(v.mean())); eh.append(err)
th, vh, eh = map(np.array, (th, vh, eh))
print(f"8. Keck/HIRES ({len(hr)} exposures): " + ", ".join(f"{a - 2400000:.1f}: {b:.2f} +- {c:.2f} km/s" for a, b, c in zip(th, vh, eh)) +
      f"; zero point vs Gaia DR3 from {len(ZP['per_star'])} other stars of the same nights {ZP['mean_offset']:+.2f} +- {ZP['mean_offset_err']:.2f} km/s")
for i, ep in enumerate(CB["hires_epochs"]):
    check(f"HIRES night {i + 1} RV (km/s)", vh[i], ep["rv"], 0.002)
    check(f"HIRES night {i + 1} error (km/s)", eh[i], ep["err"], 0.002)
    check(f"HIRES night {i + 1} minus Gaia DR4 mean (km/s)", vh[i] - ZP["mean_offset"] - mg, CB["hires_minus_gaia"][i], 0.01)
t = np.r_[g[:, 0], c[:, 0], th]; v = np.r_[g[:, 1], c[:, 1], vh]; e = np.r_[g[:, 2], c[:, 2], eh]
ds = np.r_[np.zeros(len(g)), np.ones(len(c)), 2 * np.ones(len(th))]
phs = ((t - 2457000 - T0m) / Pm) % 1
A = np.c_[(ds == 0), (ds == 1), (ds == 2), -np.sin(2 * np.pi * phs)].astype(float); w = 1 / e ** 2
cov = np.linalg.inv(A.T @ (A * w[:, None])); beta = cov @ (A.T @ (w * v))
chi_a = float((w * (v - A @ beta) ** 2).sum()); sK = math.sqrt(cov[-1, -1]) * max(1, math.sqrt(chi_a / (len(v) - 4)))
print(f"   K at P with Gaia + CfA + HIRES (one free zero point per instrument, shared by the two HIRES nights): {beta[-1]:+.3f} +- {sK:.3f} km/s -> < {(abs(beta[-1]) + 3 * sK) / kfac:.1f} M_Jup (3 sigma)")
check("K at P, all RVs (km/s)", float(beta[-1]), CB["K_all_free_offsets"]["K"], 0.005)
check("mass limit, all RVs (M_Jup)", (abs(beta[-1]) + 3 * sK) / kfac, CB["K_all_free_offsets"]["Mp_max_mjup_3sigma"], 0.05)

kfac_e = lambda e_: kfac / math.sqrt(1 - e_ ** 2)     # km/s per M_Jup for eccentricity e (sin i = 1)

# ---------------------------------------------------------------- 9. null-calibrated S/N, depth by cadence
IR = json.load(open(HERE / "independent_review.json", encoding="utf-8"))
nz = np.loadtxt(HERE / "null_phase_snr.csv", delimiter=",", comments="#", skiprows=3)
zr, zn = nz[0, 2], nz[1:, 2]
snr_cal = (zr - zn.mean()) / zn.std(ddof=1)
print(f"9. matched filter at the real ephemeris z = {zr:.2f} (sqrt(delta chi2) = {math.sqrt(FIT['dchi2']):.2f}); {zn.size} null ephemerides: "
      f"sd {zn.std(ddof=1):.3f}, max {zn.max():.2f} -> null-calibrated S/N {snr_cal:.1f}")
check("matched filter z vs sqrt(delta chi2)", zr, math.sqrt(FIT["dchi2"]), 0.5)
check("null-calibrated S/N vs the critique's own calibrated fit", snr_cal, IR["shape_and_phase"]["snr_calibrated"], 1.5)
bc = S["per_transit"]["by_cadence"]; vals = np.array([bc[k][0] for k in bc]); errs = np.array([bc[k][1] for k in bc])
cm_, _ = wavg(vals, errs); chi_c = float((((vals - cm_) / errs) ** 2).sum())
print(f"   depth by cadence: chi2 = {chi_c:.1f} for {vals.size - 1} dof, p = {math.exp(-chi_c / 2):.3f} (mild tension)")
check("depth-by-cadence chi2", chi_c, 5.9, 0.1)

# ---------------------------------------------------------------- 10. RV limits without the HIRES zero point
def k_limit(ts, vs, es, e_=0.0, om=0.0):
    sets = len(ts); t_ = np.concatenate(ts); v_ = np.concatenate(vs); w_ = 1 / np.concatenate(es) ** 2
    Z = np.zeros((t_.size, sets)); i0 = 0
    for j, x in enumerate(ts): Z[i0:i0 + len(x), j] = 1; i0 += len(x)
    if e_ == 0:
        shp = -np.sin(2 * np.pi * (((t_ - 2457000 - T0m) / Pm) % 1))
    else:
        f_tr = math.pi / 2 - om; E_tr = 2 * math.atan2(math.sqrt(1 - e_) * math.sin(f_tr / 2), math.sqrt(1 + e_) * math.cos(f_tr / 2))
        M_ = np.mod(2 * np.pi * (t_ - 2457000 - T0m) / Pm + E_tr - e_ * math.sin(E_tr), 2 * np.pi); E_ = M_.copy()
        for _ in range(60): E_ = E_ - (E_ - e_ * np.sin(E_) - M_) / (1 - e_ * np.cos(E_))
        f_ = 2 * np.arctan2(np.sqrt(1 + e_) * np.sin(E_ / 2), np.sqrt(1 - e_) * np.cos(E_ / 2)); shp = np.cos(f_ + om) + e_ * math.cos(om)
    A_ = np.c_[Z, shp]; cv = np.linalg.inv(A_.T @ (A_ * w_[:, None])); bb = cv @ (A_.T @ (w_ * v_))
    ch = float((w_ * (v_ - A_ @ bb) ** 2).sum()); sk = math.sqrt(cv[-1, -1]) * max(1, math.sqrt(ch / (v_.size - A_.shape[1])))
    return abs(bb[-1]) + 3 * sk, bb[-1], sk
GC = ([g[:, 0], c[:, 0]], [g[:, 1], c[:, 1]], [g[:, 2], c[:, 2]])
lc, Kc, sKc = k_limit(*GC)
ecc = max((k_limit(*GC, e_=ee, om=math.radians(o)) [0], ee, o) for ee in (0.1, 0.2, 0.3, 0.4, 0.5) for o in range(0, 360, 15))
print(f"10. Gaia + CfA (HIRES left out), circular: K = {Kc:+.3f} +- {sKc:.3f} km/s -> < {lc / kfac:.2f} M_Jup (3 sigma); "
      f"eccentric e <= 0.5, worst omega (e = {ecc[1]}, omega = {ecc[2]} deg): < {ecc[0] / kfac_e(ecc[1]):.2f} M_Jup "
      f"({ecc[0] / kfac:.2f} without the sqrt(1 - e^2) factor); 13 M_Jup gives {13 * kfac:.2f} km/s")
check("Gaia + CfA circular mass limit vs the critique (M_Jup)", lc / kfac, IR["rv_cross_check"]["gaia_cfa_circular_mjup"], 0.05)
check("eccentric worst case without sqrt(1-e^2) vs the critique (M_Jup)", ecc[0] / kfac, IR["rv_cross_check"]["eccentric_worst_mjup_without_sqrt_1_e2"], 0.1)

# ---------------------------------------------------------------- 11. numbers adopted from the independent critique
H = IR["hgca_row"]
dmu = np.array([H["pmRA"] - H["pmRAhg"], H["pmDE"] - H["pmDEhg"]]); sdmu = np.array([math.hypot(H["e_pmRA"], H["e_pmRAhg"]), math.hypot(H["e_pmDE"], H["e_pmDEhg"])])
dist = 1000 / H["plx"]
def reflex(m2, a_au, m1=0.79):      # primary's orbital speed on the sky (mas/yr), circular face-on orbit
    return 2 * math.pi * a_au * m2 / (m1 + m2) / math.sqrt(a_au ** 3 / (m1 + m2)) / dist * 1000
print(f"11. Hipparcos-Gaia anomaly (Brandt 2021 row): ({dmu[0]:+.3f}, {dmu[1]:+.3f}) +- ({sdmu[0]:.3f}, {sdmu[1]:.3f}) mas/yr, chi2 {((dmu / sdmu) ** 2).sum():.2f} "
      f"(catalogue {H['chi2']:.2f}, with correlations); a 0.12 Msun companion at 20 / 30 au moves the star by {reflex(0.12, 20):.1f} / {reflex(0.12, 30):.1f} mas/yr")
check("HGCA proper-motion difference error (mas/yr)", float(sdmu.mean()), 0.043, 0.002)
check("HGCA chi2 from the row (no correlations)", float(((dmu / sdmu) ** 2).sum()), H["chi2"], 0.4)
CS = IR["companion_survival"]; aa = np.array(CS["a_au"])
for m2, row in CS["surviving"].items():
    row = np.array(row)
    print(f"    {m2} Msun: largest surviving fraction inside 20 au {row[aa <= 20].max():.3f}, at 30 au {row[aa == 30][0]:.3f}, best {row.max():.2f} at {aa[row.argmax()]:.0f} au")
check("0.12 Msun companions surviving inside 20 au (max fraction)", float(np.array(CS["surviving"]["0.12"])[aa <= 20].max()), 0.0, 0.005)
print(f"    50-300 au at {dist:.1f} pc = {50 / dist:.1f}-{300 / dist:.1f} arcsec")
BS = IR["blind_search_2min"]; xm = np.array(BS["scramble_null_max"]); be = xm.std() * math.sqrt(6) / math.pi
for _ in range(200):      # Gumbel maximum likelihood (fixed point for the scale)
    be = xm.mean() - (xm * np.exp(-xm / be)).sum() / np.exp(-xm / be).sum()
mu_ = -be * math.log(np.exp(-xm / be).mean())
p1 = 1 - math.exp(-math.exp(-(BS["snr_on_scramble_grid"] - mu_) / be))
print(f"    2-min blind search: S/N {BS['snr']} vs {xm.size} scrambled maxima (max {xm.max():.2f}); Gumbel p = {p1:.1e} per star -> {p1 * BS['n_stars_in_survey']:.2f} "
      f"chance events in {BS['n_stars_in_survey']} stars")
check("survey look-elsewhere: chance events of this strength", p1 * BS["n_stars_in_survey"], 0.47, 0.05)
FR = IR["ffi_recovery"]; hist = np.array(FR["null_max_hist"]); ed = np.array(FR["null_max_hist_edges"])
print(f"    FFI recovery (S40-86, ephemerides from the 2-min data only): {FR['real_max']} vs {hist.sum()} null maxima, largest {FR['null_max_max']}, {FR['n_null_ge_real']} reach it")
check("FFI nulls counted", float(hist.sum()), 20000.0, 0)
check("FFI nulls at or above the real value", float(hist[ed[:-1] >= FR["real_max"]].sum() + FR["n_null_ge_real"]), 0.0, 0)
tt_ = np.array(IR["shape_and_phase"]["transit_times_min"]); od, ev = tt_[tt_[:, 0] % 2 == 1, 1], tt_[tt_[:, 0] % 2 == 0, 1]
dt_oe = od.mean() - ev.mean(); s_oe = math.hypot(od.std(ddof=1) / math.sqrt(od.size), ev.std(ddof=1) / math.sqrt(ev.size))
print(f"    odd - even transit time {dt_oe:+.1f} +- {s_oe:.1f} min; timing rms {math.sqrt((tt_[:, 1] ** 2).mean()):.1f} min over {len(tt_)} transits")
check("odd-even timing offset (min)", dt_oe, -2.88, 0.05)
s119 = IR["sector119"]["btjd_range"]; in119 = [r for r in tw if s119[0] <= float(r["mid_btjd"]) <= s119[1]]
print(f"    TESS sector 119 ({' to '.join(IR['sector119']['dates_utc'])}): {len(in119)} predicted transit(s): " + ", ".join(f"epoch {r['epoch_from_ref']} BJD_TDB {r['mid_bjd_tdb']} +- {r['sigma_min']} min" for r in in119))
check("transits inside sector 119", float(len(in119)), 1.0, 0)
s14 = IR["sector14"]["btjd_range"]; n14 = [T0m + n * Pm for n in range(int((s14[0] - T0m) / Pm) - 1, int((s14[1] - T0m) / Pm) + 2) if s14[0] <= T0m + n * Pm <= s14[1]]
print(f"    sector 14: transits predicted at BTJD {', '.join(f'{x:.2f}' for x in n14)}, but the star fell at CCD column {IR['sector14']['target_ccd_column']} "
      f"(science pixels start at {IR['sector14']['first_science_column']}): no photometry")
check("predicted transits in sector 14", float(len(n14)), 2.0, 0)

# ---------------------------------------------------------------- 12. earlier listings (prior_listings.csv)
print("\n12. earlier public listings: each quoted value re-formatted from the copied public row and found in the entry")
ENTRY = (HERE.parent.parent / "tic-235941358-01.md").read_text(encoding="utf-8")
PL = {r["key"]: r for r in csv.DictReader(l for l in open(HERE / "prior_listings.csv", encoding="utf-8") if not l.startswith("#"))}
for k_, r_ in PL.items():
    check(f"{k_}: period within 1% of the fit period", abs(float(r_["period_d"]) / P - 1), 0.0, 0.01)
    ok_ = r_["first_listed"] in ENTRY
    print(f"  [{'ok' if ok_ else 'MISMATCH'}] {k_}: first-listed date {r_['first_listed']} quoted in the entry")
    if not ok_: fails.append(f"{k_} date")
quotes = [f"{float(PL['exominer_v1']['value']):.3f} ± {float(PL['exominer_v1']['value_err']):.3f}",
          f"{float(PL['exominer_v2']['value']):.3f} ± {float(PL['exominer_v2']['value_err']):.3f}",
          f"P = {float(PL['exominer_v2']['period_d']):.5f} d", f"P = {float(PL['eumemic']['period_d']):.4f} d",
          f"rank {float(PL['eumemic']['value']):.0f}", f"P = {float(PL['claybrook']['period_d']):.6f} d", f"({float(PL['claybrook']['value']):.3f})"]
for q_ in quotes:
    ok_ = q_ in ENTRY
    print(f"  [{'ok' if ok_ else 'MISMATCH'}] '{q_.replace(chr(177), '+-')}' in the entry")
    if not ok_: fails.append(f"quote {q_}")
check("ExoMiner++ 2.0 score above its 0.5 threshold", float(float(PL["exominer_v2"]["value"]) > 0.5), 1.0, 0)

print("\nInputs not re-derived here (see summary.json and independent_review.json): TRICERATOPS FPP, POSS-I limit, pixel localisation, "
      "FFI null tests, companion Monte Carlo, HIRES spectral reduction.")
print("RESULT:", "all checks agree" if not fails else f"{len(fails)} mismatch(es): {fails}")
sys.exit(1 if fails else 0)
