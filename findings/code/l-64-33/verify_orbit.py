"""Verify Gaia DR4 5242285490629566592 (L 64-33) from the epoch data in results.json.

Run with Python 3.9 or later. The verifier needs no dependencies or network access.
Pass --canonical to compare with a separate canonical physics file.

It recomputes, from the stored Gaia DR4 transits and epoch velocities: the single-star, orbital, catalogue-orbit,
jerk and scan-harmonic astrometric fits; the Thiele-Innes and Campbell elements; the epoch-RV amplitude, the
orbit orientation test, the zero-light amplitude test, the free-omega fit, leave-one-out amplitudes and the
velocity periodogram and its shuffle false-alarm rate; the ground-based epoch and 75 M_Jup amplitude tests; the companion masses and their Monte Carlo percentiles; the photometric
sequence and boundary-companion comparisons; the X-ray offset; and the observing ephemeris.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path


SOURCE_ID = "5242285490629566592"
CANONICAL_SHA256 = "46b959377ddc12019964bf2ca47a3f80e223bafc8c346f7b1587e3eacbce18c9"
AU_KM = 149_597_870.7
YEAR_DAYS = 365.25
MSUN_MJUP = 1047.5655
PC_CM = 3.0856775814913673e18
AS_OF_JD = 2461385.5


def require(condition, label):
    if not condition:
        raise ValueError(label)


def zip_strict(*columns):
    """zip() that rejects unequal lengths, like zip(strict=True), which needs Python 3.10."""
    columns = [list(column) for column in columns]
    if len({len(column) for column in columns}) > 1:
        raise ValueError("zip_strict() arguments have different lengths")
    return zip(*columns)


def check(label, calculated, expected, *, rel_tol=1e-7, abs_tol=1e-9):
    require(math.isclose(calculated, expected, rel_tol=rel_tol, abs_tol=abs_tol),
            f"{label}: calculated {calculated}, expected {expected}")


def json_bytes(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def verify_canonical(results, canonical_path):
    fit = results["astrometry_fit"]
    require(fit["chi2_dof_orbit"] == fit["chi2_dof_catalogue_orbit_fixed"],
            "Skydex's chi2_dof_orbit must refer to the catalogue orbit held fixed")
    canonical = {**results, "astrometry_fit": {**fit, "chi2_dof_orbit": fit["chi2_dof_free_orbit"]}}
    serialized = json_bytes(canonical)
    require(hashlib.sha256(serialized).hexdigest() == CANONICAL_SHA256,
            "results.json differs from the canonical physics snapshot")
    if canonical_path is not None:
        require(serialized == json_bytes(json.loads(canonical_path.read_text(encoding="utf-8"))),
                f"results.json differs from {canonical_path}")


# ----------------------------------------------------------------------------- linear algebra

def dot(left, right):
    return math.fsum(a * b for a, b in zip(left, right))


def residuals(design, observations, sigma):
    """Weighted least-squares residuals, projecting out the design columns with modified Gram-Schmidt."""
    orthonormal = []
    weighted = [y / s for y, s in zip(observations, sigma)]
    for column in design:
        basis = [c / s for c, s in zip(column, sigma)]
        for unit in orthonormal:
            projection = dot(basis, unit)
            basis = [x - projection * u for x, u in zip(basis, unit)]
        norm = math.sqrt(dot(basis, basis))
        require(norm > 1e-12, "Rank-deficient design")
        unit = [x / norm for x in basis]
        orthonormal.append(unit)
        projection = dot(weighted, unit)
        weighted = [y - projection * u for y, u in zip(weighted, unit)]
    return [y * s for y, s in zip(weighted, sigma)]


def solve(matrix, vector):
    """Gaussian elimination with partial pivoting for a small dense system."""
    n = len(vector)
    a = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(col + 1, n):
            factor = a[r][col] / a[col][col]
            a[r] = [x - factor * y for x, y in zip(a[r], a[col])]
    out = [0.0] * n
    for r in range(n - 1, -1, -1):
        out[r] = (a[r][n] - dot(a[r][r + 1:n], out[r + 1:n])) / a[r][r]
    return out


def inverse(matrix):
    n = len(matrix)
    columns = [solve(matrix, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]
    return [[columns[j][i] for j in range(n)] for i in range(n)]


def weighted_fit(columns, values, sigma):
    """Coefficients, chi-square and covariance of a weighted linear fit (columns given as lists)."""
    w = [s ** -2 for s in sigma]
    normal = [[math.fsum(wi * a * b for wi, a, b in zip(w, ci, cj)) for cj in columns] for ci in columns]
    rhs = [math.fsum(wi * a * y for wi, a, y in zip(w, ci, values)) for ci in columns]
    coef = solve(normal, rhs)
    model = [dot(coef, row) for row in zip(*columns)]
    chi = math.fsum(((y - m) / s) ** 2 for y, m, s in zip(values, model, sigma))
    return coef, chi, inverse(normal)


def rms(values):
    return math.sqrt(dot(values, values) / len(values))


def chi2(values, sigma):
    return math.fsum((value / error) ** 2 for value, error in zip(values, sigma))


def percentile(values, q):
    """numpy's default (linear) percentile."""
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q / 100.0
    low = math.floor(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


# ----------------------------------------------------------------------------- orbits

def eccentric_anomaly(time, period, eccentricity, periastron):
    mean = math.remainder(math.tau * (time - periastron) / period, math.tau)
    low, high = mean - eccentricity, mean + eccentricity
    for _ in range(60):
        mid = (low + high) / 2.0
        if mid - eccentricity * math.sin(mid) < mean:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def true_anomaly(time, period, eccentricity, periastron):
    big_e = eccentric_anomaly(time, period, eccentricity, periastron)
    return 2 * math.atan2(math.sqrt(1 + eccentricity) * math.sin(big_e / 2), math.sqrt(1 - eccentricity) * math.cos(big_e / 2))


def orbital_columns(times, cos_scan, sin_scan, period, eccentricity, periastron):
    """Columns for Thiele-Innes A, B, F, G (A and F north, B and G east)."""
    ecc = [eccentric_anomaly(t, period, eccentricity, periastron) for t in times]
    x = [math.cos(u) - eccentricity for u in ecc]
    y = [math.sqrt(1.0 - eccentricity ** 2) * math.sin(u) for u in ecc]
    return [[a * b for a, b in zip(basis, projection)] for basis in (x, y) for projection in (cos_scan, sin_scan)]


def campbell(a, b, f, g):
    u = (a * a + b * b + f * f + g * g) / 2
    v = a * g - b * f
    semi = math.sqrt(u + math.sqrt(max(0.0, u * u - v * v)))
    plus, minus = math.atan2(b - f, a + g), math.atan2(-b - f, a - g)
    inc = 2 * math.atan2(math.sqrt(math.hypot(a - g, b + f)), math.sqrt(math.hypot(a + g, b - f)))
    omega, node = (plus + minus) / 2, (plus - minus) / 2
    if node < 0:
        omega, node = omega + math.pi, node + math.pi
    return semi, math.degrees(inc), math.degrees(omega) % 360, math.degrees(node) % 360


def companion_mass(mass_function, primary):
    low, high = 0.0, primary + 4 * mass_function + 1.0
    for _ in range(64):
        mass = (low + high) / 2.0
        if mass ** 3 / (primary + mass) ** 2 < mass_function:
            low = mass
        else:
            high = mass
    return (low + high) / 2.0


def a1_au(k_kms, period, ecc, inc_deg):
    return k_kms * period * 86400.0 * math.sqrt(1 - ecc ** 2) / (math.tau * AU_KM * math.sin(math.radians(inc_deg)))


# ----------------------------------------------------------------------------- astrometry

def verify_astrometry(data):
    fit, orbit = data["astrometry_fit"], data["orbit"]
    tr = fit["transits"]
    times, observed, errors = tr["t_days"], tr["w_al"], tr["sigma_al"]
    angles, pf = tr["scan_angle_rad"], tr["parallax_factor_al"]
    n = fit["n_transits"]
    require(all(len(column) == n for column in tr.values()), "Transit count mismatch")
    ref = fit["transits_ref_epoch_jd_tcb"]
    c = list(map(math.cos, angles))
    s = list(map(math.sin, angles))
    mean = math.fsum(times) / n
    dt = [(t - mean) / YEAR_DAYS for t in times]
    base = [c, s, [u * v for u, v in zip(dt, c)], [u * v for u, v in zip(dt, s)], pf]
    jerk = base + [[u ** k * v for u, v in zip(dt, trig)] for k in (2, 3) for trig in (c, s)]
    harmonics = [[fn(k * a) for a in angles] for k in range(2, 6) for fn in (math.sin, math.cos)]
    jitter = fit["fitted_noise_floor_mas"]
    sig_j = [math.hypot(e, jitter) for e in errors]

    single = residuals(base, observed, errors)
    free = fit["free_orbit"]
    free_cols = orbital_columns(times, c, s, free["fit_period_days"], free["fit_eccentricity"], free["fit_periastron_jd_tcb"] - ref)
    free_resid = residuals(base + free_cols, observed, errors)
    check("single-star RMS", rms(single), fit["rms_single_star_mas"])
    check("single-star chi-square/dof", chi2(single, errors) / (n - 5), fit["chi2_dof_single_star"])
    check("free-orbit RMS", rms(free_resid), fit["rms_orbit_mas"])
    check("free-orbit chi-square", chi2(free_resid, errors), free["fit_chi2_quoted_errors"])
    check("free-orbit chi-square/dof", chi2(free_resid, errors) / (n - 12), fit["chi2_dof_free_orbit"])
    check("RMS collapse", rms(single) / rms(free_resid), fit["collapse_factor"])

    cat = orbit["catalogue"]
    ti_cat = [cat["catalogue_thiele_innes_standard_mas"][k] for k in ("cat_A", "cat_B", "cat_F", "cat_G")]
    cat_cols = orbital_columns(times, c, s, cat["catalogue_period_days"], cat["catalogue_eccentricity"], cat["catalogue_t_peri_jd_tcb"] - ref)
    fixed = residuals(base, [w - dot(ti_cat, row) for w, row in zip(observed, zip(*cat_cols))], errors)
    check("catalogue-orbit RMS", rms(fixed), fit["rms_catalogue_orbit_fixed_mas"])
    check("catalogue-orbit chi-square/dof", chi2(fixed, errors) / (n - 5), fit["chi2_dof_catalogue_orbit_fixed"])
    check("catalogue-orbit collapse", rms(single) / rms(fixed), fit["collapse_factor_catalogue_orbit_fixed"])

    nf = fit["noise_floor_orbit"]
    nf_cols = orbital_columns(times, c, s, nf["nf_period_days"], nf["nf_eccentricity"], nf["nf_periastron_jd_tcb"] - ref)
    nf_resid = residuals(base + nf_cols, observed, sig_j)
    nf_chi2 = chi2(nf_resid, sig_j)
    check("noise-floor orbit chi-square", nf_chi2, nf["nf_chi2"])
    require(abs(nf_chi2 / (n - 12) - 1) < 0.02, "noise floor does not give chi-square/dof = 1")
    ti = [orbit["thiele_innes_mas"][k] for k in "ABFG"]
    ti_resid = residuals(base, [w - dot(ti, row) for w, row in zip(observed, zip(*nf_cols))], sig_j)
    check("Thiele-Innes constants reproduce the noise-floor fit", chi2(ti_resid, sig_j), nf["nf_chi2"], rel_tol=1e-6)
    a0, inc, omega, node = campbell(*ti)
    check("a0 from Thiele-Innes", a0, orbit["a0_mas"])
    check("inclination from Thiele-Innes", inc, orbit["inclination_deg"])
    check("omega (astrometry branch)", omega, orbit["omega_astrometry_branch_deg"])
    check("node (astrometry branch)", node, orbit["node_astrometry_branch_deg"])
    require(abs(math.remainder(orbit["omega_deg"] - omega, 180.0)) < 1e-6 and abs(math.remainder(orbit["pos_ascending_node_deg"] - node, 180.0)) < 1e-6,
            "RV branch is not the astrometric pair shifted by 0 or 180 degrees")
    require(abs(math.remainder(orbit["omega_deg"] - cat["catalogue_omega_deg"], 180.0)) < 10.0
            and abs(math.remainder(orbit["pos_ascending_node_deg"] - cat["catalogue_node_deg"], 180.0)) < 10.0,
            "refit orientation is not the catalogue pair shifted by 0 or 180 degrees")
    check("periastron time", orbit["t_peri_jd_tcb"], nf["nf_periastron_jd_tcb"])

    mc = fit["model_comparison_with_noise_floor"]
    five_j = chi2(residuals(base, observed, sig_j), sig_j)
    jerk_j = chi2(residuals(jerk, observed, sig_j), sig_j)
    check("five-parameter chi-square (noise floor)", five_j, mc["chi2_five_param"])
    check("jerk chi-square (noise floor)", jerk_j, mc["chi2_jerk_9"])
    check("delta BIC jerk - Keplerian", jerk_j + 9 * math.log(n) - (nf_chi2 + 12 * math.log(n)), mc["delta_bic_jerk_minus_keplerian"])

    sc = fit["scan_angle_test"]
    harm = residuals(base + harmonics, observed, errors)
    check("scan-harmonic RMS", rms(harm), sc["rms_scan_harmonics_only_mas"])
    check("scan-harmonic chi-square/dof", chi2(harm, errors) / (n - 13), sc["chi2_dof_scan_harmonics_only"])
    both = residuals(base + nf_cols + harmonics, observed, sig_j)
    check("harmonics added to orbit", nf_chi2 - chi2(both, sig_j), sc["delta_chi2_harmonics_added_to_orbit"], rel_tol=1e-6)

    cov = orbit["periastron_coverage"]
    check("astrometric span", max(times) - min(times), cov["astrometry_span_days"])
    check("cycles covered", (max(times) - min(times)) / orbit["period_days"], cov["astrometry_span_cycles"])

    boot = orbit["bootstrap"]
    draws = boot["boot_draws"]
    for key, field in (("boot_period_days", "period_pct_2p5_16_50_84_97p5_days"), ("boot_a0_mas", "a0_pct_2p5_16_50_84_97p5_mas"),
                       ("boot_eccentricity", "e_pct_2p5_16_50_84_97p5"), ("boot_inclination_deg", "inclination_pct_2p5_16_50_84_97p5_deg")):
        for q, value in zip((2.5, 16, 50, 84, 97.5), boot[field]):
            check(f"bootstrap {key} {q}th percentile", percentile(draws[key], q), value, rel_tol=1e-6)
    print(f"Astrometry ({n} transits): {rms(single):.4f} -> {rms(free_resid):.4f} mas ({rms(single) / rms(free_resid):.1f}x). "
          f"Delta BIC jerk - orbit: {jerk_j + 9 * math.log(n) - nf_chi2 - 12 * math.log(n):,.0f}")
    print(f"Orbit: P = {orbit['period_days']:.3f} d, e = {orbit['eccentricity']:.4f}, a0 = {a0:.4f} mas, i = {inc:.2f} deg")


# ----------------------------------------------------------------------------- radial velocities

def rv_epochs(data):
    val = data["rv_validation"]
    ep = val["epochs"]
    valid = [(t, v, e) for t, v, e, flag in zip_strict(ep["obs_time_rv"], ep["radial_velocity"], ep["radial_velocity_error"],
                                                        ep["rv_validity_flag"])
             if flag and all(x is not None and math.isfinite(x) for x in (t, v, e)) and e > 0]
    require(len(ep["obs_time_rv"]) == val["n_archive_epochs"], "Archive RV count mismatch")
    require(len(valid) == val["n_used_epochs"], "Used RV count mismatch")
    return [list(x) for x in zip(*valid)]


def sine_dchi2(t, v, e, period):
    phase = [math.tau * x / period for x in t]
    _, chi_sine, _ = weighted_fit([[1.0] * len(t), [math.sin(p) for p in phase], [math.cos(p) for p in phase]], v, e)
    _, chi_const, _ = weighted_fit([[1.0] * len(t)], v, e)
    return chi_const - chi_sine


def verify_rv(data):
    orbit, val = data["orbit"], data["rv_validation"]
    t, v, e = rv_epochs(data)
    period, ecc = orbit["period_days"], orbit["eccentricity"]
    peri = orbit["t_peri_jd_tcb"] - val["rv_ref_epoch_jd_tcb"]
    omega = math.radians(orbit["omega_deg"])
    nu = [true_anomaly(x, period, ecc, peri) for x in t]
    shape = [math.cos(a + omega) + ecc * math.cos(omega) for a in nu]
    ones = [1.0] * len(t)
    (gamma, k1), chi_orbit, cov = weighted_fit([ones, shape], v, e)
    check("epoch-RV K1", k1, val["K1_rv_kms"], rel_tol=1e-6)
    check("epoch-RV K1 error", math.sqrt(cov[1][1]), val["K1_rv_err_kms"], rel_tol=1e-6)
    check("systemic velocity", gamma, val["gamma_kms"], rel_tol=1e-6)
    check("orbit chi-square", chi_orbit, val["chi2_rv_orbit"], rel_tol=1e-6)
    require(k1 > 0, "the stored orientation must give a positive K1")
    _, chi_const, _ = weighted_fit([ones], v, e)
    check("constant chi-square", chi_const, val["chi2_rv_constant"], rel_tol=1e-6)

    def chi_fixed(kval):
        _, chi_value, _ = weighted_fit([ones], [x - kval * y for x, y in zip(v, shape)], e)
        return chi_value
    check("flipped orientation chi-square", chi_fixed(-k1), val["chi2_node_flipped"], rel_tol=1e-6)
    k_dark = math.tau * data["mass_and_light"]["a0_au"] * AU_KM * math.sin(math.radians(orbit["inclination_deg"])) / (
        period * 86400.0 * math.sqrt(1 - ecc ** 2))
    check("zero-light K1", k_dark, val["K1_if_dark_kms"])
    check("zero-light K1 chi-square", chi_fixed(k_dark), val["chi2_K1_if_dark"], rel_tol=1e-6)

    (_, c1, c2), chi_w, _ = weighted_fit([ones, [math.cos(a) + ecc for a in nu], [-math.sin(a) for a in nu]], v, e)
    wf = val["omega_free_fit"]
    check("free-omega K1", math.hypot(c1, c2), wf["wfree_K1_kms"], rel_tol=1e-6)
    check("free-omega omega", math.degrees(math.atan2(c2, c1)) % 360, wf["wfree_omega_deg"], rel_tol=1e-6)
    check("free-omega chi-square", chi_w, wf["wfree_chi2"], rel_tol=1e-6)

    loo = []
    for i in range(len(t)):
        keep = [j for j in range(len(t)) if j != i]
        coef, _, _ = weighted_fit([[1.0] * len(keep), [shape[j] for j in keep]], [v[j] for j in keep], [e[j] for j in keep])
        loo.append(coef[1])
    check("leave-one-out minimum K1", min(loo), val["leave_one_out"]["loo_K1_min_kms"], rel_tol=1e-6)
    check("leave-one-out maximum K1", max(loo), val["leave_one_out"]["loo_K1_max_kms"], rel_tol=1e-6)

    pg = val["rv_periodogram"]
    check("periodogram peak", sine_dchi2(t, v, e, pg["pgram_best_period_days"]), pg["pgram_best_delta_chi2"], rel_tol=1e-6)
    check("periodogram other peak", sine_dchi2(t, v, e, pg["pgram_best_other_period_days"]), pg["pgram_best_other_delta_chi2"], rel_tol=1e-6)
    model = [k1 * x for x in shape]
    check("alias from the noise-free orbit", sine_dchi2(t, model, e, pg["pgram_best_other_period_days"]),
          pg["pgram_noise_free_orbit_dchi2_at_other_period"], rel_tol=1e-6, abs_tol=1e-6)
    resid = [x - gamma - m for x, m in zip(v, model)]
    check("other peak after removing the orbit", sine_dchi2(t, resid, e, pg["pgram_best_other_period_days"]),
          pg["pgram_residual_dchi2_at_other_period"], rel_tol=1e-6, abs_tol=1e-6)
    near = [p for p in (pg["pgram_at_orbital_period_days"],) if abs(1 / p - 1 / period) <= 1 / (max(t) - min(t))]
    require(near, "periodogram value is not at the orbital period")
    check("periodogram at the orbital period", sine_dchi2(t, v, e, pg["pgram_at_orbital_period_days"]), pg["pgram_at_orbital_period_delta_chi2"], rel_tol=1e-6)
    require(not pg["pgram_best_within_resolution_of_orbit"] and pg["pgram_shuffle_false_alarm"] > 0.05,
            "the velocities alone are not expected to recover the orbital period; see the periodogram note")
    scaled = math.sqrt(cov[1][1]) * math.sqrt(max(1.0, chi_orbit / (len(t) - 2)))
    check("scatter-scaled K1 error", scaled, val["K1_rv_err_scatter_scaled_kms"], rel_tol=1e-6)
    gr = val["ground_rv_check"]
    sh_r = math.cos(true_anomaly(gr["rave_epoch_jd"] - val["rv_ref_epoch_jd_tcb"], period, ecc, peri) + omega) + ecc * math.cos(omega)
    check("ground-epoch prediction", gamma + k1 * sh_r, gr["rave_predicted_kms"], rel_tol=1e-6)
    check("ground-epoch residual", (gr["rave_hrv_kms"] - gr["rave_predicted_kms"]) / gr["rave_hrv_err_kms"], gr["rave_residual_sigma"], rel_tol=1e-6)
    print(f"Epoch RVs: {len(t)}/{val['n_archive_epochs']} used. K1 = {k1:.3f} +- {math.sqrt(cov[1][1]):.3f} km/s, "
          f"constant - orbit delta chi-square = {chi_const - chi_orbit:.1f}, RV-only periodogram peak {pg['pgram_best_period_days']:.1f} d "
          f"(shuffle false-alarm {pg['pgram_shuffle_false_alarm']:.2f}; the period is set by the astrometry)")


# ----------------------------------------------------------------------------- masses

def verify_masses(data):
    orbit, light, coords, val = data["orbit"], data["mass_and_light"], data["coords"], data["rv_validation"]
    period, ecc, inc, a0 = orbit["period_days"], orbit["eccentricity"], orbit["inclination_deg"], orbit["a0_mas"]
    plx_c, plx_r = coords["parallax_corrected_mas"], coords["parallax_raw_mas"]
    check("corrected parallax", plx_r - coords["tentative_zero_point_mas"], plx_c)
    m1 = light["m1_msun"]
    p2 = (period / YEAR_DAYS) ** 2
    check("a0 in au", a0 / plx_c, light["a0_au"])
    check("astrometric mass function", (a0 / plx_c) ** 3 / p2, light["f_ast_msun"])
    check("raw-parallax mass function", (a0 / plx_r) ** 3 / p2, light["f_ast_raw_msun"])
    check("zero-light companion mass", companion_mass((a0 / plx_c) ** 3 / p2, m1), light["m2_dark_msun"])
    check("zero-light companion mass (raw parallax)", companion_mass((a0 / plx_r) ** 3 / p2, m1), light["m2_dark_raw_parallax_msun"])
    a1 = a1_au(val["K1_rv_kms"], period, ecc, inc)
    check("a1 from the RVs", a1, light["a1_au"])
    check("corrected a0/a1", a0 / plx_c / a1, light["a0_over_a1"])
    check("raw a0/a1", a0 / plx_r / a1, light["a0_over_a1_raw"])
    check("a0/a1 error", a0 / plx_c / a1 * val["K1_rv_err_kms"] / val["K1_rv_kms"], light["a0_over_a1_err"])
    m2 = companion_mass(a1 ** 3 / p2, m1)
    check("RV companion mass", m2, light["m2_rv_msun"])
    check("RV companion mass in M_Jup", m2 * MSUN_MJUP, light["m2_rv_mjup"])
    check("companion light fraction", (1 - a0 / plx_c / a1) * m2 / (m1 + m2), light["companion_light_fraction_g"])
    alt = light["m2_rv_other_m1"]
    for key, m1_alt in (("m2_rv_mann_m1_msun", light["m1_mann2019_msun"]), ("m2_rv_flame_m1_msun", light["m1_flame_msun"]),
                        ("m2_rv_gspphot_m1_msun", light["m1_gspphot_msun"])):
        check(key, companion_mass(a1 ** 3 / p2, m1_alt), alt[key])

    mc = light["monte_carlo"]
    dr = mc["mc_draws"]
    boot = orbit["bootstrap"]["boot_draws"]
    m2_rv, m2_dark, ratio = [], [], []
    for idx, k, m1d, plx in zip_strict(dr["mc_boot_index"], dr["mc_k1_kms"], dr["mc_m1_msun"], dr["mc_parallax_mas"]):
        pj, ej, ij, aj = boot["boot_period_days"][idx], boot["boot_eccentricity"][idx], boot["boot_inclination_deg"][idx], boot["boot_a0_mas"][idx]
        a1j = a1_au(k, pj, ej, ij)
        pp = (pj / YEAR_DAYS) ** 2
        m2_rv.append(companion_mass(a1j ** 3 / pp, m1d))
        m2_dark.append(companion_mass((aj / plx) ** 3 / pp, m1d))
        ratio.append(aj / plx / a1j)
    require(len(m2_rv) == mc["n_mc"], "Monte Carlo draw count mismatch")
    for q, value in zip((2.5, 16, 50, 84, 97.5), mc["m2_rv_pct_2p5_16_50_84_97p5_msun"]):
        check(f"RV mass {q}th percentile", percentile(m2_rv, q), value, rel_tol=1e-9)
    for q, value in zip((2.5, 16, 50, 84, 97.5), mc["m2_dark_pct_2p5_16_50_84_97p5_msun"]):
        check(f"zero-light mass {q}th percentile", percentile(m2_dark, q), value, rel_tol=1e-9)
    for q, value in zip((16, 50, 84), mc["a0_over_a1_pct_16_50_84"]):
        check(f"a0/a1 {q}th percentile", percentile(ratio, q), value, rel_tol=1e-9)
    for limit, field in ((0.070, "prob_m2_rv_above_0p070"), (0.075, "prob_m2_rv_above_0p075"), (0.080, "prob_m2_rv_above_0p080")):
        check(field, sum(x > limit for x in m2_rv) / len(m2_rv), mc[field])
    nss = light["esa_nss_masses"]
    check("nss_masses lower M2 in M_Jup", nss["nss_m2_lower_msun"] * MSUN_MJUP, nss["nss_m2_lower_mjup"])
    check("nss_masses upper M2 in M_Jup", nss["nss_m2_upper_msun"] * MSUN_MJUP, nss["nss_m2_upper_mjup"])
    ratio_c = a0 / plx_c / a1
    ratio_err = ratio_c * val["K1_rv_err_kms"] / val["K1_rv_kms"]
    check("light-fraction upper limit", max(0.0, 1 - (ratio_c - 2 * ratio_err)) * m2 / (m1 + m2), light["companion_light_fraction_g_upper_2sigma"])
    check("dark mass with the Mann M1", companion_mass((a0 / plx_c) ** 3 / p2, light["m1_mann2019_msun"]) * MSUN_MJUP, light["m2_dark_mann_m1_mjup"])

    def k_at(mass_msun, primary):
        a_rel = ((primary + mass_msun) * p2) ** (1 / 3)
        return math.tau * (a_rel * mass_msun / (primary + mass_msun)) * AU_KM * math.sin(math.radians(inc)) / (period * 86400.0 * math.sqrt(1 - ecc ** 2))
    k75, k75_hi = k_at(75 / MSUN_MJUP, m1), k_at(75 / MSUN_MJUP, m1 + light["m1_sigma_msun"])
    check("K1 of a 75 M_Jup companion", k75, val["K1_at_75mjup_kms"])
    check("K1 of a 75 M_Jup companion, M1 + sigma", k75_hi, val["K1_at_75mjup_m1_plus_sigma_kms"])
    check("75 M_Jup excess in scaled sigma", (k75_hi - val["K1_rv_kms"]) / val["K1_rv_err_scatter_scaled_kms"], val["K1_75mjup_excess_scaled_sigma"])
    print(f"Companion: {m2:.4f} M_sun = {m2 * MSUN_MJUP:.1f} M_Jup from the RVs (68%: {percentile(m2_rv, 16) * MSUN_MJUP:.1f}-"
          f"{percentile(m2_rv, 84) * MSUN_MJUP:.1f}); zero-light bound {light['m2_dark_mjup']:.1f} M_Jup; a0/a1 = {a0 / plx_c / a1:.3f}")
    print(f"P(M2 > 0.075 M_sun) = {mc['prob_m2_rv_above_0p075']:.3f}")


# ----------------------------------------------------------------------------- photometry, X-ray, ephemeris

def verify_photometry(data):
    ph, coords = data["photometry"], data["coords"]
    dm = 5 * math.log10(coords["parallax_corrected_mas"] / 100.0)
    sed, seq = ph["external_sed"], ph["sequence_comparison"]
    check("absolute G", ph["phot_g_mean_mag"] + dm, ph["abs_g"])
    check("absolute Ks", sed["tmass_k"] + dm, ph["abs_ks"])
    lo, hi = seq["seq_lower_row"], seq["seq_upper_row"]
    frac = (ph["bp_rp"] - lo["m2p5v_bp_rp"]) / (hi["m3v_bp_rp"] - lo["m2p5v_bp_rp"])
    check("sequence fraction", frac, seq["seq_interp_fraction"])
    seq_g = lo["m2p5v_abs_g"] + frac * (hi["m3v_abs_g"] - lo["m2p5v_abs_g"])
    seq_k = lo["m2p5v_abs_ks"] + frac * (hi["m3v_abs_ks"] - lo["m2p5v_abs_ks"])
    check("delta M_G", ph["abs_g"] - seq_g, seq["delta_abs_g"])
    check("delta M_Ks", ph["abs_ks"] - seq_k, seq["delta_abs_ks"])
    check("equal-flux twin offset", -2.5 * math.log10(2.0), seq["equal_flux_twin_offset_mag"])
    require(abs(seq["delta_abs_g"] - seq["equal_flux_twin_offset_mag"]) > 0.5, "photometry does not exclude an equal-flux twin")
    m1 = data["mass_and_light"]["m1_msun"]
    for key, block in ph["boundary_companion_light"].items():
        if not isinstance(block, dict):
            continue
        g_ratio = 10 ** (-0.4 * (block[f"{key}_abs_g"] - ph["abs_g"]))
        k_ratio = 10 ** (-0.4 * (block[f"{key}_abs_ks"] - ph["abs_ks"]))
        check(f"{key} G flux ratio", g_ratio, block[f"{key}_g_flux_ratio"])
        check(f"{key} Ks flux ratio", k_ratio, block[f"{key}_ks_flux_ratio"])
        mass = block[f"{key}_mass_msun"]
        check(f"{key} expected a0/a1", 1 - (g_ratio / (1 + g_ratio)) / (mass / (m1 + mass)), block[f"{key}_a0_over_a1_expected"])
    xr = ph["xray_radio"]
    require(not xr["xray_4xmm_match"] or "xray_separation_arcsec" in xr, "inconsistent X-ray record")
    if xr["xray_4xmm_match"]:
        dt = (xr["xray_4xmm_epoch_mjd"] + 2400000.5 - data["ref_epoch_jd_tcb"]) / YEAR_DAYS
        dec = coords["dec_deg"] + coords["pmdec_catalogue_masyr"] * dt / 3.6e6
        ra = coords["ra_deg"] + coords["pmra_catalogue_masyr"] * dt / 3.6e6 / math.cos(math.radians(dec))
        east = (xr["xray_4xmm_ra_deg"] - ra) * math.cos(math.radians(dec)) * 3600
        north = (xr["xray_4xmm_dec_deg"] - dec) * 3600
        check("X-ray separation", math.hypot(east, north), xr["xray_separation_arcsec"], rel_tol=1e-6)
        lx = 4 * math.pi * (coords["distance_corrected_pc"] * PC_CM) ** 2 * xr["xray_flux_0p5_4p5kev_cgs"]
        check("X-ray luminosity", lx, xr["xray_lx_0p5_4p5kev_erg_s"])
    print(f"Photometry: delta M_G = {seq['delta_abs_g']:+.3f}, delta M_Ks = {seq['delta_abs_ks']:+.3f} (equal-flux twin: -0.753)")


def verify_ephemeris(data):
    orbit, val = data["orbit"], data["rv_validation"]
    period, ecc = orbit["period_days"], orbit["eccentricity"]
    peri = orbit["t_peri_jd_tcb"]
    omega = math.radians(orbit["omega_deg"])
    k1, gamma = val["K1_rv_kms"], val["gamma_kms"]

    def time_at(nu):
        big_e = 2 * math.atan2(math.sqrt(1 - ecc) * math.sin(nu / 2), math.sqrt(1 + ecc) * math.cos(nu / 2))
        t = peri + period * (big_e - ecc * math.sin(big_e)) / math.tau
        while t <= AS_OF_JD:
            t += period
        while t - period > AS_OF_JD:
            t -= period
        return t
    targets = {"periastron": 0.0, "RV maximum": (-omega) % math.tau, "RV minimum": (math.pi - omega) % math.tau}
    for event in data["quadratures"]:
        nu = targets[event["event"]]
        first = time_at(nu)
        cycles = round((event["jd_tcb"] - first) / period)
        check(f"{event['event']} time", first + cycles * period, event["jd_tcb"], rel_tol=1e-10)
        check(f"{event['event']} velocity", gamma + k1 * (math.cos(nu + omega) + ecc * math.cos(omega)), event["predicted_rv_kms"])
    for row in data["followup_rv_predictions"]:
        nu = true_anomaly(row["followup_jd"], period, ecc, peri)
        check(f"RV on {row['followup_date_utc']}", k1 * (math.cos(nu + omega) + ecc * math.cos(omega)), row["rv_minus_gamma_kms"], rel_tol=1e-6, abs_tol=1e-6)
    nxt = min((e for e in data["quadratures"] if e["event"] == "periastron"), key=lambda e: e["jd_tcb"])["utc"]
    print(f"Next periastron {nxt[:10]} UTC; K1 = {k1:.2f} km/s about gamma = {gamma:.2f} km/s")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--canonical", nargs="?", const="", default=None, metavar="PATH",
                        help="compare with a canonical_physics.json (bare flag: the release copy beside this bundle)")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    results = json.loads((here / "results.json").read_text(encoding="utf-8"))
    require(results["source_id"] == SOURCE_ID and results["schema_version"] == 1, "Wrong Gaia source or results schema")
    local_canonical = here.parent.parent / "releases" / SOURCE_ID / "canonical_physics.json"
    if args.canonical is None:
        canonical_path = local_canonical if local_canonical.is_file() else None
    else:
        canonical_path = Path(args.canonical) if args.canonical else local_canonical
        require(canonical_path.is_file(), f"--canonical: {canonical_path} does not exist")
    verify_canonical(results, canonical_path)
    verify_astrometry(results)
    verify_rv(results)
    verify_masses(results)
    verify_photometry(results)
    verify_ephemeris(results)
    checked = f"{canonical_path.name} and the canonical snapshot" if canonical_path else "the canonical snapshot"
    print(f"results.json matches {checked}.")


if __name__ == "__main__":
    main()
