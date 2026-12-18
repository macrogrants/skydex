#!/usr/bin/env python3
"""Audit of Gaia DR4 5750619883999186176 (offline; numpy + scipy; about 20 s).

    python3 -I audit.py            print every number quoted in the follow-up
    python3 -I audit.py --figure   also draw audit.png (needs matplotlib)

Reads the tables written by rebuild.py. Conventions (Gaia DR4 epoch astrometry): t in days from J2017.5;
along-scan model w = dra* sin(psi) + ddec cos(psi) + parallax pf + tau (pmra* sin(psi) + pmdec cos(psi)) + colour cf
+ Thiele-Innes orbit [A X cos(psi) + B X sin(psi) + F Y cos(psi) + G Y sin(psi)], X = cos E - e, Y = sqrt(1-e^2) sin E;
the colour coefficient has a Gaussian prior of 0.085. RV: v = gamma + K [cos(nu + omega) + e cos(omega)].
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
YR = 365.25
COLOUR_PRIOR = 0.085
KMS_PER_AU_YR = 4.740470463
J2017P5_JD = 2457936.875


def rows(name):
    return list(csv.DictReader(open(HERE / name)))


def col(rs, k):
    return np.array([float(r[k]) if r[k] not in ("", None) else np.nan for r in rs])


def section(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


cat = {}
for r in rows("catalog.csv"):
    # DR4 tables by their short name; earlier releases keep the schema prefix (gaiadr3.gaia_source)
    key = r["table"].split(".")[1] if r["table"].startswith("gaiadr4.") else r["table"]
    cat[(key, r["column"])] = r["value"]


def cv(table, column):
    v = cat.get((table, column), "")
    try:
        return float(v)
    except ValueError:
        return v


# --- models ----------------------------------------------------------------------------------------------
def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def true_anom(t, P, e, tp):
    E = kepler_E(2 * np.pi * (t - tp) / P, e)
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def base(d):
    sp, cp, tau = np.sin(d["psi"]), np.cos(d["psi"]), d["t"] / YR
    return np.column_stack([sp, cp, d["pf"], tau * sp, tau * cp, d["cf"]])


def orbit_design(d, P, e, tp):
    E = kepler_E(2 * np.pi * (d["t"] - tp) / P, e)
    X, Y = np.cos(E) - e, math.sqrt(1 - e * e) * np.sin(E)
    sp, cp = np.sin(d["psi"]), np.cos(d["psi"])
    B5 = base(d)
    return np.column_stack([B5[:, :5], X * cp, X * sp, Y * cp, Y * sp, B5[:, 5]])


def wls(X, y, sig):
    Xa = np.vstack([X / sig[:, None], np.eye(X.shape[1])[-1:] / COLOUR_PRIOR])
    ya = np.append(y / sig, 0.0)
    q, r = np.linalg.qr(Xa)
    beta = np.linalg.solve(r, q.T @ ya)
    res = (y - X @ beta) / sig
    return beta, np.linalg.inv(r.T @ r), float(res @ res)


def campbell(A, B, F, G):
    pp, pm = math.atan2(B - F, A + G), math.atan2(-B - F, A - G)
    om, Om = 0.5 * (pp + pm), 0.5 * (pp - pm)
    k = (A + G) / math.cos(pp) if abs(math.cos(pp)) > abs(math.sin(pp)) else (B - F) / math.sin(pp)
    m = (A - G) / math.cos(pm) if abs(math.cos(pm)) > abs(math.sin(pm)) else (-B - F) / math.sin(pm)
    a, ci = 0.5 * (k + m), (k - m) / (k + m)
    if a < 0:
        a, om = -a, om + math.pi
    return a, math.degrees(math.acos(max(-1, min(1, ci)))), math.degrees(om) % 360, math.degrees(Om) % 360


def fit_orbit(d, sig, starts, plx_fixed=None):
    """Non-linear in (P, e, Tp); everything else linear. plx_fixed removes the parallax column and subtracts it."""
    y = d["w"] - (plx_fixed * d["pf"] if plx_fixed is not None else 0.0)
    best = None
    for P0, e0, tp0 in starts:
        def res(x):
            P, e, tp = x
            if not 0 <= e < 0.97:
                return np.full(len(y) + 1, 1e3)
            X = orbit_design(d, P, e, tp)
            if plx_fixed is not None:
                X = np.delete(X, 2, axis=1)
            b, _, _ = wls(X, y, sig)
            return np.append((y - X @ b) / sig, b[-1] / COLOUR_PRIOR)
        r = least_squares(res, [P0, e0, tp0], x_scale=[10, 0.01, 2], method="lm")
        c2 = float(np.sum(r.fun ** 2))
        if best is None or c2 < best[0]:
            best = (c2, r.x)
    P, e, tp = best[1]
    X = orbit_design(d, P, e, tp)
    if plx_fixed is not None:
        X = np.delete(X, 2, axis=1)
    b, cov, c2 = wls(X, y, sig)
    return dict(P=P, e=e, tp=tp, beta=b, cov=cov, chi2=best[0])


def m2_from_mf(mf, m1):
    """Solve M2^3 / (M1 + M2)^2 = mf."""
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if mid ** 3 / (m1 + mid) ** 2 < mf else (lo, mid)
    return 0.5 * (lo + hi)


# --- data ----------------------------------------------------------------------------------------------------
tr = rows("transits.csv")
d = {k: col(tr, k) for k in ("t", "psi", "pf", "w", "s", "cf", "n")}
d["psi"] = np.radians(d["psi"])
d["transit_id"] = np.array([int(r["transit_id"]) for r in tr])
rvr = rows("rv_epochs.csv")
rv = {k: col(rvr, k) for k in ("t", "rv_dr4", "rv_dr4_err", "outlier_prob", "rv_albireo", "rv_albireo_err", "deblended_ccds")}
rv["transit_id"] = np.array([int(r["transit_id"]) for r in rvr])

# 0 ----------------------------------------------------------------------------------------------------------
section("0  The parent's numbers, as DR4 publishes them")
for k in ("solution_type", "original_solution_types", "significance", "gof", "parallax", "parallax_error", "period", "period_error", "eccentricity",
          "inclination", "arg_periastron", "pos_ascending_node", "semi_major_axis", "semi_amplitude_primary", "semi_amplitude_primary_error",
          "center_of_mass_velocity", "rv_n_obs_primary", "rv_n_good_obs_primary", "t_periastron"):
    print(f"nss_two_body_orbit.{k} = {cv('nss_two_body_orbit', k)}")
for k in ("m1", "m1_ref", "m2", "m2_lower", "m2_upper", "fluxratio", "fluxratio_upper"):
    print(f"nss_masses.{k} = {cv('nss_masses', k)}")
plx_cat = cv("nss_two_body_orbit", "parallax")
bias = cv("gaia_source", "tentative_parallax_bias")
plx_corr = plx_cat - bias
print(f"tentative_parallax_bias {bias:.4f} -> corrected parallax {plx_corr:.4f} mas, distance {1000 / plx_corr:.1f} pc")

# 1 ----------------------------------------------------------------------------------------------------------
section("1  Catalogue flags (nssvet's checks) and the image-shape statistic in context")
print(f"spurious_signal astro_scanangle_ampl35_over_error {cv('spurious_signal', 'astro_scanangle_ampl35_over_error'):.2f} (DPAC flags > 5 at P < 1 yr); "
      f"phot_g_scanangle_sig24 {cv('spurious_signal', 'phot_g_scanangle_sig24'):.2f}")
print(f"all_source_astrometry: RUWE {cv('all_source_astrometry', 'ruwe'):.2f}, ipd_gof_harmonic_amplitude {cv('all_source_astrometry', 'ipd_gof_harmonic_amplitude'):.3f} "
      f"(nssvet flags > 0.1), ipd_frac_multi_peak {cv('all_source_astrometry', 'ipd_frac_multi_peak'):.0f}; DR3 ipd harmonic {cv('gaiadr3.gaia_source', 'ipd_gof_harmonic_amplitude'):.3f}")
print(f"all_source_rvs: scan_angle_signal_significance {cv('all_source_rvs', 'scan_angle_signal_significance'):.2f}, amplitude {cv('all_source_rvs', 'scan_angle_signal_amplitude'):.1f} km/s; "
      f"deblended RV transits {cv('all_source_rvs', 'rv_nb_deblended_transits'):.0f} of {cv('all_source_rvs', 'rv_nb_transits'):.0f}")
fi = rows("field_ipd.csv")
ipd, ruwe = col(fi, "ipd_gof_harmonic_amplitude"), col(fi, "ruwe")
ok = np.isfinite(ipd) & np.isfinite(ruwe)
tip, tru = cv("all_source_astrometry", "ipd_gof_harmonic_amplitude"), cv("all_source_astrometry", "ruwe")
print(f"field stars, G 12-13.5 within 3 deg: n {ok.sum()}; median ipd harmonic {np.median(ipd[ok]):.3f}; fraction above the target's {tip:.3f}: {np.mean(ipd[ok] > tip):.3f}")
for lo, hi in ((0, 1.4), (1.4, 3), (3, 8), (8, 1e9)):
    m = ok & (ruwe >= lo) & (ruwe < hi)
    print(f"   RUWE {lo:g}-{hi:g}: n {m.sum():4d}, median ipd {np.median(ipd[m]):.3f}, fraction above {tip:.3f}: {np.mean(ipd[m] > tip):.2f}")

# 2 ----------------------------------------------------------------------------------------------------------
section("2  Epoch astrometry: the orbit and the parallax from the along-scan data alone")
print(f"transits {len(d['t'])}, median formal error {np.median(d['s']):.3f} mas")
P_c, e_c, tp_c = cv("nss_two_body_orbit", "period"), cv("nss_two_body_orbit", "eccentricity"), cv("nss_two_body_orbit", "t_periastron")
b, cov, c2 = wls(orbit_design(d, P_c, e_c, tp_c), d["w"], d["s"])
a0, inc, om, Om = campbell(*b[5:9])
print(f"linear refit at the catalogue P, e, Tp: parallax {b[2]:.3f}, a0 {a0:.3f} mas, i {inc:.1f}, omega {om:.1f}, Omega {Om:.1f}, chi2 {c2:.1f} for {len(d['t']) - 10} dof")
b5, _, c5 = wls(base(d), d["w"], d["s"])
print(f"5-parameter (no orbit) chi2 {c5:.0f}")
starts = [(P0, e0, 144.4) for P0 in (300, 315, 328.75, 345, 365, 380) for e0 in (0.2, 0.36, 0.5)]
AF = fit_orbit(d, d["s"], starts)
p = np.concatenate([[AF["P"], AF["e"], AF["tp"]], AF["beta"]])


def full_res(p):
    X = orbit_design(d, *p[:3])
    return np.append((d["w"] - X @ p[3:]) / d["s"], p[-1] / COLOUR_PRIOR)


J = np.zeros((len(full_res(p)), len(p)))
for k in range(len(p)):
    h = 1e-6 * max(1, abs(p[k]))
    dp = np.zeros_like(p)
    dp[k] = h
    J[:, k] = (full_res(p + dp) - full_res(p - dp)) / (2 * h)
Cf = np.linalg.inv(J.T @ J)
err = np.sqrt(np.diag(Cf))
a0f, incf, omf, Omf = campbell(*AF["beta"][5:9])
print(f"astrometry alone, everything free: P {AF['P']:.2f} +/- {err[0]:.2f} d, e {AF['e']:.4f} +/- {err[1]:.4f}, Tp {AF['tp']:.2f} +/- {err[2]:.2f}, "
      f"parallax {AF['beta'][2]:.3f} +/- {err[5]:.3f} mas, a0 {a0f:.3f} mas, i {incf:.1f}, omega {omf:.1f}, Omega {Omf:.1f}; chi2 {AF['chi2']:.1f} for {len(d['t']) - 13} dof")
corr = Cf[5] / (err[5] * err)
print("largest |correlation| of the parallax with another parameter: %.2f" % np.max(np.abs(np.delete(corr, 5))))
print(f"P = {AF['P'] / YR:.4f} yr")
prof = []
for plx in (2.249, 2.3765, 2.6, 2.8, 3.0, 3.1, round(AF["beta"][2], 3), 3.2, 3.342):
    f = fit_orbit(d, d["s"], [(AF["P"], AF["e"], AF["tp"]), (300, 0.3, 140), (365, 0.3, 150)], plx_fixed=plx)
    prof.append((plx, f["chi2"] - AF["chi2"]))
    print(f"parallax fixed at {plx:.4f}: delta chi2 {f['chi2'] - AF['chi2']:8.1f}  (P {f['P']:.1f}, e {f['e']:.3f})")

section("2b  Single-star (5-parameter) parallaxes in the DR2, DR3 and DR4 time windows, from the same epoch data")
model = orbit_design(d, AF["P"], AF["e"], AF["tp"]) @ AF["beta"]
win = {"DR2": (2456863.5, 2457531.5, "gaia_source", "gaiadr2"), "DR3": (2456863.5, 2457901.5, "gaia_source", "gaiadr3"),
       "DR4": (2456863.5, 2458868.5, "all_source_astrometry", "gaiadr4")}
pub = {"DR2": [r for r in rows("catalog.csv") if r["table"] == "gaiadr2.gaia_source"],
       "DR3": [r for r in rows("catalog.csv") if r["table"] == "gaiadr3.gaia_source"],
       "DR4": [r for r in rows("catalog.csv") if r["table"] == "gaiadr4.all_source_astrometry"]}
windows = {}
for lab, (j1, j2, _, _) in win.items():
    m = (d["t"] >= j1 - J2017P5_JD) & (d["t"] <= j2 - J2017P5_JD)
    dd = {k: v[m] for k, v in d.items()}
    X5 = base(dd)
    js = np.geomspace(0.01, 5, 300)
    nll = [0.5 * wls(X5, dd["w"], np.hypot(dd["s"], j))[2] + np.sum(np.log(np.hypot(dd["s"], j))) for j in js]
    jit = js[int(np.argmin(nll))]
    bw, cw, _ = wls(X5, dd["w"], np.hypot(dd["s"], jit))
    bm, _, _ = wls(X5, model[m], np.hypot(dd["s"], jit))
    pv = {r["column"]: float(r["value"]) for r in pub[lab]}
    windows[lab] = (bw[2], math.sqrt(cw[2, 2]), bm[2], pv["parallax"], pv["parallax_error"])
    print(f"{lab}: {m.sum()} transits; 5p fit to the epoch data: parallax {bw[2]:.3f} +/- {math.sqrt(cw[2, 2]):.3f}, pmdec {bw[4]:.2f}; "
          f"5p fit to the orbit model: parallax {bm[2]:.3f}; published: parallax {pv['parallax']:.3f} +/- {pv['parallax_error']:.3f}, pmdec {pv['pmdec']:.2f}")

# 3 ----------------------------------------------------------------------------------------------------------
section("3  Radial velocities: the same orbit from the RVs alone, and the amplitude a dark companion requires")


def rv_model(t, P, e, tp, om_rad, K, g):
    return g + K * (np.cos(true_anom(t, P, e, tp) + om_rad) + e * np.cos(om_rad))


def rv_free(t, y, s):
    f = lambda p: (y - rv_model(t, *p)) / s  # noqa: E731
    best = None
    for tps in np.linspace(0, 328.75, 8, endpoint=False):
        for oms in (0.5, 2.0, 3.5, 5.0):
            r = least_squares(f, [328.75, 0.3, tps, oms, 18.0, 21.0], bounds=([200, 0, -2000, -10, 0, -100], [600, 0.95, 4000, 20, 100, 100]))
            if best is None or r.cost < best.cost:
                best = r
    C = np.linalg.inv(best.jac.T @ best.jac)
    red = 2 * best.cost / (len(t) - 6)
    return best.x, np.sqrt(np.diag(C) * max(red, 1)), red


x, ex, red = rv_free(rv["t"], rv["rv_dr4"], rv["rv_dr4_err"])
tpr = (x[2] - AF["tp"] + x[0] / 2) % x[0] - x[0] / 2 + AF["tp"]
print(f"DR4 epoch RVs alone (n {len(rv['t'])}): P {x[0]:.1f} +/- {ex[0]:.1f} d, e {x[1]:.3f} +/- {ex[1]:.3f}, Tp {tpr:.1f} +/- {ex[2]:.1f}, "
      f"omega {math.degrees(x[3]) % 360:.1f} +/- {math.degrees(ex[3]):.1f}, K {x[4]:.2f} +/- {ex[4]:.2f}, gamma {x[5]:.2f} +/- {ex[5]:.2f}; reduced chi2 {red:.2f}")


def k_fixed_shape(t, y, s):
    nu = true_anom(t, AF["P"], AF["e"], AF["tp"])
    xx = np.cos(nu + math.radians(omf)) + AF["e"] * math.cos(math.radians(omf))
    A = np.column_stack([xx, np.ones_like(xx)])
    best = None
    for jit in np.linspace(0, 8, 81):
        w = 1 / (s ** 2 + jit ** 2)
        N = A.T @ (A * w[:, None])
        q = np.linalg.solve(N, A.T @ (w * y))
        L = np.sum((y - A @ q) ** 2 * w) - np.sum(np.log(w))
        if best is None or L < best[0]:
            best = (L, q, np.sqrt(np.diag(np.linalg.inv(N))), jit)
    return best


Ks = {}
for lab, m, yk, sk in (("DR4 epoch RVs", np.isfinite(rv["rv_dr4"]), "rv_dr4", "rv_dr4_err"),
                       ("albireo RVs", np.isfinite(rv["rv_albireo"]), "rv_albireo", "rv_albireo_err"),
                       ("albireo RVs, no deblended transit", np.isfinite(rv["rv_albireo"]) & (rv["deblended_ccds"] == 0), "rv_albireo", "rv_albireo_err")):
    _, q, e_, jit = k_fixed_shape(rv["t"][m], rv[yk][m], rv[sk][m])
    Ks[lab] = (q[0], e_[0], q[1], e_[1], jit, int(m.sum()))
    print(f"{lab:34s} (n {m.sum()}), orbit shape fixed to the astrometry (omega {omf:.1f}): K {q[0]:.2f} +/- {e_[0]:.2f}, gamma {q[1]:.2f} +/- {e_[1]:.2f}, jitter {jit:.1f} km/s")
dv = rv["rv_albireo"] - rv["rv_dr4"]
print(f"albireo minus DR4 per transit: median {np.nanmedian(dv):.2f}, robust scatter {1.4826 * np.nanmedian(np.abs(dv - np.nanmedian(dv))):.2f} km/s; "
      f"deblended transits {int(np.sum(rv['deblended_ccds'] > 0))}")
P_yr = AF["P"] / YR
s_i = math.sin(math.radians(incf))


def k_dark(plx):
    return 2 * math.pi * (a0f / plx) * s_i / (P_yr * math.sqrt(1 - AF["e"] ** 2)) * KMS_PER_AU_YR


Kobs, eK = Ks["DR4 epoch RVs"][:2]
for lab, plx in (("orbit parallax, corrected", plx_corr), ("orbit parallax, as published", plx_cat), ("GSP-Phot distance 421 pc", 1000 / cv("ap_xp", "distance_gspphot")),
                 ("DR3 parallax", float(windows["DR3"][3]))):
    print(f"K needed if the photocentre traces the primary, at parallax {plx:.4f} ({lab}): {k_dark(plx):.2f} km/s -> observed/needed {Kobs / k_dark(plx):.3f} "
          f"({(Kobs - k_dark(plx)) / eK:+.1f} sigma)")
r = Kobs / k_dark(plx_corr)
er = eK / k_dark(plx_corr)
print(f"observed/needed at the corrected parallax: {r:.3f} +/- {er:.3f}; a luminous companion makes the needed K larger, never smaller")
print("light limit (2 sigma): 1 - beta/B >= 1/(r + 2 er) with B = M2/(M1+M2)")
mf_ast = (a0f / plx_corr) ** 3 / P_yr ** 2
mf_rv = 1.0361e-7 * (1 - AF["e"] ** 2) ** 1.5 * Kobs ** 3 * AF["P"]
print(f"astrometric mass function a1^3/P^2 (corrected parallax): {mf_ast:.4f} Msun; spectroscopic f(M) from K: {mf_rv:.4f} Msun, / sin^3 i = {mf_rv / s_i ** 3:.4f}")
mf_unc = mf_ast * (plx_corr / plx_cat) ** 3
print(f"with the parallax as published ({plx_cat:.4f}, no bias correction): a1^3/P^2 {mf_unc:.4f} Msun, M2 {m2_from_mf(mf_unc, 0.8145656):.3f} for M1 0.815 (nss_masses m2 {cv('nss_masses', 'm2'):.3f})")
for m1 in (0.815, 0.85, 1.05):
    m2a = m2_from_mf(mf_ast, m1)
    m2r = m2_from_mf(mf_rv / s_i ** 3, m1)
    m2r_lo, m2r_hi = m2_from_mf(1.0361e-7 * (1 - AF["e"] ** 2) ** 1.5 * (Kobs - eK) ** 3 * AF["P"] / s_i ** 3, m1), \
        m2_from_mf(1.0361e-7 * (1 - AF["e"] ** 2) ** 1.5 * (Kobs + eK) ** 3 * AF["P"] / s_i ** 3, m1)
    B = m2a / (m1 + m2a)
    beta_max = B * (1 - 1 / (r + 2 * er))
    print(f"M1 {m1:.3f}: M2 from a0 and the parallax {m2a:.3f}; from K and i alone (no parallax) {m2r:.3f} ({m2r_lo:.3f}-{m2r_hi:.3f} for K +/- 1 sigma); "
          f"companion share of G-band light <= {beta_max:.3f} (2 sigma) -> L2/L1 <= {beta_max / (1 - beta_max):.3f}")

section("3b  Velocity residuals against scan angle (the all_source_rvs scan-angle statistic is for a constant velocity)")
psi_of = dict(zip(d["transit_id"], d["psi"]))
mm = np.array([t in psi_of for t in rv["transit_id"]])
nu = true_anom(rv["t"], AF["P"], AF["e"], AF["tp"])
q0, q1 = Ks["DR4 epoch RVs"][0], Ks["DR4 epoch RVs"][2]
resid = rv["rv_dr4"] - (q1 + q0 * (np.cos(nu + math.radians(omf)) + AF["e"] * math.cos(math.radians(omf))))
ps = np.array([psi_of.get(t, np.nan) for t in rv["transit_id"]])
for lab, vals in (("residuals from the orbit", resid), ("velocities with no orbit", rv["rv_dr4"] - np.average(rv["rv_dr4"], weights=1 / rv["rv_dr4_err"] ** 2))):
    A = np.column_stack([np.cos(ps[mm]), np.sin(ps[mm]), np.ones(mm.sum())])
    w = 1 / rv["rv_dr4_err"][mm] ** 2
    N = A.T @ (A * w[:, None])
    qq = np.linalg.solve(N, A.T @ (w * vals[mm]))
    c0 = float(np.sum((vals[mm] - np.average(vals[mm], weights=w)) ** 2 * w))
    c1 = float(np.sum((vals[mm] - A @ qq) ** 2 * w))
    print(f"{lab}: {mm.sum()} transits matched to a scan angle; scan-angle sinusoid amplitude {math.hypot(qq[0], qq[1]):.1f} km/s, delta chi2 {c0 - c1:.1f} for 2 parameters")

# 4 ----------------------------------------------------------------------------------------------------------
section("4  The host on a colour-magnitude diagram of well-measured field stars")
G, br, ag, ebr = cv("gaia_source", "phot_g_mean_mag"), cv("gaia_source", "bp_rp"), cv("gaia_source", "ag"), cv("gaia_source", "ebpminrp")
MGt = G + 5 * math.log10(plx_corr / 100) - ag
brt = br - ebr
print(f"host: G {G:.3f}, (BP-RP)0 {brt:.3f}, A_G {ag:.4f}; M_G {MGt:.3f} at the corrected orbit parallax")
print(f"GSP-Phot (XP): Teff {cv('ap_xp', 'teff_gspphot'):.0f}, logg {cv('ap_xp', 'logg_gspphot'):.2f}, [M/H] {cv('ap_xp', 'mh_gspphot'):+.2f}, M_G {cv('ap_xp', 'absmag_g_gspphot'):.2f}, "
      f"distance {cv('ap_xp', 'distance_gspphot'):.0f} pc (parallax {1000 / cv('ap_xp', 'distance_gspphot'):.3f}); FLAME mass {cv('ap_xp', 'mass_flame'):.3f}, L {cv('ap_xp', 'lum_flame'):.2f}")
print(f"GSP-Spec (RVS, calibrated): Teff {cv('ap_rvs', 'teff_gspspec_calib'):.0f}, logg {cv('ap_rvs', 'logg_gspspec_calib'):.2f}, [M/H] {cv('ap_rvs', 'mh_gspspec_calib'):+.2f}; "
      f"FLAME-spec mass {cv('ap_rvs', 'mass_flame_spec'):.3f}, L {cv('ap_rvs', 'lum_flame_spec'):.2f}; DR3 GSP-Phot [M/H] {cv('gaiadr3.astrophysical_parameters', 'mh_gspphot'):+.2f}, "
      f"DR3 GSP-Spec [M/H] {cv('gaiadr3.astrophysical_parameters', 'mh_gspspec'):+.2f}")
fc = rows("field_cmd.csv")
fG, fbr, fplx, fag, febr, fmh = (col(fc, k) for k in ("phot_g_mean_mag", "bp_rp", "parallax", "ag", "ebpminrp", "mh"))
fMG = fG + 5 * np.log10(fplx / 100) - np.nan_to_num(fag)
fbr0 = fbr - np.nan_to_num(febr)
sel = np.abs(fbr0 - brt) < 0.02
qs = np.percentile(fMG[sel], [2.5, 16, 50, 84, 97.5])
print(f"field: {len(fc)} stars within 6 deg with parallax > 2 mas, parallax/error > 50, RUWE < 1.2; {sel.sum()} within 0.02 mag of the host's colour")
print(f"   their M_G: 2.5/16/50/84/97.5 percentiles {np.round(qs, 2).tolist()}; faintest {fMG[sel].max():.2f}; fainter than the host: {int(np.sum(fMG[sel] > MGt))}")
print(f"   host below the median by {MGt - qs[2]:.2f} mag, below the faintest by {MGt - fMG[sel].max():.2f} mag")
for lo, hi in ((-0.5, -0.25), (-0.25, 0.0), (0.0, 0.5)):
    m = sel & (fmh >= lo) & (fmh < hi)
    print(f"   GSP-Phot [M/H] {lo:+.2f} to {hi:+.2f}: n {m.sum()}, median M_G {np.median(fMG[m]):.2f}")
print(f"host M_G if the parallax were {1000 / cv('ap_xp', 'distance_gspphot'):.3f} (GSP-Phot distance): {G + 5 * math.log10(1 / cv('ap_xp', 'distance_gspphot') * 1000 / 100) - ag:.2f}")
L = 10 ** (-0.4 * (MGt + 0.071 - 4.74))
R = math.sqrt(L) * (5772 / cv("ap_xp", "teff_gspphot")) ** 2
print(f"luminosity at the orbit parallax (BC_G 0.071 from FLAME): {L:.2f} Lsun; radius for Teff {cv('ap_xp', 'teff_gspphot'):.0f} K: {R:.2f} Rsun")
L421 = L * (plx_corr * cv("ap_xp", "distance_gspphot") / 1000) ** 2
print(f"luminosity if the star were at the GSP-Phot distance: {L421:.2f} Lsun (FLAME's lum_flame: {cv('ap_xp', 'lum_flame'):.2f})")
vt = 4.74047 * math.hypot(cv("all_source_astrometry", "pmra"), cv("all_source_astrometry", "pmdec")) / plx_corr
print(f"tangential velocity {vt:.1f} km/s at the corrected orbit parallax; centre-of-mass RV {cv('nss_two_body_orbit', 'center_of_mass_velocity'):.1f} km/s; "
      f"DR4 RV template Teff {cv('all_source_rvs', 'rv_template_teff'):.0f}, logg {cv('all_source_rvs', 'rv_template_logg'):.1f}, [Fe/H] {cv('all_source_rvs', 'rv_template_fe_h'):+.2f}")

# 5 ----------------------------------------------------------------------------------------------------------
section("5  RVS line widths (albireo rest-frame stacks; same template and procedure for every star)")
bro = rows("broadening.csv")
bys = {}
for r_ in bro:
    bys.setdefault(r_["source_id"], []).append((float(r_["vsini"]), float(r_["chi2"]), r_["dr4_vbroad"], int(r_["n_transits"])))
best_b = {}
for sid, v in bys.items():
    a = np.array([(x[0], x[1]) for x in v])
    k = int(a[:, 1].argmin())
    s_ = slice(max(k - 2, 0), min(k + 3, len(a)))
    pc = np.polyfit(a[s_, 0], a[s_, 1], 2)
    vb = -pc[1] / (2 * pc[0])
    sb = 1 / math.sqrt(pc[0])  # delta chi2 = 1 from the local parabola (formal: RVS pixels are correlated)
    best_b[sid] = (vb, v[0][2], v[0][3], sb)
    print(f"{sid}: DR4 vbroad {v[0][2] or '(none: G_RVS > 11)':>22s}  best broadening of the stack {vb:5.1f} +/- {sb:.1f} km/s  ({v[0][3]} transits)")
for r_ in rows("controls.csv"):
    print(f"   control {r_['source_id']}: G {float(r_['phot_g_mean_mag']):.2f}, G_RVS {float(r_['grvs_mag']):.2f}, BP-RP {float(r_['bp_rp']):.3f}, RUWE {float(r_['ruwe']):.2f}, "
          f"vbroad {float(r_['vbroad']):.1f} +/- {float(r_['vbroad_error']):.1f}, {r_['rv_nb_transits']} RV transits")
print(f"host: G_RVS {cv('all_source_rvs', 'grvs_mag'):.2f}, BP-RP {cv('gaia_source', 'bp_rp'):.3f}")
v26 = [float(r_["vbroad"]) for r_ in rows("controls.csv") if 20 < float(r_["vbroad"]) < 40][0]
s_orb = math.sin(math.radians(cv("nss_two_body_orbit", "inclination")))
print(f"if the host's lines are broadened like the vbroad {v26:.1f} control's by rotation: P_rot / sin i = {2 * math.pi * R * 695700 / v26 / 86400:.2f} d at R {R:.2f} Rsun; "
      f"{2 * math.pi * R * 695700 / v26 / 86400 * s_orb:.2f} d if the spin is aligned with the orbit (sin i = {s_orb:.2f})")
fr_ = rows("field_rverr.csv")
ee = col(fr_, "rv_mean_of_errors")
te = cv("all_source_rvs", "rv_mean_of_errors")
print(f"DR4 mean per-transit RV error: host {te:.2f} km/s; {len(ee)} field stars with G_RVS 11.9-12.15 and BP-RP 0.70-0.82: median {np.median(ee):.2f}, "
      f"97.5th percentile {np.percentile(ee, 97.5):.2f}; fraction with errors >= the host's {np.mean(ee >= te):.3f}")

# 6 ----------------------------------------------------------------------------------------------------------
section("6  Photometry: TESS (QLP, TESS-SPOC) and Gaia epoch G")
for r_ in rows("tess_summary.csv"):
    print(f"sector {r_['sector']:>3s} {r_['pipeline']:9s} {r_['flux']:12s}: strongest 0.3-3 d period {float(r_['best_period_d']):.3f} d, semi-amplitude {float(r_['semi_amplitude_ppt']):.2f} ppt, "
          f"power {float(r_['power']):.3f}, point-to-point rms {float(r_['p2p_rms_ppt']):.2f} ppt")
gp = rows("gaia_phot.csv")
gm = col(gp, "g_mag")
print(f"Gaia epoch G: {len(gm)} transits, robust rms {1.4826 * np.median(np.abs(gm - np.median(gm))):.4f} mag; phot_variable_best_class {cat.get(('gaia_source', 'phot_variable_best_class'))}")

# 7 ----------------------------------------------------------------------------------------------------------
section("7  Points of the page's plot (astrometry alone: delta chi2, and its square root, against a fixed parallax)")
for plx, dc in prof:
    print(f"parallax {plx:.4f}: delta chi2 {dc:.1f}, sqrt {math.sqrt(max(dc, 0)):.1f}")

# figure -------------------------------------------------------------------------------------------------------
if "--figure" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "legend.fontsize": 6.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "savefig.dpi": 200})
    fig, ax = plt.subplots(2, 3, figsize=(7.2, 4.8), constrained_layout=True)
    A_ = ax.ravel()

    def letter(a, s):
        a.text(-0.17, 1.03, s, transform=a.transAxes, fontweight="bold", fontsize=9, va="bottom")

    # a: RV curve
    ph = ((rv["t"] - AF["tp"]) / AF["P"]) % 1
    A_[0].errorbar(ph, rv["rv_dr4"], yerr=rv["rv_dr4_err"], fmt="o", ms=2.5, color="0.3", lw=0.6, label="DR4 epoch RVs")
    tt = AF["tp"] + np.linspace(0, 1, 400) * AF["P"]
    nu_ = true_anom(tt, AF["P"], AF["e"], AF["tp"])
    shape = np.cos(nu_ + math.radians(omf)) + AF["e"] * math.cos(math.radians(omf))
    A_[0].plot(np.linspace(0, 1, 400), q1 + Kobs * shape, color="#c0392b", lw=1.2, label=f"fit, K {Kobs:.1f} km/s")
    A_[0].plot(np.linspace(0, 1, 400), q1 + k_dark(plx_corr) * shape, color="#2471a3", lw=1, ls=":", label=f"dark companion, ϖ {plx_corr:.2f}: {k_dark(plx_corr):.1f}")
    kd = k_dark(1000 / cv("ap_xp", "distance_gspphot"))
    A_[0].plot(np.linspace(0, 1, 400), q1 + kd * shape, color="#7f8c8d", lw=1, ls="--", label=f"dark companion, 421 pc: {kd:.1f}")
    A_[0].set_xlabel("orbital phase (astrometric orbit)")
    A_[0].set_ylabel("radial velocity (km/s)")
    A_[0].legend(loc="upper left")
    A_[0].set_ylim(-25, 112)
    letter(A_[0], "a")
    # b: parallax profile
    pp_ = np.array(prof)
    A_[1].plot(pp_[:, 0], pp_[:, 1], "o-", color="#c0392b", ms=3, lw=1)
    A_[1].set_yscale("symlog", linthresh=1)
    for lab, x_, c_ in (("DR2", float(windows["DR2"][3]), "0.6"), ("DR3", float(windows["DR3"][3]), "0.45"), ("421 pc", 1000 / cv("ap_xp", "distance_gspphot"), "#2471a3")):
        A_[1].axvline(x_, color=c_, lw=0.8, ls="--")
        A_[1].text(x_ + (0.02 if lab == "421 pc" else -0.02), 1.5, lab, rotation=90, fontsize=6, color=c_, ha="left" if lab == "421 pc" else "right", va="bottom")
    A_[1].set_xlabel("parallax held fixed (mas)")
    A_[1].set_ylabel("Δχ² of the orbit fit (astrometry only)")
    A_[1].set_ylim(0, 3e4)
    A_[1].set_xlim(1.45, 3.45)
    letter(A_[1], "b")
    # c: parallax history
    labs = ["DR2", "DR3", "DR4"]
    xs = np.arange(3)
    A_[2].errorbar(xs - 0.1, [windows[k][3] for k in labs], yerr=[windows[k][4] for k in labs], fmt="s", color="0.2", ms=4, lw=0.8, label="published")
    A_[2].errorbar(xs + 0.1, [windows[k][0] for k in labs], yerr=[windows[k][1] for k in labs], fmt="o", color="#c0392b", ms=4, lw=0.8,
                   label="5p fit, DR4 epochs in window")
    A_[2].plot(xs + 0.1, [windows[k][2] for k in labs], "x", color="#2471a3", ms=5, label="5p fit, orbit model")
    A_[2].axhline(AF["beta"][2], color="#c0392b", lw=0.8, ls=":")
    A_[2].text(0.5, AF["beta"][2] + 0.05, f"full orbit fit, {AF['beta'][2]:.3f}", fontsize=6, color="#c0392b", ha="center")
    A_[2].set_xticks(xs)
    A_[2].set_xticklabels(["DR2\nwindow", "DR3\nwindow", "DR4\n(all)"])
    A_[2].set_ylabel("parallax (mas)")
    A_[2].set_ylim(0.5, 3.9)
    A_[2].legend(loc="lower center")
    letter(A_[2], "c")
    # d: CMD
    A_[3].scatter(fbr0, fMG, s=2, color="0.6", lw=0, label="field, ϖ/σ > 50, RUWE < 1.2")
    A_[3].plot(brt, MGt, "*", color="#c0392b", ms=9, label="host at orbit parallax")
    MG421 = G + 5 * math.log10(1 / cv("ap_xp", "distance_gspphot") * 1000 / 100) - ag
    A_[3].plot(brt, MG421, "*", color="#2471a3", mfc="none", ms=9, label="host if at 421 pc")
    A_[3].set_xlim(0.55, 1.0)
    A_[3].set_ylim(7.4, 2.0)
    A_[3].set_xlabel("(BP − RP)₀")
    A_[3].set_ylabel("M_G")
    A_[3].legend(loc="lower left", markerscale=1.2)
    letter(A_[3], "d")
    # e: RVS line widths against DR4 vbroad
    ctl = [(float(b_[1]), b_[0], b_[3]) for b_ in best_b.values() if b_[1] != ""]
    hb = [b_ for b_ in best_b.values() if b_[1] == ""][0]
    A_[4].axhspan(hb[0] - hb[3], hb[0] + hb[3], color="#c0392b", alpha=0.2, lw=0)
    A_[4].axhline(hb[0], color="#c0392b", lw=1.2, label="host (no DR4 vbroad)")
    A_[4].errorbar([c[0] for c in ctl], [c[1] for c in ctl], yerr=[c[2] for c in ctl], fmt="o", color="0.25", ms=4, lw=0.8,
                   label="field dwarfs, G_RVS 11.0")
    A_[4].set_xlim(0, 62)
    A_[4].set_ylim(0, 80)
    A_[4].set_xlabel("DR4 vbroad (km/s)")
    A_[4].set_ylabel("RVS stack broadening (km/s)")
    A_[4].legend(loc="upper left")
    letter(A_[4], "e")
    # f: image-shape statistic
    A_[5].scatter(ruwe[ok], ipd[ok], s=2, color="0.6", lw=0)
    A_[5].plot(tru, tip, "*", color="#c0392b", ms=9)
    A_[5].set_xscale("log")
    A_[5].set_yscale("log")
    A_[5].axhline(0.1, color="0.3", lw=0.6, ls=":")
    A_[5].text(95, 0.085, "nssvet cut, 0.1", fontsize=6, color="0.3", ha="right", va="top")
    A_[5].set_xlabel("RUWE")
    A_[5].set_ylabel("ipd_gof_harmonic_amplitude")
    letter(A_[5], "f")
    fig.savefig(HERE / "audit.png")
    print("\nwrote audit.png")
