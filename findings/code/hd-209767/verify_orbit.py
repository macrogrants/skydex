"""Verify HD 209767 (Gaia DR4 6827419827792618368) from the epoch data in results.json.

Run with Python 3.8 or later. The verifier needs no dependencies or network access and exits 0 only if every
check passes. Pass --canonical PATH to also require byte-level agreement with a separately distributed copy of
the physics record (the same JSON as results.json).

Checks: the astrometric single-star, Keplerian, catalogue-orbit and scan-angle fits on the Gaia DR4 transits;
the noise-floor model comparison and period profile; the Gaia epoch radial velocities on the astrometric orbit
(amplitude, orientation branch, independent RV-only orbit); the companion masses; the photocentre-to-velocity
orbit ratio a0/a1 and the light budget for a single or paired M-dwarf companion; the TD1 ultraviolet limit on a
white dwarf; and the observing ephemeris.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path


SOURCE_ID = "6827419827792618368"
CANONICAL_SHA256 = "089b4fc97fdd80c4dcc6cb55b5bb92b9f3667a28ae9ef80e3b6c659189b49bda"
AU_KM = 149_597_870.7
YEAR_DAYS = 365.25
J2010_JD = 2455197.5
J2017P5_JD = 2457936.875
T_REF = J2017P5_JD - J2010_JD  # Gaia DR4 reference epoch in days after J2010.0
F_RV_CONST = 1.0361e-7  # spectroscopic mass function: 1.0361e-7 (1-e^2)^1.5 K^3 [km/s] P [d] in Msun
PLANCK, LIGHT, BOLTZMANN = 6.62607015e-34, 2.99792458e8, 1.380649e-23
R_SUN_M, PARSEC_M, R_SUN_AU = 6.957e8, 3.0856775814913673e16, 0.00465047
TD1_LAMBDA_M, FUV_LAMBDA_M = 1565e-10, 1400e-10


def require(condition, label):
    if not condition:
        raise ValueError(label)


def check(label, calculated, expected, *, rel_tol=1e-8, abs_tol=1e-9):
    require(math.isclose(calculated, expected, rel_tol=rel_tol, abs_tol=abs_tol),
            f"{label}: calculated {calculated!r}, expected {expected!r}")


def json_bytes(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def verify_snapshot(results, canonical_path):
    serialized = json_bytes(results)
    require(hashlib.sha256(serialized).hexdigest() == CANONICAL_SHA256, "results.json differs from the published snapshot hash")
    if canonical_path is not None:
        other = json.loads(Path(canonical_path).read_text(encoding="utf-8"))
        require(serialized == json_bytes(other), f"results.json differs from {canonical_path}")
    names = []

    def walk(obj, key=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, k)
        elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
            names.append(key)
    walk(results)
    require(len(names) == len(set(names)), "numeric field names must be unique across the record")


# ----------------------------------------------------------------------------- linear algebra

def dot(left, right):
    require(len(left) == len(right), "Length mismatch")
    return math.fsum(a * b for a, b in zip(left, right))


def weighted_fit(design, observations, sigma):
    """Weighted least squares by modified Gram-Schmidt QR; design is a list of columns."""
    orthonormal, triangular, projected = [], [], []
    weighted = [y / s for y, s in zip(observations, sigma)]
    for column in design:
        basis = [c / s for c, s in zip(column, sigma)]
        factors = []
        for unit in orthonormal:
            projection = dot(basis, unit)
            factors.append(projection)
            basis = [x - projection * u for x, u in zip(basis, unit)]
        norm = math.sqrt(dot(basis, basis))
        require(norm > 1e-12, "Rank-deficient design")
        unit = [x / norm for x in basis]
        orthonormal.append(unit)
        triangular.append([*factors, norm])
        projected.append(dot(weighted, unit))
    coefficients = projected[:]
    for i in reversed(range(len(design))):
        tail = math.fsum(triangular[j][i] * coefficients[j] for j in range(i + 1, len(design)))
        coefficients[i] = (projected[i] - tail) / triangular[i][i]
    residuals = [y - dot(coefficients, list(row)) for y, row in zip(observations, zip(*design))]
    return coefficients, residuals


def rms(values):
    return math.sqrt(dot(values, values) / len(values))


def chi2(values, sigma):
    return math.fsum((value / error) ** 2 for value, error in zip(values, sigma))


def percentile(values, q):
    ordered = sorted(values)
    position = (len(ordered) - 1) * q / 100.0
    low = math.floor(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def percentiles(values):
    return [percentile(values, q) for q in (2.5, 16, 50, 84, 97.5)]


def check_list(label, calculated, expected, rel_tol=1e-9):
    require(len(calculated) == len(expected), f"{label}: length")
    for i, (a, b) in enumerate(zip(calculated, expected)):
        check(f"{label}[{i}]", a, b, rel_tol=rel_tol)


def std(values):
    m = math.fsum(values) / len(values)
    return math.sqrt(math.fsum((v - m) ** 2 for v in values) / len(values))


# ----------------------------------------------------------------------------- orbit model

def eccentric_anomaly(time, period, e, periastron):
    mean = math.remainder(math.tau * (time - periastron) / period, math.tau)
    low, high = mean - e, mean + e
    for _ in range(64):
        mid = (low + high) / 2.0
        if mid - e * math.sin(mid) < mean:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def true_anomaly(time, period, e, periastron):
    E = eccentric_anomaly(time, period, e, periastron)
    return 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))


def kepler_xy(times, period, e, periastron):
    anomalies = [eccentric_anomaly(t, period, e, periastron) for t in times]
    return [math.cos(E) - e for E in anomalies], [math.sqrt(1 - e * e) * math.sin(E) for E in anomalies]


def single_star_columns(times, angles, parallax_factor, order=1):
    s, c = [math.sin(a) for a in angles], [math.cos(a) for a in angles]
    dt = [(t - T_REF) / YEAR_DAYS for t in times]
    columns = [s, c, list(parallax_factor), [u * v for u, v in zip(s, dt)], [u * v for u, v in zip(c, dt)]]
    for power, factorial in ((2, 2), (3, 6))[: order - 1]:
        columns += [[u * v ** power / factorial for u, v in zip(s, dt)], [u * v ** power / factorial for u, v in zip(c, dt)]]
    return columns


def orbital_columns(times, angles, period, e, periastron):
    # Along-scan displacement = cos(scan) * north + sin(scan) * east; A, F carry north and B, G east.
    x, y = kepler_xy(times, period, e, periastron)
    s, c = [math.sin(a) for a in angles], [math.cos(a) for a in angles]
    return [[u * v for u, v in zip(c, x)], [u * v for u, v in zip(s, x)],
            [u * v for u, v in zip(c, y)], [u * v for u, v in zip(s, y)]]


def campbell(A, B, F, G):
    u = (A * A + B * B + F * F + G * G) / 2
    v = A * G - B * F
    axis = math.sqrt(u + math.sqrt(max(0.0, u * u - v * v)))
    plus, minus = math.atan2(B - F, A + G), math.atan2(-B - F, A - G)
    inc = 2 * math.atan2(math.sqrt(math.hypot(A - G, B + F)), math.sqrt(math.hypot(A + G, B - F)))
    omega, node = (plus + minus) / 2, (plus - minus) / 2
    if node < 0:
        omega, node = omega + math.pi, node + math.pi
    return axis, math.degrees(inc), math.degrees(omega) % 360, math.degrees(node) % 360


def thiele_innes(axis, inc_deg, omega_deg, node_deg):
    w, n, i = (math.radians(v) for v in (omega_deg, node_deg, inc_deg))
    cw, sw, cn, sn, ci = math.cos(w), math.sin(w), math.cos(n), math.sin(n), math.cos(i)
    return [axis * (cw * cn - sw * sn * ci), axis * (cw * sn + sw * cn * ci),
            axis * (-sw * cn - cw * sn * ci), axis * (-sw * sn + cw * cn * ci)]


def rv_shape(time, period, e, periastron, omega_deg):
    w = math.radians(omega_deg)
    return math.cos(true_anomaly(time, period, e, periastron) + w) + e * math.cos(w)


# ----------------------------------------------------------------------------- astrometry

def verify_astrometry(data):
    fit, orbit = data["astrometry_fit"], data["orbit"]
    t = fit["transits"]
    times, observed, errors = t["t_days"], t["w_al"], t["sigma_al"]
    angles, pfac = t["scan_angle_rad"], t["parallax_factor_al"]
    n = fit["n_transits"]
    require(n == 61 and all(len(column) == n for column in t.values()), "Transit count mismatch")
    require(fit["transits_ref_epoch_jd_tcb"] == J2010_JD, "Transit times must count from J2010.0")
    base = single_star_columns(times, angles, pfac)

    _, single = weighted_fit(base, observed, errors)
    q = fit["free_orbit_quoted_errors"]
    _, free = weighted_fit(base + orbital_columns(times, angles, q["q_period_days"], q["q_eccentricity"],
                                                  q["q_periastron_jd_tcb"] - J2010_JD), observed, errors)
    cat = orbit["catalogue"]
    ti = thiele_innes(cat["catalogue_a0_mas"], cat["catalogue_inclination_deg"], cat["catalogue_omega_deg"], cat["catalogue_node_deg"])
    signal = orbital_columns(times, angles, cat["catalogue_period_days"], cat["catalogue_eccentricity"],
                             cat["catalogue_t_peri_jd_tcb"] - J2010_JD)
    shifted = [w - dot(ti, list(row)) for w, row in zip(observed, zip(*signal))]
    _, fixed = weighted_fit(base, shifted, errors)
    check("single-star RMS", rms(single), fit["rms_single_star_mas"])
    check("free-orbit RMS", rms(free), fit["rms_orbit_mas"])
    check("RMS collapse", rms(single) / rms(free), fit["collapse_factor"])
    check("single-star chi2/dof", chi2(single, errors) / (n - 5), fit["chi2_dof_single_star"])
    check("free-orbit chi2", chi2(free, errors), q["q_chi2"])
    check("free-orbit chi2/dof", chi2(free, errors) / (n - 12), fit["chi2_dof_free_orbit"])
    check("catalogue-orbit RMS", rms(fixed), fit["rms_catalogue_orbit_fixed_mas"])
    check("catalogue-orbit chi2/dof", chi2(fixed, errors) / (n - 5), fit["chi2_dof_catalogue_orbit_fixed"])
    require(fit["chi2_dof_orbit"] == fit["chi2_dof_catalogue_orbit_fixed"], "chi2_dof_orbit is the catalogue-orbit fit")

    floor = fit["fitted_noise_floor_mas"]
    sigma = [math.hypot(e, floor) for e in errors]
    f = fit["free_orbit"]
    period, e, peri = f["fit_period_days"], f["fit_eccentricity"], f["fit_periastron_jd_tcb"] - J2010_JD
    orbit_cols = orbital_columns(times, angles, period, e, peri)
    coefficients, kepler = weighted_fit(base + orbit_cols, observed, sigma)
    mc = fit["model_comparison_with_noise_floor"]
    bics = {}
    for name, order, k in (("five_param", 1, 5), ("acceleration_7", 2, 7), ("jerk_9", 3, 9)):
        _, resid = weighted_fit(single_star_columns(times, angles, pfac, order), observed, sigma)
        check(f"{name} chi2", chi2(resid, sigma), mc[f"chi2_{name}"])
        bics[name] = chi2(resid, sigma) + k * math.log(n)
        check(f"{name} BIC", bics[name], mc[f"bic_{name}"])
    kep_chi2 = chi2(kepler, sigma)
    check("Keplerian chi2", kep_chi2, mc["chi2_keplerian_12"], rel_tol=1e-7)
    check("Keplerian chi2/dof = 1 at the noise floor", kep_chi2 / (n - 12), 1.0, rel_tol=1e-6)
    kep_bic = kep_chi2 + 12 * math.log(n)
    check("delta BIC (acceleration)", bics["acceleration_7"] - kep_bic, mc["delta_bic_acceleration_minus_keplerian"])
    check("delta BIC (jerk)", bics["jerk_9"] - kep_bic, mc["delta_bic_jerk_minus_keplerian"])
    require(min(bics["acceleration_7"], bics["jerk_9"]) - kep_bic > 10000, "Acceleration/jerk models are not excluded")
    for label, value, key in (("parallax", coefficients[2], "fit_parallax_mas"), ("pmra", coefficients[3], "fit_pmra_masyr"),
                              ("pmdec", coefficients[4], "fit_pmdec_masyr")):
        check(f"refit {label}", value, f[key], rel_tol=1e-7)
    A, B, F, G = coefficients[5:9]
    for key, value in zip("ABFG", (A, B, F, G)):
        check(f"Thiele-Innes {key}", value, orbit["thiele_innes_mas"][key], rel_tol=1e-7)
    axis, inc, omega_ast, node_ast = campbell(A, B, F, G)
    check("a0", axis, orbit["a0_mas"], rel_tol=1e-7)
    check("inclination", inc, orbit["inclination_deg"], rel_tol=1e-7)
    check("astrometric omega", omega_ast, orbit["omega_astrometric_branch_deg"], rel_tol=1e-6)
    check("RV-branch omega", (omega_ast + 180) % 360, orbit["omega_deg"], rel_tol=1e-6)
    check("RV-branch node", (node_ast + 180) % 360, orbit["pos_ascending_node_deg"], rel_tol=1e-6)
    check("period", period, orbit["period_days"], rel_tol=1e-12)
    check("periastron (J2017.5)", f["fit_periastron_jd_tcb"] - J2017P5_JD, orbit["t_peri_tcb_days"], rel_tol=1e-9)
    for key, err_key, cat_key, cat_err in (("period_days", "period_error_days", "catalogue_period_days", "catalogue_period_error_days"),
                                           ("eccentricity", "eccentricity_error", "catalogue_eccentricity", "catalogue_eccentricity_error"),
                                           ("a0_mas", "a0_error_mas", "catalogue_a0_mas", "catalogue_a0_error_mas"),
                                           ("inclination_deg", "inclination_error_deg", "catalogue_inclination_deg", "catalogue_inclination_error_deg")):
        require(abs(orbit[key] - cat[cat_key]) < 2 * math.hypot(orbit[err_key], cat[cat_err]),
                f"refit {key} disagrees with the Gaia DR4 catalogue")

    # scan-angle harmonics 2..5
    harm = []
    for k in range(2, 6):
        harm += [[math.sin(k * a) for a in angles], [math.cos(k * a) for a in angles]]
    sc = fit["scan_angle_check"]
    _, rh = weighted_fit(base + harm, observed, sigma)
    _, roh = weighted_fit(base + orbit_cols + harm, observed, sigma)
    check("scan harmonics only RMS", rms(rh), sc["scan_harmonics_only_rms_mas"])
    check("scan harmonics only chi2", chi2(rh, sigma), sc["scan_harmonics_only_chi2"])
    check("orbit + harmonics chi2", chi2(roh, sigma), sc["orbit_plus_scan_harmonics_chi2"], rel_tol=1e-7)
    check("harmonics delta BIC", kep_chi2 - chi2(roh, sigma) - 8 * math.log(n), sc["scan_harmonics_delta_bic_on_orbit"], rel_tol=1e-6)
    require(sc["scan_harmonics_delta_bic_on_orbit"] < 0, "Scan-angle harmonics are favoured on top of the orbit")

    # period profile
    prof = orbit["period_profile"]
    chis = []
    for point in prof["profile_points"]:
        _, resid = weighted_fit(base + orbital_columns(times, angles, point["profile_period_days"], point["profile_eccentricity"],
                                                       point["profile_periastron_days_after_j2010"]), observed, sigma)
        check(f"profile chi2 at P = {point['profile_period_days']:.1f}", chi2(resid, sigma), point["profile_chi2"], rel_tol=1e-7)
        chis.append((point["profile_period_days"], point["profile_chi2"]))
    best = min(c for _, c in chis)
    alt = min((c - best, p) for p, c in chis if not 0.8 * period <= p <= 1.25 * period)
    check("best alternative period", alt[1], prof["best_alternative_period_days"])
    check("its delta chi2", alt[0], prof["best_alternative_delta_chi2"], rel_tol=1e-7)
    within4 = [p for p, c in chis if c - best <= 4]
    require([min(within4), max(within4)] == prof["periods_within_delta_chi2_4_days"], "delta chi2 <= 4 period range")
    require(alt[0] > 1000, "An alternative period is not excluded")

    cov = orbit["periastron_coverage"]
    span = max(times) - min(times)
    phases = sorted(((time - peri) / period) % 1.0 for time in times)
    gaps = [b - a for a, b in zip(phases, phases[1:] + [phases[0] + 1.0])]
    near = [min(p, 1 - p) * period for p in phases]
    check("span", span, cov["astrometry_span_days"])
    check("cycles covered", span / period, cov["astrometry_span_cycles"])
    check("largest phase gap", max(gaps), cov["largest_astrometry_phase_gap"])
    require(sum(x <= 60 for x in near) == cov["transits_within_60d_of_periastron"], "transits within 60 d of periastron")
    require(sum(x <= 200 for x in near) == cov["transits_within_200d_of_periastron"], "transits within 200 d of periastron")
    print(f"Astrometry ({n} transits): RMS {rms(single):.3f} -> {rms(free):.4f} mas ({rms(single) / rms(free):.0f}x); "
          f"noise floor {floor * 1000:.1f} uas; delta BIC {bics['acceleration_7'] - kep_bic:,.0f} (acceleration), "
          f"{bics['jerk_9'] - kep_bic:,.0f} (jerk)")
    print(f"Orbit: P = {period:.1f} d, e = {e:.4f}, a0 = {axis:.3f} mas, i = {inc:.2f} deg; "
          f"best other period {alt[1]:.0f} d loses by delta chi2 = {alt[0]:,.0f}")
    return dict(period=period, e=e, peri=peri, axis=axis, inc=inc, A=A, B=B, F=F, G=G)


# ----------------------------------------------------------------------------- radial velocities

def verify_rv(data, geo):
    rv, orbit = data["rv_validation"], data["orbit"]
    ep = rv["epochs"]
    rows = [(t, v, s) for t, v, s, ok in zip(ep["obs_time_rv"], ep["radial_velocity"], ep["radial_velocity_error"], ep["rv_validity_flag"])
            if ok and v is not None and s is not None and s > 0]
    require(len(ep["obs_time_rv"]) == rv["n_archive_epochs"] and len(rows) == rv["n_valid_epochs"] == rv["n_used_epochs"] == 34,
            "RV epoch count mismatch")
    require(rv["rv_ref_epoch_jd_tcb"] == J2010_JD and all(1000 < r[0] < 4000 for r in rows), "RV times must count from J2010.0")
    times, vel, err = [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows]
    P, e, peri = geo["period"], geo["e"], geo["peri"]
    omega = orbit["omega_deg"]
    shape = [rv_shape(t, P, e, peri, omega) for t in times]
    (gamma, k1), resid = weighted_fit([[1.0] * len(times), shape], vel, err)
    check("K1", k1, rv["K1_rv_kms"], rel_tol=1e-7)
    check("gamma", gamma, rv["gamma_kms"], rel_tol=1e-7)
    check("RV chi2 (adopted branch)", chi2(resid, err), rv["chi2_rv_adopted_branch"], rel_tol=1e-7)
    require(k1 > 0, "K1 must be positive on the adopted branch")
    w = [1 / s ** 2 for s in err]
    flipped = [rv_shape(t, P, e, peri, omega + 180) for t in times]
    g_flip = math.fsum(wi * (v - k1 * z) for wi, v, z in zip(w, vel, flipped)) / math.fsum(w)
    chi2_flip = math.fsum(wi * (v - g_flip - k1 * z) ** 2 for wi, v, z in zip(w, vel, flipped))
    check("RV chi2 (flipped branch)", chi2_flip, rv["chi2_rv_flipped_branch"], rel_tol=1e-7)
    g_const = math.fsum(wi * v for wi, v in zip(w, vel)) / math.fsum(w)
    check("RV chi2 (constant)", math.fsum(wi * (v - g_const) ** 2 for wi, v in zip(w, vel)), rv["chi2_rv_constant"])
    check("RV RMS (orbit)", rms(resid), rv["rms_rv_orbit_kms"], rel_tol=1e-7)
    require(chi2_flip - chi2(resid, err) > 1000, "The RV data do not fix the orbit's orientation")
    rk = rv["rv_only_keplerian"]
    rk_resid = [v - (rk["rvk_gamma_kms"] + rk["rvk_K1_kms"] * rv_shape(t, rk["rvk_period_days"], rk["rvk_eccentricity"],
                                                                       rk["rvk_t_peri_jd_tcb"] - J2010_JD, rk["rvk_omega_deg"]))
                for t, v in zip(times, vel)]
    check("RV-only Keplerian chi2", chi2(rk_resid, err), rk["rvk_chi2"], rel_tol=1e-6)
    require(abs(rk["rvk_period_days"] - P) < 3 * rk["rvk_period_error_days"], "RV-only period disagrees with astrometry")
    require(abs(rk["rvk_eccentricity"] - e) < 3 * rk["rvk_eccentricity_error"], "RV-only eccentricity disagrees with astrometry")
    require(abs((rk["rvk_omega_deg"] - omega + 180) % 360 - 180) < 3 * rk["rvk_omega_error_deg"], "RV-only omega disagrees")
    print(f"Gaia RVs ({len(rows)} valid): K1 = {k1:.3f} km/s, gamma = {gamma:.2f} km/s, RMS {rv['rms_rv_constant_kms']:.2f} -> "
          f"{rms(resid):.3f} km/s; flipped orientation costs delta chi2 = {chi2_flip - chi2(resid, err):,.0f}")
    print(f"RV-only orbit: P = {rk['rvk_period_days']:.0f} +- {rk['rvk_period_error_days']:.0f} d, e = {rk['rvk_eccentricity']:.3f}, "
          f"omega = {rk['rvk_omega_deg']:.1f} deg")
    return dict(k1=k1, gamma=gamma)


# ----------------------------------------------------------------------------- masses and light

def m2_dark(a0_mas, parallax_mas, period_days, m1):
    f = (a0_mas / parallax_mas) ** 3 / (period_days / YEAR_DAYS) ** 2
    m2 = max(f, 0.1)
    for _ in range(200):
        m2 = (f * (m1 + m2) ** 2) ** (1 / 3)
    return m2, f


def m2_from_rv(f_rv, sin_i, m1):
    m2 = max(f_rv, 0.05)
    for _ in range(300):
        m2 = ((f_rv * (m1 + m2) ** 2) / sin_i ** 3) ** (1 / 3)
    return m2


def a1_au_from_k(k, period, e, inc_deg):
    return k * period * 86400 * math.sqrt(1 - e * e) / (2 * math.pi) / AU_KM / math.sin(math.radians(inc_deg))


def verify_masses_and_light(data, geo, rvr):
    ml, pdl, co, o = data["mass_and_light"], data["photocenter_dilution"], data["coords"], data["orbit"]
    plx = co["parallax_corrected_mas"]
    check("corrected parallax", co["parallax_mas"] - co["tentative_zero_point_mas"], plx, rel_tol=1e-12)
    P, e, inc, a0, k1 = geo["period"], geo["e"], geo["inc"], geo["axis"], rvr["k1"]
    m1 = ml["m1_msun"]
    m2d, f_ast = m2_dark(a0, plx, P, m1)
    check("astrometric mass function", f_ast, ml["f_ast_msun"], rel_tol=1e-7)
    check("dark companion mass", m2d, ml["m2_dark_msun"], rel_tol=1e-7)
    check("dark mass (raw parallax)", m2_dark(a0, co["parallax_mas"], P, m1)[0], ml["m2_dark_raw_parallax_msun"], rel_tol=1e-7)
    cat = o["catalogue"]
    check("dark mass (catalogue orbit)", m2_dark(cat["catalogue_a0_mas"], plx, cat["catalogue_period_days"], m1)[0],
          ml["m2_catalogue_orbit_dark_msun"])
    f_rv = F_RV_CONST * (1 - e * e) ** 1.5 * k1 ** 3 * P
    check("spectroscopic mass function", f_rv, ml["f_rv_msun"], rel_tol=1e-7)
    sin_i = math.sin(math.radians(inc))
    m2r = m2_from_rv(f_rv, sin_i, m1)
    check("RV companion mass", m2r, ml["m2_rv_msun"], rel_tol=1e-7)
    require(0.45 < m2r < 0.65 and 0.45 < m2d < 0.65, "Companion mass outside the white-dwarf range tested here")

    # Monte Carlo draws: bootstrap orbits x parallax x M1 x K1
    bd, md = o["bootstrap"]["draws"], ml["mc_draws"]
    draws = list(zip(bd["boot_period_days"], bd["boot_a0_mas"], bd["boot_e"], bd["boot_inclination_deg"],
                     md["mc_parallax_mas"], md["mc_m1_msun"], md["mc_k1_kms"]))
    require(len(draws) == o["bootstrap"]["n_draws"], "Draw count mismatch")
    m2d_draws = [m2_dark(aa, pl, pp, mm)[0] for pp, aa, ee, ii, pl, mm, kk in draws]
    m2r_draws = [m2_from_rv(F_RV_CONST * (1 - ee * ee) ** 1.5 * kk ** 3 * pp, math.sin(math.radians(ii)), mm)
                 for pp, aa, ee, ii, pl, mm, kk in draws]
    ratio_draws = [aa / (a1_au_from_k(kk, pp, ee, ii) * pl) for pp, aa, ee, ii, pl, mm, kk in draws]
    check_list("dark mass percentiles", percentiles(m2d_draws), ml["m2_dark_pct_2p5_16_50_84_97p5"], rel_tol=1e-8)
    check_list("RV mass percentiles", percentiles(m2r_draws), ml["m2_rv_pct_2p5_16_50_84_97p5"], rel_tol=1e-8)
    check_list("a0/a1 percentiles", percentiles(ratio_draws), pdl["a0_over_a1_mc_pct_2p5_16_50_84_97p5"], rel_tol=1e-8)

    # photocentre vs velocity orbit
    a1 = a1_au_from_k(k1, P, e, inc)
    check("a1 (AU)", a1, pdl["a1_au"], rel_tol=1e-7)
    ratio = a0 / (a1 * plx)
    check("a0/a1 (corrected parallax)", ratio, pdl["a0_over_a1"], rel_tol=1e-7)
    check("a0/a1 (raw parallax)", a0 / (a1 * co["parallax_mas"]), pdl["a0_over_a1_raw"], rel_tol=1e-7)
    t = pdl["ratio_error_terms"]
    check("a0/a1 error (RV only)", ratio * data["rv_validation"]["K1_rv_err_kms"] / k1, pdl["a0_over_a1_err_rv_only"], rel_tol=1e-6)
    err = ratio * math.sqrt(sum(v * v for v in t.values()))
    check("a0/a1 total error", err, pdl["a0_over_a1_err_total"], rel_tol=1e-6)
    b = m2r / (m1 + m2r)
    check("mass fraction B", b, pdl["mass_fraction_b"], rel_tol=1e-7)
    abs_g, abs_ks = data["photometry"]["abs_g"], data["photometry"]["abs_ks"]
    dm = 5 * math.log10(1000 / plx / 10)
    check("absolute G", data["photometry"]["phot_g_mean_mag"] - dm, abs_g, rel_tol=1e-12)
    check("absolute Ks", data["photometry"]["external_sed"]["twomass_ks"] - dm, abs_ks, rel_tol=1e-12)
    sd, pr = pdl["single_dwarf"], pdl["equal_pair"]
    bg = 10 ** (-0.4 * (sd["single_abs_g"] - abs_g))
    check("single dwarf G fraction", bg, sd["single_g_fraction"])
    check("single dwarf Ks fraction", 10 ** (-0.4 * (sd["single_abs_ks"] - abs_ks)), sd["single_ks_fraction"])
    check("single dwarf predicted a0/a1", 1 - bg / b, sd["single_predicted_ratio"], rel_tol=1e-7)
    check("single dwarf tension", (ratio - (1 - bg / b)) / err, sd["single_tension_sigma_total"], rel_tol=1e-5)
    pg = 2 * 10 ** (-0.4 * (pr["pair_abs_g_each"] - abs_g))
    pk = 2 * 10 ** (-0.4 * (pr["pair_abs_ks_each"] - abs_ks))
    check("pair G fraction", pg, pr["pair_g_fraction"])
    check("pair predicted a0/a1", 1 - pg / b, pr["pair_predicted_ratio"], rel_tol=1e-7)
    check("pair tension", (ratio - (1 - pg / b)) / err, pr["pair_tension_sigma_total"], rel_tol=1e-5)
    check("pair delta Ks", -2.5 * math.log10(pk / (1 - pk)), pr["pair_delta_ks_mag"], rel_tol=1e-6)
    check("pair mass each", m2r / 2, pr["pair_mass_each_msun"], rel_tol=1e-7)
    check("companion light upper limit", max(0.0, b * (1 - (ratio - 2 * err))), pdl["companion_g_light_fraction_2sigma_upper"], rel_tol=1e-5)
    require((ratio - (1 - bg / b)) / err > 3, "A single main-sequence companion is not disfavoured at 3 sigma")
    require((ratio - (1 - pg / b)) / err < 3, "Pair alternative unexpectedly excluded; the text would need revising")
    print(f"Masses: M2 = {m2r:.3f} Msun (RV, light-independent), {m2d:.3f} Msun (dark photocentre); M1 = {m1:.3f} Msun")
    print(f"a0/a1 = {ratio:.4f} +- {err:.4f} ({a0 / (a1 * co['parallax_mas']):.4f} raw parallax); single {sd['single_spectral_type']} "
          f"predicts {1 - bg / b:.4f} ({(ratio - (1 - bg / b)) / err:.1f} sigma), equal pair {1 - pg / b:.4f} "
          f"({(ratio - (1 - pg / b)) / err:.1f} sigma)")
    return dict(m2d=m2d, m1=m1)


def blackbody_flambda_cgs(teff, lam_m, radius_rsun, dist_pc):
    b = 2 * PLANCK * LIGHT ** 2 / lam_m ** 5 / math.expm1(PLANCK * LIGHT / (lam_m * BOLTZMANN * teff))
    return math.pi * b * (radius_rsun * R_SUN_M / (dist_pc * PARSEC_M)) ** 2 * 1e7 * 1e-4 * 1e-10


def verify_uv_and_geometry(data, masses):
    uv, co = data["mass_and_light"]["white_dwarf_uv_limit"], data["coords"]
    dist = co["distance_corrected_pc"]
    check("corrected distance", 1000 / co["parallax_corrected_mas"], dist, rel_tol=1e-12)
    mu = masses["m2d"] / 1.44
    r_wd = 0.0112 * math.sqrt(mu ** (-2 / 3) - mu ** (2 / 3))
    check("white-dwarf radius", r_wd, uv["wd_radius_rsun"], rel_tol=1e-7)
    limit = max(uv["td1_f1565_cgs"], 0.0) + 2 * uv["td1_f1565_err_cgs"]
    check("TD1 2-sigma limit", limit, uv["td1_f1565_2sigma_upper_cgs"])
    low, high = 3000.0, 200000.0
    for _ in range(100):
        mid = (low + high) / 2
        if blackbody_flambda_cgs(mid, TD1_LAMBDA_M, r_wd, dist) < limit:
            low = mid
        else:
            high = mid
    check("white-dwarf temperature limit", (low + high) / 2, uv["wd_teff_upper_limit_k"], rel_tol=1e-6)
    for tk in (10000, 15000, 20000):
        check(f"FUV contrast at {tk} K", blackbody_flambda_cgs(tk, FUV_LAMBDA_M, r_wd, dist)
              / blackbody_flambda_cgs(uv["fuv_primary_teff_k"], FUV_LAMBDA_M, uv["fuv_primary_radius_rsun"], dist),
              uv[f"fuv1400_wd_{tk // 1000}kk_over_primary_blackbody"], rel_tol=1e-6)
    o, x = data["orbit"], data["xray_radio_tess"]
    a_rel = o["a0_mas"] * (masses["m1"] + masses["m2d"]) / masses["m2d"]
    check("relative semimajor axis", a_rel, o["relative_orbit_a_mas"], rel_tol=1e-7)
    check("eclipse threshold", (uv["fuv_primary_radius_rsun"] + r_wd) * R_SUN_AU / (a_rel / co["parallax_corrected_mas"]),
          x["eclipse_cos_i_max"], rel_tol=1e-6)
    require(abs(math.cos(math.radians(o["inclination_deg"]))) > 100 * x["eclipse_cos_i_max"], "Eclipses would be possible")
    print(f"UV: TD1 1565 A limit {limit:.1e} cgs -> blackbody white dwarf ({r_wd:.4f} Rsun) cooler than {(low + high) / 2:,.0f} K")


def verify_ephemeris(data, geo, rvr, masses):
    o, eph = data["orbit"], data["observing_ephemeris"]
    P, e, peri, omega = geo["period"], geo["e"], geo["peri"], o["omega_deg"]
    k1, gamma = rvr["k1"], rvr["gamma"]
    as_of = eph["ephemeris_as_of_jd"] - J2010_JD
    nxt = eph["next_periastron_jd_tcb"] - J2010_JD
    require(as_of < nxt <= as_of + P and abs(((nxt - peri) / P) - round((nxt - peri) / P)) < 1e-9, "Next periastron")
    quads = data["quadratures"]
    require(len(quads) == 4 and all(q["jd_tcb"] - J2010_JD > as_of for q in quads), "RV extremes")
    for q in quads:
        t = q["jd_tcb"] - J2010_JD
        nu = true_anomaly(t, P, e, peri)
        sign = 1 if q["kind"] == "RV maximum" else -1
        require(abs(math.cos(nu + math.radians(omega)) - sign) < 1e-9, f"{q['kind']} is not an RV extreme")
        check(f"RV at {q['utc_date']}", gamma + k1 * rv_shape(t, P, e, peri, omega), q["rv_gaia_zero_point_kms"], rel_tol=1e-7)
    scale = -(masses["m1"] + masses["m2d"]) / masses["m2d"]

    def separation(t):
        (x,), (y,) = kepler_xy([t], P, e, peri)
        east, north = scale * (geo["B"] * x + geo["G"] * y), scale * (geo["A"] * x + geo["F"] * y)
        return math.hypot(east, north), math.degrees(math.atan2(east, north)) % 360
    for row in eph["followup_predictions"]:
        t = row["followup_jd_tcb"] - J2010_JD
        check("follow-up epoch", t, (row["followup_jyear"] - 2010.0) * YEAR_DAYS, rel_tol=1e-12)
        check(f"RV at {row['followup_jyear']}", gamma + k1 * rv_shape(t, P, e, peri, omega), row["rv_predicted_kms"], rel_tol=1e-7)
        s, pa = separation(t)
        check(f"separation at {row['followup_jyear']}", s, row["separation_mas"], rel_tol=1e-7)
        check(f"position angle at {row['followup_jyear']}", pa, row["position_angle_deg"], rel_tol=1e-7)
    for key, sign in (("max", 1), ("min", -1)):
        t = eph[f"{key}_separation_jd_tcb"] - J2010_JD
        s, _ = separation(t)
        check(f"{key} separation", s, eph[f"{key}_separation_mas"], rel_tol=1e-7)
        require(sign * (s - separation(t + 5)[0]) > 0 and sign * (s - separation(t - 5)[0]) > 0, f"{key} separation is not an extremum")
    print(f"Ephemeris: next periastron {eph['next_periastron_utc']}; {quads[0]['kind']} {quads[0]['utc_date']} at "
          f"{quads[0]['rv_gaia_zero_point_kms']:+.1f} km/s (Gaia zero point); separation {eph['min_separation_mas']:.0f}-"
          f"{eph['max_separation_mas']:.0f} mas, widest {eph['max_separation_utc']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--canonical", type=Path, help="separately distributed copy of the physics record to compare")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    results = json.loads((here / "results.json").read_text(encoding="utf-8"))
    require(results["source_id"] == SOURCE_ID and results["schema_version"] == 1, "Wrong Gaia source or results schema")
    verify_snapshot(results, args.canonical)
    geo = verify_astrometry(results)
    rvr = verify_rv(results, geo)
    masses = verify_masses_and_light(results, geo, rvr)
    verify_uv_and_geometry(results, masses)
    verify_ephemeris(results, geo, rvr, masses)
    print("All checks passed" + (f"; results.json is byte-identical to {args.canonical.name}." if args.canonical else "."))


if __name__ == "__main__":
    main()
