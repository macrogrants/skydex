#!/usr/bin/env python3
"""TYC 7113-457-1 = Gaia DR4 5588248714102218496: the giant's mass, the ellipsoidal
light curve and the TESS eclipse clock (Skydex follow-up dr4-giant-mass-and-eclipse-clock).

Offline. Needs numpy and scipy; matplotlib only for --figure. Inputs are the tables in this
folder, made by rebuild.py from the Gaia archive, an albireo reduction of the Gaia RVS epoch
spectra and the ASAS-SN Sky Patrol V3 light curve, plus the parent's
findings/code/tyc-7113-457-1/data.json (TESS eclipse times and positions). Every number
quoted in the follow-up is printed by this script.

    python3 findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/audit.py
    python3 <same path> --figure audit.png

Conventions: times are BJD_TDB. Orbital phase 0 is the conjunction with the giant behind its
companion (true anomaly + omega = 90 deg, radial velocity falling through gamma). The
ellipsoidal model is Morris & Naftilan (1993) as restated by Gomel et al. (2021), with their
correction to the P/2 term for stars near Roche-lobe filling.
"""
import argparse
import csv
import json
import math
import os

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
PARENT_DATA = os.path.join(REPO, "findings", "code", "tyc-7113-457-1", "data.json")

J2017_5 = 2457936.875        # BJD of J2017.5, origin of DR4 t_periastron
C_KMS = 299792.458
DAY_S = 86400.0
AU_RSUN = 1.495978707e8 / 695700.0
RSUN_CM = 6.957e10
GM_SUN_CGS = 1.32712440018e26
MBOL_SUN = 4.74
TEFF_SUN = 5772.0
GAIA_END = 2459000.0         # ASAS-SN split used by the prior-ellipsoidal-asassn follow-up
SEED = 20261216
N_MC = 20000

# Assumptions of the mass Monte Carlo (stated in the follow-up)
TEFF, TEFF_SD = 4050.0, 100.0   # spans DR4 GSP-Phot 4089, GSP-Spec 4007, FLAME model 4043 K
AG_SD = 0.10                    # allowance on DR4 GSP-Phot A_G (formal error is 0.005 mag)
BC_SD = 0.05                    # allowance on DR4 bc_flame
U_G = (0.62, 0.78)              # linear limb darkening, Gaia G, 4000 K giant (uniform)
BETA_GD = (0.06, 0.10)          # gravity-darkening exponent of a convective envelope (uniform)
LAM_G = 0.64                    # micron, effective wavelength used for tau in G
DILUTION = (0.0, 0.04)          # companion share of the G light (uniform)
BANDS = {"bp": (0.51, 0.82), "g": (0.64, 0.70), "rp": (0.78, 0.60)}  # (micron, assumed u)


# --------------------------------------------------------------------------- inputs
def load_catalog():
    cat = {}
    with open(os.path.join(HERE, "catalog.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            cat[(r["table"], r["column"])] = r["value"]
    return cat


def read_table(name):
    with open(os.path.join(HERE, name), newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {k: np.array([r[k] for r in rows]) for k in rows[0]}


def num(a):
    return np.array([float(x) if x not in ("", "nan") else np.nan for x in a])


# --------------------------------------------------------------------------- orbit
def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def true_anomaly(t, P, tp, e):
    M = np.mod(2 * np.pi * (t - tp) / P, 2 * np.pi)
    E = kepler_E(M, e)
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def tp_from_tc(tc, P, e, w):
    """Periastron time from the conjunction time tc (nu + omega = 90 deg)."""
    nu = np.pi / 2 - w
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    return tc - (E - e * np.sin(E)) / (2 * np.pi) * P


def rv_model(t, g, K, P, tp, e, w):
    nu = true_anomaly(t, P, tp, e)
    return g + K * (np.cos(nu + w) + e * np.cos(w))


def z_giant_km(t, K, P, tp, e, w):
    """Line-of-sight position of the giant about the barycentre, km, positive away from us."""
    nu = true_anomaly(t, P, tp, e)
    a1sini = K * P * DAY_S * np.sqrt(1 - e * e) / (2 * np.pi)
    return a1sini * (1 - e * e) / (1 + e * np.cos(nu)) * np.sin(nu + w)


def fit_rv(t, v, s, P, e0, w0, tc0, K0, g0):
    """gamma, K, e cos w, e sin w and the conjunction time free; P fixed."""
    def unpack(p):
        g, K, h, k, tc = p
        return g, K, math.hypot(h, k), math.atan2(k, h), tc

    def res(p):
        g, K, e, w, tc = unpack(p)
        return (rv_model(t, g, K, P, tp_from_tc(tc, P, e, w), e, w) - v) / s

    r = least_squares(res, [g0, K0, e0 * math.cos(w0), e0 * math.sin(w0), tc0], x_scale="jac")
    cov = np.linalg.inv(r.jac.T @ r.jac)
    g, K, e, w, tc = unpack(r.x)
    h, k = r.x[2], r.x[3]
    ge = np.array([h / e, k / e]) if e > 0 else np.zeros(2)
    resid = v - rv_model(t, g, K, P, tp_from_tc(tc, P, e, w), e, w)
    return dict(gamma=g, K=K, e=e, w=w, tc=tc, tp=tp_from_tc(tc, P, e, w),
                gamma_err=math.sqrt(cov[0, 0]), K_err=math.sqrt(cov[1, 1]),
                e_err=math.sqrt(ge @ cov[2:4, 2:4] @ ge), tc_err=math.sqrt(cov[4, 4]),
                chi2=float(np.sum(res(r.x) ** 2)), dof=len(t) - 5,
                rms=float(np.sqrt(np.mean(resid ** 2))), resid=resid)


# --------------------------------------------------------------------------- photometry
def harmonic_fit(t, y, tc, P, groups=None, ks=(1, 2, 3)):
    """Least squares: an offset per group plus cos/sin of k*phi. Errors scaled to the residuals."""
    phi = 2 * np.pi * (t - tc) / P
    if groups is None:
        names, G = ["all"], np.ones((len(t), 1))
    else:
        names = sorted(set(groups))
        G = np.column_stack([(groups == g).astype(float) for g in names])
    X = np.column_stack([G] + [f(k * phi) for k in ks for f in (np.cos, np.sin)])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ coef
    n, p = X.shape
    s = math.sqrt(r @ r / (n - p))
    cov = s ** 2 * np.linalg.inv(X.T @ X)
    ng = G.shape[1]
    ix = {k: (ng + 2 * j, ng + 2 * j + 1) for j, k in enumerate(ks)}
    out = dict(n=n, rms=s, coef=coef, cov=cov, ix=ix, offsets=dict(zip(names, coef[:ng])),
               span=(t.min(), t.max()))
    y0 = y - G @ coef[:ng]
    out["var_explained"] = 1 - (r @ r) / (y0 @ y0)
    if 2 in ks:
        a2, b2 = coef[ix[2][0]], coef[ix[2][1]]
        A2 = math.hypot(a2, b2)
        sub = cov[np.ix_(ix[2], ix[2])]
        gA = np.array([a2, b2]) / A2
        gT = np.array([-b2, a2]) / A2 ** 2
        lag = math.atan2(-b2, -a2) / 2 / (2 * np.pi) * P
        lag = (lag + P / 4) % (P / 2) - P / 4
        out.update(A2=A2, A2_err=math.sqrt(gA @ sub @ gA), a2=a2,
                   lag=lag, lag_err=math.sqrt(gT @ sub @ gT) / 2 / (2 * np.pi) * P)
    for k in ks:
        if k != 2:
            out[f"a{k}"] = coef[ix[k][0]]
            out[f"a{k}_err"] = math.sqrt(cov[ix[k][0], ix[k][0]])
    if 1 in ks and 3 in ks:   # y(pi) - y(0): positive means the phase-0 minimum is deeper
        gD = np.zeros(p)
        gD[ix[1][0]] = gD[ix[3][0]] = -2
        out["depth_diff"] = float(gD @ coef)
        out["depth_diff_err"] = math.sqrt(gD @ cov @ gD)
    return out


def joint_period(tG, yG, sG, tA, yA, camA, sA, tc, P0):
    """Common period and shape for Gaia G and ASAS-SN g; ASAS-SN gets its own scale and offsets."""
    cams = sorted(set(camA))
    C = np.column_stack([(camA == c).astype(float) for c in cams])

    def H(t, P, ab):
        phi = 2 * np.pi * (t - tc) / P
        return sum(ab[2 * j] * np.cos((j + 1) * phi) + ab[2 * j + 1] * np.sin((j + 1) * phi)
                   for j in range(3))

    def res(p):
        P, ab, sc, cG, cA = p[0], p[1:7], p[7], p[8], p[9:]
        return np.concatenate([(yG - cG - H(tG, P, ab)) / sG,
                               (yA - C @ cA - sc * H(tA, P, ab)) / sA])

    h = harmonic_fit(tG, yG, tc, P0)
    ab0 = [h["coef"][i] for i in range(1, 7)]
    r = least_squares(res, [P0] + ab0 + [1.1, 0.0] + [0.0] * len(cams), x_scale="jac")
    dof = len(r.fun) - len(r.x)
    cov = np.linalg.inv(r.jac.T @ r.jac) * (r.fun @ r.fun) / dof
    return r.x[0], math.sqrt(cov[0, 0]), r.x[7], math.sqrt(cov[7, 7])


# --------------------------------------------------------------------------- ellipsoidal model
def eggleton(qE):
    """Roche-lobe radius over separation for a star whose mass ratio to its partner is qE."""
    q23 = qE ** (2 / 3)
    return 0.49 * q23 / (0.6 * q23 + np.log1p(qE ** (1 / 3)))


def m2_from_massfunction(m1, f, sini3):
    m2 = (f / sini3) ** (1 / 3) * (m1 + 1.0) ** (2 / 3)
    for _ in range(80):
        m2 = (f / sini3 * (m1 + m2) ** 2) ** (1 / 3)
    return m2


def gd_tau(beta, T, lam_um):
    x = 14387.768775 / (lam_um * T)
    return beta * x / (-np.expm1(-x))


def alpha_coeffs(u, tau):
    a1 = 15 * u * (2 + tau) / (32 * (3 - u))
    a2 = 3 * (15 + u) * (1 + tau) / (20 * (3 - u))
    return a1, a2


def ellipsoidal(m1, m2, R, sini, u, tau, P):
    """Semi-amplitudes in percent: cos phi, cos 2phi (minus sign taken out), cos 3phi; fill; a."""
    a = ((m1 + m2) * (P / 365.25) ** 2) ** (1 / 3) * AU_RSUN
    q = m2 / m1
    ra = R / a
    fill = R / (eggleton(m1 / m2) * a)
    a1c, a2c = alpha_coeffs(u, tau)
    C2 = 1 + (0.0379 + 0.0050 / (0.0446 + q)) * fill / (1.0909 - fill)
    A2 = 100 * a2c * ra ** 3 * q * sini ** 2 * C2
    A1 = 100 * a1c * ra ** 4 * q * (4 * sini - 5 * sini ** 3)
    A3 = -100 * (5 / 3) * a1c * ra ** 4 * q * sini ** 3
    return A2, A1, A3, fill, a


# --------------------------------------------------------------------------- light of companions
def planck_band(T, lo_um, hi_um):
    lam = np.linspace(lo_um, hi_um, 600) * 1e-6
    B = 1 / (lam ** 5 * np.expm1(0.014387768775 / (lam * T)))
    return float(np.sum((B[1:] + B[:-1]) / 2 * np.diff(lam)))


def ms_star(M):
    """Rough zero-age main-sequence star: L = M^4 (M < 2), 1.4 M^3.5 (M >= 2); R = M^0.8."""
    L = M ** 4 if M < 2 else 1.4 * M ** 3.5
    R = M ** 0.8
    return L, R, TEFF_SUN * (L / R ** 2) ** 0.25


def light_share(stars, T_g, R_g, band):
    lo, hi = band
    fg = R_g ** 2 * planck_band(T_g, lo, hi)
    fc = sum(R ** 2 * planck_band(T, lo, hi) for (_, R, T) in stars)
    return fc / (fg + fc)


def wpct(x, w, q):
    o = np.argsort(x)
    cw = np.cumsum(w[o]) / np.sum(w)
    return np.interp(np.atleast_1d(q) / 100, cw, x[o])


# --------------------------------------------------------------------------- main
def run(verbose=True):
    say = print if verbose else (lambda *a, **k: None)
    cat = load_catalog()

    def cf(table, col):
        return float(cat[(f"gaiadr4.{table}" if "." not in table else table, col)])

    res = {}
    P = cf("nss_two_body_orbit", "period")
    e_cat = cf("nss_two_body_orbit", "eccentricity")
    w_cat = math.radians(cf("nss_two_body_orbit", "arg_periastron"))
    tp_cat = J2017_5 + cf("nss_two_body_orbit", "t_periastron")
    inc, inc_e = cf("nss_two_body_orbit", "inclination"), cf("nss_two_body_orbit", "inclination_error")
    plx = cf("gaia_source", "parallax")
    plx_e = cf("gaia_source", "parallax_error")
    plx_c = plx - cf("gaia_source", "tentative_parallax_bias")
    say("== Gaia DR4 AstroSpectroSB1 (as published)")
    say(f"P = {P:.3f} +- {cf('nss_two_body_orbit', 'period_error'):.3f} d, e = {e_cat:.4f} +- "
        f"{cf('nss_two_body_orbit', 'eccentricity_error'):.4f}, i = {inc:.2f} +- {inc_e:.2f} deg, "
        f"omega = {math.degrees(w_cat):.1f} +- {cf('nss_two_body_orbit', 'arg_periastron_error'):.1f} deg, "
        f"Tp error = {cf('nss_two_body_orbit', 't_periastron_error'):.2f} d")
    say(f"K = {cf('nss_two_body_orbit', 'semi_amplitude_primary'):.2f} +- "
        f"{cf('nss_two_body_orbit', 'semi_amplitude_primary_error'):.2f} km/s, a0 = "
        f"{cf('nss_two_body_orbit', 'semi_major_axis'):.4f} +- {cf('nss_two_body_orbit', 'semi_major_axis_error'):.4f} mas")
    say(f"parallax {plx:.4f} +- {plx_e:.4f} mas, bias-corrected {plx_c:.4f} mas -> {1000 / plx_c:.0f} pc")
    say(f"nss_masses ({cat[('gaiadr4.nss_masses', 'm1_ref')]}): M1 = {cf('nss_masses', 'm1'):.3f} "
        f"({cf('nss_masses', 'm1_lower'):.3f}-{cf('nss_masses', 'm1_upper'):.3f}), M2 = {cf('nss_masses', 'm2'):.2f} "
        f"({cf('nss_masses', 'm2_lower'):.2f}-{cf('nss_masses', 'm2_upper'):.2f}), G flux ratio "
        f"{cf('nss_masses', 'fluxratio'):.4f} ({cf('nss_masses', 'fluxratio_lower'):.3f} to {cf('nss_masses', 'fluxratio_upper'):.3f})")
    f_lpv = float(cat[("gaiadr4.vari_long_period_variable", "model_phot_frequency")].strip("()").split(",")[0])
    say(f"vari_long_period_variable: first frequency -> {1 / f_lpv:.2f} d (= P/{P * f_lpv:.3f}); classifier "
        f"{cat[('gaiadr4.vari_classifier_result[Ovr]', 'classifier_best_class_name')]} "
        f"(p = {float(cat[('gaiadr4.vari_classifier_result[Ovr]', 'classifier_best_class_prob')]):.3f}), "
        f"p(ELL) = {float(cat[('gaiadr4.vari_classifier_result[Ovr]', 'prob_ell')]):.3f}")

    # ---------------- stellar parameters
    say("\n== The giant: Gaia DR3 vs DR4")
    d3 = "gaiadr3.astrophysical_parameters"
    say(f"DR3 GSP-Phot: Teff {cf(d3, 'teff_gspphot'):.0f} K, log g {cf(d3, 'logg_gspphot'):.2f}, A_G "
        f"{cf(d3, 'ag_gspphot'):.2f}, R {cf(d3, 'radius_gspphot'):.1f}; DR3 FLAME R {cf(d3, 'radius_flame'):.1f}, "
        f"L {cf(d3, 'lum_flame'):.0f}, M {cf(d3, 'mass_flame'):.2f}")
    say(f"DR4 GSP-Phot: Teff {cf('ap_xp', 'teff_gspphot'):.0f} K, log g {cf('ap_xp', 'logg_gspphot'):.2f}, "
        f"[M/H] {cf('ap_xp', 'mh_gspphot'):.2f}, A_G {cf('ap_xp', 'ag_gspphot'):.3f}, d {cf('ap_xp', 'distance_gspphot'):.0f} pc")
    say(f"DR4 GSP-Spec calibrated: Teff {cf('ap_rvs', 'teff_gspspec_calib'):.0f} K, log g "
        f"{cf('ap_rvs', 'logg_gspspec_calib'):.2f}; ANN: {cf('ap_rvs', 'teff_gspspec_ann'):.0f} K, "
        f"{cf('ap_rvs', 'logg_gspspec_ann'):.2f}; FLAME model Teff {cf('ap_xp', 'teff_flame_model'):.0f} K")
    say(f"DR4 FLAME (at the GSP-Phot distance): R {cf('ap_xp', 'radius_flame'):.1f}, L {cf('ap_xp', 'lum_flame'):.0f}, "
        f"M {cf('ap_xp', 'mass_flame'):.2f} ({cf('ap_xp', 'mass_flame_lower'):.2f}-{cf('ap_xp', 'mass_flame_upper'):.2f}); "
        f"BC_G {cf('ap_xp', 'bc_flame'):.3f}")
    say(f"vbroad {cf('gaia_source', 'vbroad'):.2f} +- {cf('gaia_source', 'vbroad_error'):.2f} km/s")

    # ---------------- radial velocities
    rv = read_table("rv_epochs.csv")
    t_rv = num(rv["bjd_tdb"])
    n0 = round((np.mean(t_rv) - tp_cat) / P)
    tc0 = tp_from_tc(0.0, P, e_cat, w_cat)   # offset of tc relative to tp
    tc0 = tp_cat - tc0 + n0 * P
    say("\n== Radial velocities (P fixed; gamma, K, e, omega, conjunction free)")
    fits = {}
    for lab, v, s, m in (("DR4 epoch RVs", num(rv["rv_dr4"]), num(rv["rv_dr4_err"]), np.ones(len(t_rv), bool)),
                         ("albireo", num(rv["rv_albireo"]), num(rv["rv_albireo_err"]), np.ones(len(t_rv), bool)),
                         ("albireo, no deblended CCDs", num(rv["rv_albireo"]), num(rv["rv_albireo_err"]),
                          num(rv["deblended_ccds"]) == 0)):
        f = fit_rv(t_rv[m], v[m], s[m], P, e_cat, w_cat, tc0, 33.0, 42.6)
        fits[lab] = f
        say(f"{lab:28s} n={m.sum():2d}  K = {f['K']:.2f} +- {f['K_err']:.2f} km/s, gamma = {f['gamma']:.2f}, "
            f"e = {f['e']:.4f} +- {f['e_err']:.4f}, rms {f['rms']:.2f} km/s, chi2 {f['chi2']:.1f}/{f['dof']}, "
            f"conjunction BJD {f['tc']:.2f} +- {f['tc_err']:.2f}")
    dv = num(rv["rv_albireo"]) - num(rv["rv_dr4"])
    say(f"albireo - DR4 per transit: median {np.median(dv):+.2f} km/s, rms about median "
        f"{np.sqrt(np.mean((dv - np.median(dv)) ** 2)):.2f} km/s")
    orb = fits["DR4 epoch RVs"]
    TC = orb["tc"]
    K_mc = np.mean([fits["DR4 epoch RVs"]["K"], fits["albireo"]["K"]])
    K_sd = math.hypot(fits["DR4 epoch RVs"]["K_err"], (fits["albireo"]["K"] - fits["DR4 epoch RVs"]["K"]) / 2)
    res.update(P=P, TC=TC, orb=orb, fits=fits, rv=rv)

    # ---------------- photometry
    ph = read_table("gaia_epoch_phot.csv")
    say("\n== Gaia DR4 epoch photometry, three orbital harmonics (phase 0 = giant behind companion)")
    hb = {}
    for b in ("g", "bp", "rp"):
        t = num(ph[f"{b}_bjd_tdb"])
        fl = num(ph[f"{b}_flux"])
        m = np.isfinite(t) & np.isfinite(fl)
        y = 100 * (fl[m] / np.median(fl[m]) - 1)
        h = harmonic_fit(t[m], y, TC, P)
        hb[b] = h
        res[f"gaia_{b}"] = (t[m], y)
        say(f"Gaia {b.upper():2s} n={h['n']:2d}: P/2 semi-amplitude {h['A2']:.2f} +- {h['A2_err']:.2f} %, minimum - "
            f"conjunction {h['lag']:+.2f} +- {h['lag_err']:.2f} d, cos(phi) {h['a1']:+.2f} +- {h['a1_err']:.2f}, "
            f"cos(3phi) {h['a3']:+.2f} +- {h['a3_err']:.2f}, phase-0 minimum deeper by {h['depth_diff']:.2f} +- "
            f"{h['depth_diff_err']:.2f} %, rms {h['rms']:.2f} %")
    hP2 = harmonic_fit(*res["gaia_g"], TC, P, ks=(2,))
    say(f"Gaia G: the P/2 term alone explains {100 * hP2['var_explained']:.1f}% of the variance; three harmonics "
        f"{100 * hb['g']['var_explained']:.1f}%")
    say(f"Band ratios of the P/2 amplitude: BP/G {hb['bp']['A2'] / hb['g']['A2']:.3f} +- "
        f"{hb['bp']['A2'] / hb['g']['A2'] * math.hypot(hb['bp']['A2_err'] / hb['bp']['A2'], hb['g']['A2_err'] / hb['g']['A2']):.3f}, "
        f"RP/G {hb['rp']['A2'] / hb['g']['A2']:.3f} +- "
        f"{hb['rp']['A2'] / hb['g']['A2'] * math.hypot(hb['rp']['A2_err'] / hb['rp']['A2'], hb['g']['A2_err'] / hb['g']['A2']):.3f}")
    pred = {}
    for b, (lam, u) in BANDS.items():
        pred[b] = alpha_coeffs(u, gd_tau(0.08, TEFF, lam))[1]
    say(f"Predicted (alpha2 ratio, beta = 0.08, Teff {TEFF:.0f} K, assumed u BP/G/RP = "
        f"{BANDS['bp'][1]}/{BANDS['g'][1]}/{BANDS['rp'][1]}): BP/G {pred['bp'] / pred['g']:.3f}, RP/G {pred['rp'] / pred['g']:.3f}")

    an = read_table("asassn_nightly.csv")
    ta, ya, band, cam = num(an["bjd"]), num(an["dflux_pct"]), an["band"], an["camera"]
    say("\n== ASAS-SN Sky Patrol V3 nightly medians (camera offsets fitted)")
    sel = {"g after BJD 2459000": (band == "g") & (ta >= GAIA_END),
           "g before BJD 2459000": (band == "g") & (ta < GAIA_END),
           "V (all)": band == "V"}
    ha = {}
    for lab, m in sel.items():
        h = harmonic_fit(ta[m], ya[m], TC, P, groups=cam[m])
        ha[lab] = h
        y0, y1 = (h["span"][0] - 2400000.5), (h["span"][1] - 2400000.5)
        say(f"{lab:21s} {h['n']:4d} nights (MJD {y0:.0f}-{y1:.0f}): P/2 {h['A2']:.2f} +- {h['A2_err']:.2f} %, "
            f"minimum - conjunction {h['lag']:+.2f} +- {h['lag_err']:.2f} d, cos(3phi) {h['a3']:+.2f} +- "
            f"{h['a3_err']:.2f}, phase-0 minimum deeper by {h['depth_diff']:.2f} +- {h['depth_diff_err']:.2f} %, "
            f"rms {h['rms']:.2f} %")
    res.update(hb=hb, ha=ha, asassn=(ta, ya, band, cam))
    mg = band == "g"
    Pph, Pph_e, sc, sc_e = joint_period(*res["gaia_g"], hb["g"]["rms"], ta[mg], ya[mg], cam[mg],
                                        harmonic_fit(ta[mg], ya[mg], TC, P, groups=cam[mg])["rms"], TC, P)
    say(f"Photometric period, Gaia G 2014-2020 + ASAS-SN g 2018-2026: {Pph:.2f} +- {Pph_e:.2f} d "
        f"(orbit {P:.2f} +- {cf('nss_two_body_orbit', 'period_error'):.2f}; difference "
        f"{(Pph - P) / math.hypot(Pph_e, cf('nss_two_body_orbit', 'period_error')):+.1f} sigma); ASAS-SN g / G "
        f"amplitude {sc:.2f} +- {sc_e:.2f}")

    # ---------------- luminosity, radius
    Gm = cf("gaia_source", "phot_g_mean_mag")
    AG = cf("ap_xp", "ag_gspphot")
    BC = cf("ap_xp", "bc_flame")
    rng = np.random.default_rng(SEED)
    N = N_MC
    plx_d = rng.normal(plx_c, plx_e, N)
    Ld = 10 ** (-0.4 * (Gm - rng.normal(AG, AG_SD, N) - 5 * np.log10(100 / plx_d) + rng.normal(BC, BC_SD, N) - MBOL_SUN))
    Td = rng.normal(TEFF, TEFF_SD, N)
    Rd = np.sqrt(Ld) * (TEFF_SUN / Td) ** 2
    incd = np.radians(rng.normal(inc, inc_e, N))
    sinid = np.sin(incd)
    Kd = rng.normal(K_mc, K_sd, N)
    e = orb["e"]
    fd = 1.0361e-7 * (1 - e * e) ** 1.5 * Kd ** 3 * P
    ud = rng.uniform(*U_G, N)
    taud = gd_tau(rng.uniform(*BETA_GD, N), Td, LAM_G)
    dild = rng.uniform(*DILUTION, N)
    Aobs = rng.normal(hb["g"]["A2"], hb["g"]["A2_err"], N)
    L50 = np.percentile(Ld, [16, 50, 84])
    R50 = np.percentile(Rd, [16, 50, 84])
    vs = 2 * np.pi * Rd * 695700.0 * sinid / (P * DAY_S)
    say("\n== The giant at the orbit's distance")
    say(f"M_G = {Gm - AG - 5 * np.log10(100 / plx_c):.3f}; L = {L50[1]:.0f} ({L50[0]:.0f}-{L50[2]:.0f}) Lsun, "
        f"R = {R50[1]:.1f} ({R50[0]:.1f}-{R50[2]:.1f}) Rsun for Teff {TEFF:.0f} +- {TEFF_SD:.0f} K")
    vq = np.percentile(vs, [16, 50, 84])
    say(f"synchronous v sin i = {vq[1]:.1f} ({vq[0]:.1f}-{vq[2]:.1f}) km/s; Gaia vbroad {cf('gaia_source', 'vbroad'):.1f}")
    for lab, lg in (("GSP-Spec calibrated", cf("ap_rvs", "logg_gspspec_calib")), ("GSP-Spec ANN", cf("ap_rvs", "logg_gspspec_ann"))):
        Mg = 10 ** lg * (R50[1] * RSUN_CM) ** 2 / GM_SUN_CGS
        say(f"mass from log g ({lab}, {lg:.2f}) and R = {R50[1]:.1f}: {Mg:.2f} Msun (x/ 1.26 per 0.1 dex)")
    f_nom = 1.0361e-7 * (1 - e * e) ** 1.5 * K_mc ** 3 * P
    say(f"mass function f(M) = {f_nom:.3f} Msun (K = {K_mc:.2f} +- {K_sd:.2f}); M2 >= f/sin^3 i = "
        f"{f_nom / math.sin(math.radians(inc)) ** 3:.2f} Msun")

    # ---------------- ellipsoidal mass Monte Carlo
    m1g = np.geomspace(0.3, 8.0, 160)
    M1 = m1g[None, :]
    M2g = m2_from_massfunction(M1, fd[:, None], sinid[:, None] ** 3)
    A2g, _, _, fillg, _ = ellipsoidal(M1, M2g, Rd[:, None], sinid[:, None], ud[:, None], taud[:, None], P)
    A2g = np.where(fillg < 1, A2g, np.inf)
    target = Aobs / (1 - dild)
    below = A2g <= target[:, None]
    j = np.argmax(below, axis=1)
    rows = np.arange(N)
    ok = below.any(axis=1) & (j > 0)
    ok &= np.isfinite(A2g[rows, np.maximum(j - 1, 0)])
    jj = np.maximum(j, 1)
    lo, hi = A2g[rows, jj - 1], A2g[rows, jj]
    with np.errstate(invalid="ignore", divide="ignore"):
        x = (np.log(lo) - np.log(target)) / (np.log(lo) - np.log(hi))
        m1s = np.exp(np.log(m1g[jj - 1]) + x * (np.log(m1g[jj]) - np.log(m1g[jj - 1])))
    m1s, idx = m1s[ok], rows[ok]
    m2s = m2_from_massfunction(m1s, fd[idx], sinid[idx] ** 3)
    A2s, A1s, A3s, fills, _ = ellipsoidal(m1s, m2s, Rd[idx], sinid[idx], ud[idx], taud[idx], P)
    q = lambda a: np.percentile(a, [16, 50, 84])
    M1q, M2q, Fq = q(m1s), q(m2s), q(fills)
    m1_up = cf("nss_masses", "m1_upper")
    say(f"\n== Ellipsoidal amplitude -> masses ({N} draws, {ok.sum()} solved; seed {SEED})")
    say(f"M1 = {M1q[1]:.2f} ({M1q[0]:.2f}-{M1q[2]:.2f}) Msun, M2 = {M2q[1]:.2f} ({M2q[0]:.2f}-{M2q[2]:.2f}) Msun, "
        f"Roche-lobe fill {Fq[1]:.2f} ({Fq[0]:.2f}-{Fq[2]:.2f}); 2.5-97.5%: M1 {np.percentile(m1s, 2.5):.2f}-"
        f"{np.percentile(m1s, 97.5):.2f}, M2 {np.percentile(m2s, 2.5):.2f}-{np.percentile(m2s, 97.5):.2f}")
    say(f"P(M1 < {m1_up:.3f}, the nss_masses upper bound) = {100 * np.mean(m1s < m1_up):.1f}%")
    a3q = np.percentile(A3s, [16, 50, 84])
    a1q = np.percentile(A1s, [16, 50, 84])
    say(f"predicted cos(3phi) {a3q[1]:+.2f} ({a3q[0]:+.2f} to {a3q[2]:+.2f}) %, cos(phi) {a1q[1]:+.2f} % "
        f"(observed G {hb['g']['a3']:+.2f} +- {hb['g']['a3_err']:.2f}, {hb['g']['a1']:+.2f} +- {hb['g']['a1_err']:.2f})")
    m1_esa = cf("nss_masses", "m1")
    m2e = m2_from_massfunction(m1_esa, fd, sinid ** 3)
    A2e, _, _, fe, _ = ellipsoidal(m1_esa, m2e, Rd, sinid, ud, taud, P)
    okf = fe < 1
    Aeq = np.percentile(A2e[okf], [16, 50, 84])
    say(f"at ESA's M1 = {m1_esa:.3f}: predicted P/2 amplitude {Aeq[1]:.1f} ({Aeq[0]:.1f}-{Aeq[2]:.1f}) % "
        f"(observed {hb['g']['A2']:.2f}), fill {np.median(fe):.2f}, giant overflows in {100 * np.mean(~okf):.1f}% of draws")
    Rm, sm = np.median(Rd), math.sin(math.radians(inc))
    fill_med = lambda m: float(Rm / (eggleton(m / m2_from_massfunction(m, f_nom, sm ** 3)) *
                                     ((m + m2_from_massfunction(m, f_nom, sm ** 3)) * (P / 365.25) ** 2) ** (1 / 3) / (1 / AU_RSUN)))
    mm = np.geomspace(0.2, 3, 2000)
    m_rlof = mm[np.argmax(np.array([fill_med(m) for m in mm]) < 1)]
    say(f"for R = {Rm:.1f} Rsun the giant fills its Roche lobe below M1 = {m_rlof:.2f} Msun")
    band_q = np.full((len(m1g), 3), np.nan)
    for k in range(len(m1g)):
        col = A2g[:, k]
        if np.mean(np.isfinite(col)) > 0.5:
            band_q[k] = np.percentile(np.where(np.isfinite(col), col, 1e9), [16, 50, 84])
    res.update(m1g=m1g, band_q=band_q, m_rlof=m_rlof, R50=R50, M1q=M1q, M2q=M2q, m1s=m1s, m2s=m2s, f_nom=f_nom, sini=sm)

    # ---------------- light of the companion
    ns = read_table("nssvet_summary.csv")
    nv = {(s, k): v for s, k, v in zip(ns["stage"], ns["field"], ns["value"])}
    a0, a0e = cf("nss_two_body_orbit", "semi_major_axis"), cf("nss_two_body_orbit", "semi_major_axis_error")
    a0d = rng.normal(a0, a0e, N)
    kdark = 2 * np.pi * a0d / plx_d * sinid / (P * math.sqrt(1 - e * e)) * 1.495978707e8 / DAY_S
    kr = Kd / kdark
    krq = np.percentile(kr, [2.5, 16, 50, 84, 97.5])
    say("\n== Light of the companion")
    say(f"K_dark from the catalogue a0, i and corrected parallax: {np.median(kdark):.2f} km/s; K/K_dark = "
        f"{krq[2]:.3f} ({krq[1]:.3f}-{krq[3]:.3f}; 97.5% {krq[4]:.3f}) with the refitted K")
    say(f"nssvet catalogue stage: K/K_dark = {float(nv[('catalogue', 'k_ratio_aspsb1')]):.3f} +- "
        f"{float(nv[('catalogue', 'k_ratio_aspsb1_err')]):.3f}, verdict {nv[('catalogue', 'verdict')]}; epoch-stage joint "
        f"fit {float(nv[('epoch', 'epoch_k_ratio_p50')]):.3f} ({float(nv[('epoch', 'epoch_k_ratio_p16')]):.3f}-"
        f"{float(nv[('epoch', 'epoch_k_ratio_p84')]):.3f}; 97.5% {float(nv[('epoch', 'epoch_k_ratio_p97p5')]):.3f})")
    say(f"nssvet epoch stage: {nv[('epoch', 'verdict_reasons')]}")
    say(f"nssvet period table, astrometry only ({nv[('periods', 'n_transits')]} transits): P = "
        f"{float(nv[('periods', 'period_best')]):.2f} +- {float(nv[('periods', 'period_best_error')]):.2f} d, a0 = "
        f"{float(nv[('periods', 'a0_best')]):.3f} +- {float(nv[('periods', 'a0_best_error')]):.3f} mas; next period "
        f"{float(nv[('periods', 'next_period')]):.1f} d at 2 dlnL = {float(nv[('periods', 'next_two_dlnl')]):.0f}; "
        f"P differs from the catalogue's by {(float(nv[('periods', 'period_best')]) - P) / float(nv[('periods', 'period_best_error')]):+.1f} "
        f"of its own error")
    B = np.median(m2s / (m1s + m2s))
    kr97 = float(nv[("epoch", "epoch_k_ratio_p97p5")])
    say(f"with B = M2/(M1+M2) = {B:.3f}: companion share of G light <= {100 * B * (1 - 1 / kr97):.1f}% (nssvet 97.5%), "
        f"<= {100 * B * (1 - 1 / krq[4]):.1f}% (catalogue 97.5%)")
    Tg, Rg = TEFF, float(np.median(Rd))
    GB, TB = (0.33, 1.05), (0.60, 1.00)
    say("rough zero-age main-sequence companions (blackbody fluxes; evolved stars are brighter):")
    for kind, m2v in (("single", 2.4), ("single", 2.9), ("equal pair", 2.4), ("equal pair", 2.9)):
        stars = [ms_star(m2v)] if kind == "single" else [ms_star(m2v / 2)] * 2
        bG = light_share(stars, Tg, Rg, GB)
        bT = light_share(stars, Tg, Rg, TB)
        m1v = math.sqrt(m2v ** 3 * sm ** 3 / f_nom) - m2v          # giant mass that goes with this M2
        Bv = m2v / (m1v + m2v)
        extra = f", deepest eclipse of an equal pair ~{100 * bT / 2:.2f}% of TESS light" if kind != "single" else ""
        say(f"  {kind:10s} M2 = {m2v:.1f} with M1 = {m1v:.2f} (each star {stars[0][2]:.0f} K, L {stars[0][0]:.1f}): "
            f"G share {100 * bG:.1f}%, TESS share {100 * bT:.2f}%, K/K_dark {1 / (1 - bG / Bv):.3f}{extra}")
    for mpair in (1.1, 1.45):
        bT = light_share([ms_star(mpair)] * 2, Tg, Rg, TB)
        say(f"  pair of two {mpair:.2f} Msun stars: TESS share {100 * bT:.2f}% (an eclipse of 0.28% needs >= ~0.56%)")

    # ---------------- eclipse clock
    pdata = json.load(open(PARENT_DATA))
    ec = pdata["eclipse_clock"]
    ci = {c: i for i, c in enumerate(ec["columns"])}
    te = np.array([r[ci["btjd"]] for r in ec["rows"]]) + 2457000.0
    late = np.array([r[ci["late_s"]] for r in ec["rows"]], float)
    err = np.array([r[ci["err_s"]] for r in ec["rows"]], float)
    D = -z_giant_km(te, orb["K"], P, orb["tp"], orb["e"], orb["w"]) / C_KMS      # delay per unit M1/M2, s
    S = orb["K"] * P * DAY_S * math.sqrt(1 - e * e) / (2 * np.pi) / C_KMS
    tt = (te - te.mean()) / 1000.0
    X3 = np.column_stack([np.ones_like(tt), tt, D]) / err[:, None]
    yw = late / err
    c3, *_ = np.linalg.lstsq(X3, yw, rcond=None)
    cov3 = np.linalg.inv(X3.T @ X3)
    chi3 = float(np.sum((yw - X3 @ c3) ** 2))
    rho, rho_e = c3[2], math.sqrt(cov3[2, 2])
    X2 = X3[:, :2]
    chi0 = float(np.sum((yw - X2 @ np.linalg.lstsq(X2, yw, rcond=None)[0]) ** 2))

    def chi_at(r):
        y = (late - r * D) / err
        return float(np.sum((y - X2 @ np.linalg.lstsq(X2, y, rcond=None)[0]) ** 2))

    rho_parent = m1_esa / 2.09
    rho_ell = float(np.median(m1s / m2s))
    say("\n== TESS eclipse clock (parent's 16 eclipse times; delay shape fixed by the RV orbit)")
    say(f"delay amplitude per unit M1/M2 = {S:.0f} s; fitted M1/M2 = {rho:.3f} +- {rho_e:.3f} -> amplitude "
        f"{rho * S:.0f} +- {rho_e * S:.0f} s; chi2 {chi3:.1f}/{len(te) - 3}; no delay: chi2 {chi0:.1f} "
        f"(delta chi2 {chi0 - chi3:.1f}, {math.sqrt(max(chi0 - chi3, 0)):.1f} sigma)")
    say(f"expected for the parent's 0.826/2.09 Msun: {rho_parent * S:.0f} s (delta chi2 {chi_at(rho_parent) - chi3:.1f}); "
        f"for the ellipsoidal masses (M1/M2 = {rho_ell:.3f}): {rho_ell * S:.0f} s (delta chi2 {chi_at(rho_ell) - chi3:.1f})")
    w = np.exp(-0.5 * ((m1s / m2s - rho) / rho_e) ** 2)
    ess = w.sum() ** 2 / (w ** 2).sum()
    jm1, jm2 = wpct(m1s, w, [16, 50, 84]), wpct(m2s, w, [16, 50, 84])
    say(f"amplitude and clock together (if the pair is the companion): M1 = {jm1[1]:.2f} ({jm1[0]:.2f}-{jm1[2]:.2f}), "
        f"M2 = {jm2[1]:.2f} ({jm2[0]:.2f}-{jm2[2]:.2f}) Msun [{ess:.0f} effective draws]")
    m1_lo_hi = []
    for r in (rho - rho_e, rho + rho_e):
        mm2 = np.geomspace(0.05, 5, 4000)
        rr = mm2 / m2_from_massfunction(mm2, f_nom, sm ** 3)
        m1_lo_hi.append(float(np.interp(r, rr, mm2)))
    say(f"clock alone, 1 sigma: M1 = {m1_lo_hi[0]:.2f}-{m1_lo_hi[1]:.2f} Msun (nominal K and i)")
    res.update(te=te, late=late, err=err, D=D, c3=c3, rho=rho, rho_e=rho_e, rho_parent=rho_parent,
               rho_ell=rho_ell, S=S, m1_clock=m1_lo_hi, jm1=jm1, jm2=jm2)

    ep = pdata["eclipse_position"]
    pi_ = {c: i for i, c in enumerate(ep["columns"])}
    sec = np.array([r[pi_["sector"]] for r in ep["rows"]])
    off = np.array([r[pi_["arcsec_toward_neighbour"]] for r in ep["rows"]], float)
    oe = np.array([r[pi_["err"]] for r in ep["rows"]], float)
    m = sec != 8
    wm = np.sum(off[m] / oe[m] ** 2) / np.sum(1 / oe[m] ** 2)
    chi = np.sum(((off[m] - wm) / oe[m]) ** 2)
    say("\n== TESS eclipse positions (parent's table, sector 8 left out)")
    say(f"weighted mean {wm:+.2f} arcsec toward the neighbour; chi2 about it {chi:.0f} for {m.sum() - 1} dof")
    for lab, gm in (("sectors 7-88", m & (sec <= 88)), ("sectors 108-110", m & (sec >= 108))):
        mu = np.sum(off[gm] / oe[gm] ** 2) / np.sum(1 / oe[gm] ** 2)
        say(f"  {lab}: {mu:+.2f} +- {1 / math.sqrt(np.sum(1 / oe[gm] ** 2)):.2f} arcsec")
    nb = read_table("neighbours.csv")
    say("Gaia DR4 sources within 20 arcsec and the eclipse depth each would need to give 0.28% of the total:")
    for sid, gmag, sep in zip(nb["source_id"], num(nb["phot_g_mean_mag"]), num(nb["sep_arcsec"])):
        if sep > 0.5:
            say(f"  {sid}  G = {gmag:5.2f}  {sep:5.1f} arcsec  needs {100 * 0.0028 * 10 ** (0.4 * (gmag - Gm)):6.1f}% deep")
    return res


# --------------------------------------------------------------------------- figure
def figure(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rc = {"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "legend.fontsize": 7,
          "xtick.labelsize": 7, "ytick.labelsize": 7, "xtick.direction": "out", "ytick.direction": "out",
          "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
          "font.family": "DejaVu Sans"}
    P, TC, orb = res["P"], res["TC"], res["orb"]
    fold = lambda t: ((t - TC) / P) % 1.0
    xx = np.linspace(0, 1, 400)
    ph = 2 * np.pi * xx

    def curve(h):
        c, ix = h["coef"], h["ix"]
        return sum(c[ix[k][0]] * np.cos(k * ph) + c[ix[k][1]] * np.sin(k * ph) for k in ix)

    with plt.rc_context(rc):
        fig, axs = plt.subplots(2, 2, figsize=(7.2, 6.2), gridspec_kw=dict(wspace=0.32, hspace=0.80))
        ax = axs[0, 0]
        tg, yg = res["gaia_g"]
        hg = res["hb"]["g"]
        ax.plot(fold(tg), yg - hg["offsets"]["all"], "o", ms=2.3, color="0.45", label="Gaia G, 93 epochs (2014–2020)")
        ta, ya, band, cam = res["asassn"]
        h = res["ha"]["g after BJD 2459000"]
        m = (band == "g") & (ta >= GAIA_END)
        yc = ya[m] - np.array([h["offsets"][c] for c in cam[m]])
        bins = (fold(ta[m]) * 25).astype(int)
        bx = np.array([fold(ta[m])[bins == b].mean() for b in range(25)])
        by = np.array([yc[bins == b].mean() for b in range(25)])
        be = np.array([yc[bins == b].std(ddof=1) / math.sqrt((bins == b).sum()) for b in range(25)])
        ax.errorbar(bx, by, be, fmt="s", ms=2.6, lw=0.8, color="#c0392b",
                    label=f"ASAS-SN g after Gaia, {h['n']} nights (binned)")
        ax.plot(xx, curve(hg), color="0.2", lw=1)
        ax.plot(xx, curve(h), color="#c0392b", lw=1)
        ax.set_xlim(0, 1)
        ax.set_xlabel("Orbital phase (0 = giant behind companion)")
        ax.set_ylabel("Flux change (%)")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0))
        ax.text(-0.2, 1.33, "a", transform=ax.transAxes, fontweight="bold", fontsize=9)

        ax = axs[0, 1]
        rv = res["rv"]
        t = num(rv["bjd_tdb"])
        f = res["fits"]["albireo"]
        ax.errorbar(fold(t), num(rv["rv_albireo"]), num(rv["rv_albireo_err"]), fmt="o", ms=2.6, lw=0.8,
                    color="#2c7fb8", label="albireo, 33 Gaia RVS epoch spectra")
        tm = TC + xx * P
        ax.plot(xx, rv_model(tm, f["gamma"], f["K"], P, f["tp"], f["e"], f["w"]), color="0.2", lw=1,
                label=f"orbit fit, K = {f['K']:.1f} km/s")
        ax.set_xlim(0, 1)
        ax.set_xlabel("Orbital phase (0 = giant behind companion)")
        ax.set_ylabel("Radial velocity (km/s)")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0))
        ax.text(-0.2, 1.33, "b", transform=ax.transAxes, fontweight="bold", fontsize=9)

        ax = axs[1, 0]
        m1g, bq = res["m1g"], res["band_q"]
        ax.axvspan(0.3, res["m_rlof"], color="0.88", lw=0, label="giant overflows its Roche lobe")
        lo, hi = res["m1_clock"]
        ax.axvspan(max(lo, 0.3), hi, facecolor="none", edgecolor="#8e44ad", hatch="///", lw=0,
                   label="eclipse clock, 1σ (if the pair is the companion)")
        ax.fill_between(m1g, bq[:, 0], bq[:, 2], color="#9ecae1", lw=0, label=f"model, R = {res['R50'][1]:.0f} ({res['R50'][0]:.0f}–{res['R50'][2]:.0f}) R$_\\odot$")
        ax.plot(m1g, bq[:, 1], color="#2c7fb8", lw=1)
        A, Ae = res["hb"]["g"]["A2"], res["hb"]["g"]["A2_err"]
        ax.axhspan(A - Ae, A + Ae, color="#c0392b", alpha=0.6, lw=0, label="observed, Gaia G")
        ax.axvline(0.826, color="0.3", ls="--", lw=0.8)
        ax.text(0.86, 36, "ESA 0.83", fontsize=7, va="top", rotation=90)
        ax.axvline(1.725, color="0.3", ls=":", lw=0.8)
        ax.text(1.77, 36, "FLAME 1.73", fontsize=7, va="top", rotation=90)
        ax.set_yscale("log")
        ax.set_ylim(1, 40)
        ax.set_xlim(0.3, 3.0)
        ax.set_yticks([1, 2, 3, 5, 10, 20, 30])
        ax.set_yticklabels(["1", "2", "3", "5", "10", "20", "30"])
        ax.set_xlabel("Giant mass M$_1$ (M$_\\odot$)")
        ax.set_ylabel("P/2 semi-amplitude in G (%)")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0))
        ax.text(-0.2, 1.62, "c", transform=ax.transAxes, fontweight="bold", fontsize=9)

        ax = axs[1, 1]
        te, late, err, D, c3 = res["te"], res["late"], res["err"], res["D"], res["c3"]
        lin = c3[0] + c3[1] * (te - te.mean()) / 1000.0
        ax.errorbar(fold(te), late - lin, err, fmt="o", ms=2.6, lw=0.8, color="0.25",
                    label="TESS eclipse times (parent), trend removed")
        tm = TC + xx * P
        Dm = -z_giant_km(tm, orb["K"], P, orb["tp"], orb["e"], orb["w"]) / C_KMS
        ax.plot(xx, res["rho"] * Dm, color="#8e44ad", lw=1.2, label=f"fit: {res['rho'] * res['S']:.0f} ± {res['rho_e'] * res['S']:.0f} s")
        ax.plot(xx, res["rho_parent"] * Dm, color="0.4", lw=1, ls="--", label="parent's 0.83 + 2.09 M$_\\odot$")
        ax.plot(xx, res["rho_ell"] * Dm, color="#2c7fb8", lw=1, ls=":",
                label=f"ellipsoidal {res['M1q'][1]:.1f} + {res['M2q'][1]:.1f} M$_\\odot$")
        ax.axhline(0, color="0.8", lw=0.6)
        ax.set_xlim(0, 1)
        ax.set_xlabel("Orbital phase (0 = giant behind companion)")
        ax.set_ylabel("Eclipse arrives late (s)")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0))
        ax.text(-0.2, 1.62, "d", transform=ax.transAxes, fontweight="bold", fontsize=9)
    return fig


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--figure", help="write the 4-panel diagnostic figure to this PNG path")
    args = ap.parse_args()
    out = run()
    if args.figure:
        fig = figure(out)
        fig.savefig(args.figure, dpi=200, bbox_inches="tight")
        print(f"\nfigure written to {args.figure}")
