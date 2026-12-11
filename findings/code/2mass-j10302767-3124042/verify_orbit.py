"""Verify Gaia DR4 5449026524561550464 from the epoch data in results.json.

Run with Python 3.8 or later. The verifier needs no dependencies or network access.
Pass --canonical to compare with a separate canonical physics file.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path


SOURCE_ID = "5449026524561550464"
CANONICAL_SHA256 = "b0af97314d0539ea56d5d14dd5f8c17b5c97a53e09692002cf1de7df9f753269"
AU_KM = 149_597_870.7
DAY_SECONDS = 86_400
YEAR_DAYS = 365.25
J2010_JD = 2455197.5
J2017P5_JD = 2457936.875
T_REF = J2017P5_JD - J2010_JD  # Gaia DR4 reference epoch in days after J2010.0
# Blackbody constants (SI) for the white-dwarf ultraviolet limit
PLANCK, LIGHT, BOLTZMANN = 6.62607015e-34, 2.99792458e8, 1.380649e-23
R_SUN_M, PARSEC_M = 6.957e8, 3.0856775814913673e16


def require(condition, label):
    if not condition:
        raise ValueError(label)


def check(label, calculated, expected, *, rel_tol=1e-8, abs_tol=1e-8):
    require(
        math.isclose(calculated, expected, rel_tol=rel_tol, abs_tol=abs_tol),
        f"{label}: calculated {calculated}, expected {expected}",
    )


def json_bytes(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def verify_canonical(results, canonical_path):
    fit = results["astrometry_fit"]
    require(
        fit["chi2_dof_orbit"] == fit["chi2_dof_catalogue_orbit_fixed"],
        "Skydex's chi2_dof_orbit must refer to the catalogue orbit held fixed",
    )
    # The canonical chi2_dof_orbit field refers to the free orbit.
    canonical = {**results, "astrometry_fit": {**fit, "chi2_dof_orbit": fit["chi2_dof_free_orbit"]}}
    serialized = json_bytes(canonical)
    require(hashlib.sha256(serialized).hexdigest() == CANONICAL_SHA256,
            "results.json differs from the canonical physics snapshot")
    if canonical_path is not None:
        upstream = json.loads(canonical_path.read_text(encoding="utf-8"))
        require(serialized == json_bytes(upstream), f"results.json differs from {canonical_path}")


# ----------------------------------------------------------------------------- linear algebra

def dot(left, right):
    require(len(left) == len(right), "Length mismatch")
    return math.fsum(a * b for a, b in zip(left, right))


def weighted_fit(design, observations, sigma):
    """Solve weighted least squares with modified Gram-Schmidt QR. Returns coefficients and residuals."""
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
    """numpy.percentile with linear interpolation."""
    ordered = sorted(values)
    position = (len(ordered) - 1) * q / 100.0
    low = math.floor(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


PERCENTILES = (2.5, 16, 50, 84, 97.5)


def percentiles(values):
    return [percentile(values, q) for q in PERCENTILES]


# ----------------------------------------------------------------------------- orbit model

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


def kepler_xy(times, period, e, periastron):
    anomalies = [eccentric_anomaly(t, period, e, periastron) for t in times]
    return ([math.cos(E) - e for E in anomalies], [math.sqrt(1 - e**2) * math.sin(E) for E in anomalies])


def single_star_columns(times, angles, parallax_factor, order=1):
    """Position, parallax and proper motion (order 1), plus acceleration (2) and jerk (3), along scan."""
    s, c = [math.sin(a) for a in angles], [math.cos(a) for a in angles]
    dt = [(t - T_REF) / YEAR_DAYS for t in times]
    columns = [s, c, list(parallax_factor), [u * v for u, v in zip(s, dt)], [u * v for u, v in zip(c, dt)]]
    for power, factorial in ((2, 2), (3, 6))[: order - 1]:
        columns += [[u * v**power / factorial for u, v in zip(s, dt)], [u * v**power / factorial for u, v in zip(c, dt)]]
    return columns


def orbital_columns(times, angles, period, e, periastron):
    # Along-scan displacement = cos(scan) * north + sin(scan) * east.
    # A and F multiply X and Y in the north coordinate; B and G in the east coordinate.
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


def rv_offset(time, period, e, periastron, omega_deg, k1):
    E = eccentric_anomaly(time, period, e, periastron)
    nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))
    omega = math.radians(omega_deg)
    return k1 * (math.cos(nu + omega) + e * math.cos(omega))


# ----------------------------------------------------------------------------- checks

def verify_astrometry(data):
    fit, orbit = data["astrometry_fit"], data["orbit"]
    t = fit["transits"]
    times, observed, errors = t["t_days"], t["w_al"], t["sigma_al"]
    angles, parallax_factor = t["scan_angle_rad"], t["parallax_factor_al"]
    n = fit["n_transits"]
    require(n == 99 and all(len(column) == n for column in t.values()), "Transit count mismatch")
    require(fit["transits_ref_epoch_jd_tcb"] == J2010_JD, "Transit times must count from J2010.0")
    base = single_star_columns(times, angles, parallax_factor)

    # Quoted transit errors: single star, free orbit and the Gaia DR4 catalogue orbit held fixed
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
    check("single-star chi-square/dof", chi2(single, errors) / (n - 5), fit["chi2_dof_single_star"])
    check("free-orbit chi-square", chi2(free, errors), q["q_chi2"])
    check("free-orbit chi-square/dof", chi2(free, errors) / (n - 12), fit["chi2_dof_free_orbit"])
    check("catalogue-orbit RMS", rms(fixed), fit["rms_catalogue_orbit_fixed_mas"])
    check("catalogue-orbit chi-square/dof", chi2(fixed, errors) / (n - 5), fit["chi2_dof_orbit"])

    # Fitted noise floor: model comparison and the adopted orbit
    floor = fit["fitted_noise_floor_mas"]
    sigma = [math.hypot(e, floor) for e in errors]
    f = fit["free_orbit"]
    period, e, peri = f["fit_period_days"], f["fit_eccentricity"], f["fit_periastron_jd_tcb"] - J2010_JD
    coefficients, kepler = weighted_fit(base + orbital_columns(times, angles, period, e, peri), observed, sigma)
    mc = fit["model_comparison_with_noise_floor"]
    bics = {}
    for name, order, k in (("five_param", 1, 5), ("acceleration_7", 2, 7), ("jerk_9", 3, 9)):
        _, resid = weighted_fit(single_star_columns(times, angles, parallax_factor, order), observed, sigma)
        check(f"{name} chi-square", chi2(resid, sigma), mc[f"chi2_{name}"])
        bics[name] = chi2(resid, sigma) + k * math.log(n)
        check(f"{name} BIC", bics[name], mc[f"bic_{name}"])
    kep_chi2 = chi2(kepler, sigma)
    check("Keplerian chi-square", kep_chi2, mc["chi2_keplerian_12"])
    check("Keplerian chi-square (orbit record)", kep_chi2, f["fit_chi2_with_noise_floor"])
    check("Keplerian chi2/dof ~ 1 at the noise floor", kep_chi2 / (n - 12), 1.0, rel_tol=1e-3)
    kep_bic = kep_chi2 + 12 * math.log(n)
    check("Keplerian BIC", kep_bic, mc["bic_keplerian_12"])
    check("delta BIC (acceleration)", bics["acceleration_7"] - kep_bic, mc["delta_bic_acceleration_minus_keplerian"])
    check("delta BIC (jerk)", bics["jerk_9"] - kep_bic, mc["delta_bic_jerk_minus_keplerian"])
    require(min(bics["acceleration_7"], bics["jerk_9"]) - kep_bic > 7900, "Acceleration/jerk models are not excluded")
    for label, value, key in (("parallax", coefficients[2], "fit_parallax_mas"), ("pmra", coefficients[3], "fit_pmra_masyr"),
                              ("pmdec", coefficients[4], "fit_pmdec_masyr")):
        check(f"refit {label}", value, f[key])
    A, B, F, G = coefficients[5:9]
    for key, value in zip("ABFG", (A, B, F, G)):
        check(f"Thiele-Innes {key}", value, orbit["thiele_innes_mas"][key])
    axis, inc, omega, node = campbell(A, B, F, G)
    check("a0", axis, orbit["a0_mas"])
    check("inclination", inc, orbit["inclination_deg"])
    check("argument of periastron", omega, orbit["omega_deg"])
    check("ascending node", node, orbit["pos_ascending_node_deg"])
    check("period", period, orbit["period_days"])
    check("periastron (J2017.5)", f["fit_periastron_jd_tcb"] - J2017P5_JD, orbit["t_peri_tcb_days"])

    # Period profile: chi-square at each stored (P, e, T_peri), with the noise floor
    profile = orbit["period_profile"]
    chis = []
    for point in profile["profile_points"]:
        _, resid = weighted_fit(base + orbital_columns(times, angles, point["profile_period_days"], point["profile_eccentricity"],
                                                       point["profile_periastron_days_after_j2010"]), observed, sigma)
        check(f"profile chi-square at P = {point['profile_period_days']:.1f}", chi2(resid, sigma), point["profile_chi2"], rel_tol=1e-7)
        chis.append((point["profile_period_days"], point["profile_chi2"]))
    best = min(c for _, c in chis)
    span = max(times) - min(times)
    shorter = min((c - best, p) for p, c in chis if p < span)
    check("best period shorter than the span", shorter[1], profile["best_period_shorter_than_span_days"])
    check("its delta chi-square", shorter[0], profile["best_period_shorter_than_span_delta_chi2"])
    within4 = [p for p, c in chis if c - best <= 4]
    require([min(within4), max(within4)] == profile["periods_within_delta_chi2_4_days"], "Delta chi-square <= 4 period range")
    require(shorter[0] > 1000, "A period shorter than the data span is not excluded")

    # Coverage
    cov = orbit["periastron_coverage"]
    phases = sorted(((time - peri) / period) % 1.0 for time in times)
    gaps = [b - a for a, b in zip(phases, phases[1:] + [phases[0] + 1.0])]
    near = [min(p, 1 - p) * period for p in phases]
    check("span", span, cov["astrometry_span_days"])
    check("cycles covered", span / period, cov["astrometry_span_cycles"])
    check("largest phase gap", max(gaps), cov["largest_astrometry_phase_gap"])
    require(sum(x <= 60 for x in near) == cov["transits_within_60d_of_periastron"], "Transits within 60 d of periastron")
    require(sum(x <= 200 for x in near) == cov["transits_within_200d_of_periastron"], "Transits within 200 d of periastron")
    require(min(times) <= peri <= max(times), "Periastron must fall inside the data")
    dr3 = orbit["prior_gaia_dr3"]
    check("DR3 minus DR4 periastron", dr3["dr3_t_peri_jd_tcb"] - cat["catalogue_t_peri_jd_tcb"],
          dr3["dr3_periastron_minus_dr4_catalogue_days"])
    print(f"Astrometry ({n} transits): RMS {rms(single):.3f} -> {rms(free):.4f} mas ({rms(single) / rms(free):.1f}x), "
          f"chi2/dof {chi2(free, errors) / (n - 12):.3f}")
    print(f"Noise floor {floor:.4f} mas: delta BIC {bics['acceleration_7'] - kep_bic:,.0f} (acceleration), "
          f"{bics['jerk_9'] - kep_bic:,.0f} (jerk)")
    print(f"Orbit: P = {period:.1f} d, e = {e:.4f}, a0 = {axis:.3f} mas, i = {inc:.2f} deg; "
          f"periastron {2010 + peri / YEAR_DAYS:.2f} inside the data")
    print(f"Period profile: best P < span ({shorter[1]:.0f} d) loses by delta chi2 = {shorter[0]:,.0f}; "
          f"delta chi2 <= 4 for {min(within4):.0f}-{max(within4):.0f} d")
    print(f"DR3 vs DR4 periastron: {abs(dr3['dr3_periastron_minus_dr4_catalogue_days']):.1f} d apart")


def m2_dark(a0_mas, parallax_mas, period_days, m1):
    f = (a0_mas / parallax_mas) ** 3 / (period_days / YEAR_DAYS) ** 2
    m2 = max(f, 0.1)
    for _ in range(200):
        m2 = (f * (m1 + m2) ** 2) ** (1 / 3)
    return m2, f


def verify_masses(data):
    orbit, light, coords = data["orbit"], data["mass_and_light"], data["coords"]
    boot = orbit["bootstrap"]
    draws = boot["draws"]
    periods, axes = draws["boot_period_days"], draws["boot_a0_mas"]
    require(len(periods) == len(axes) == boot["n_bootstrap"] == 300, "Bootstrap size")
    span = data["orbit"]["periastron_coverage"]["astrometry_span_days"]
    for label, values, key in (("period", periods, "period_pct_2p5_16_50_84_97p5_days"),
                               ("a0", axes, "a0_pct_2p5_16_50_84_97p5_mas"),
                               ("e", draws["boot_eccentricity"], "e_pct_2p5_16_50_84_97p5"),
                               ("inclination", draws["boot_inclination_deg"], "inclination_pct_2p5_16_50_84_97p5_deg")):
        for got, want in zip(percentiles(values), boot[key]):
            check(f"bootstrap {label} percentile", got, want)
    check("bootstrap fraction below span", sum(p < span for p in periods) / len(periods), boot["fraction_period_below_span"])
    mean_p, mean_a = math.fsum(periods) / 300, math.fsum(axes) / 300
    cov = math.fsum((p - mean_p) * (a - mean_a) for p, a in zip(periods, axes))
    corr = cov / math.sqrt(math.fsum((p - mean_p) ** 2 for p in periods) * math.fsum((a - mean_a) ** 2 for a in axes))
    check("a0-P correlation", corr, boot["corr_a0_period"], rel_tol=1e-9)

    parallax = coords["parallax_raw_mas"] - coords["tentative_zero_point_mas"]
    check("corrected parallax", parallax, coords["parallax_corrected_mas"])
    m2_esa, f_refit = m2_dark(orbit["a0_mas"], parallax, orbit["period_days"], light["m1_msun"])
    check("astrometric mass function (refit)", f_refit, light["f_ast_msun"])
    check("refit-point M2 (Gaia M1)", m2_esa, light["m2_refit_point_esa_m1_msun"])
    check("refit-point M2 (Mann M1)", m2_dark(orbit["a0_mas"], parallax, orbit["period_days"], light["m1_mann2019_msun"])[0],
          light["m2_refit_point_mann_m1_msun"])
    cat = orbit["catalogue"]
    m2_cat, f_cat = m2_dark(cat["catalogue_a0_mas"], parallax, cat["catalogue_period_days"], light["m1_msun"])
    check("catalogue mass function", f_cat, light["f_ast_catalogue_msun"])
    check("catalogue-point M2", m2_cat, light["m2_catalogue_point_esa_m1_msun"])

    mc = light["monte_carlo"]
    plx_draws, m1_draws = mc["parallax_draws_mas"], mc["esa_m1_draws_msun"]
    for scenario in light["m2_dark_scenarios"]:
        m1s = m1_draws if scenario["uses_m1_draws"] else [scenario["scenario_m1_msun"]] * 300
        m2s = [m2_dark(a, p, per, m1)[0] for a, p, per, m1 in zip(axes, plx_draws, periods, m1s)]
        for got, want in zip(percentiles(m2s), scenario["m2_percentiles_2p5_16_50_84_97p5"]):
            check(f"{scenario['label']} M2 percentile", got, want)
        check(f"{scenario['label']} P(M2 > 1.38)", sum(m > 1.38 for m in m2s) / 300, scenario["prob_m2_above_1p38"])
    esa = light["m2_dark_scenarios"][0]
    require(esa["uses_m1_draws"] and esa["prob_m2_above_1p38"] == 0.0, "Single-M-dwarf scenario must give P(M2 > 1.38) = 0")
    check("adopted M2", esa["m2_percentiles_2p5_16_50_84_97p5"][2], light["m2_dark_msun"])
    fs = [m2_dark(a, p, per, 0.3)[1] for a, p, per in zip(axes, plx_draws, periods)]
    for got, want in zip(percentiles(fs), light["f_ast_bootstrap_pct_2p5_16_50_84_97p5"]):
        check("bootstrap mass function percentile", got, want)
    # The Mann-M1 distribution was drawn separately; its median must agree with the stored draws at fixed M1.
    mann_fixed = percentile([m2_dark(a, p, per, light["m1_mann2019_msun"])[0] for a, p, per in zip(axes, plx_draws, periods)], 50)
    require(abs(mann_fixed - light["m2_dark_mann_msun"]) < 0.01, "Mann-M1 companion mass is inconsistent with the bootstrap")
    m1_needed = math.sqrt(1.38**3 / f_refit) - 1.38
    check("M1 needed for M2 = 1.38", m1_needed, light["m1_needed_for_m2_1p38_msun"])
    require(m1_needed > light["m1_mann2019_pct_2p5_16_50_84_97p5"][4] and m1_needed > light["m1_upper_msun"],
            "M2 > 1.38 must need a heavier primary than the photometric M1 range")

    a1 = orbit["a0_mas"] / parallax
    e = orbit["eccentricity"]
    k1 = math.tau * a1 * math.sin(math.radians(orbit["inclination_deg"])) / (orbit["period_days"] * math.sqrt(1 - e**2)) * AU_KM / DAY_SECONDS
    check("predicted K1", k1, light["K1_kms"])
    check("predicted K1 (RV record)", k1, data["rv_validation"]["K1_predicted_kms"])
    print(f"Mass function {f_refit:.4f} Msun; dark companion {light['m2_dark_mann_msun']:.2f} (Mann M1) - "
          f"{light['m2_dark_msun']:.2f} Msun (Gaia M1); P(M2 > 1.38) = {esa['prob_m2_above_1p38']:.0f}")
    print(f"M2 > 1.38 Msun would need M1 >= {m1_needed:.3f} Msun; predicted K1 = {k1:.2f} km/s")


def blackbody_ab(teff, lam, radius_rsun, distance_pc):
    nu = LIGHT / lam
    b_nu = 2 * PLANCK * nu**3 / LIGHT**2 / math.expm1(PLANCK * nu / (BOLTZMANN * teff))
    f_nu = math.pi * b_nu * (radius_rsun * R_SUN_M / (distance_pc * PARSEC_M)) ** 2
    return -2.5 * math.log10(f_nu * 1e26 / 3631.0)


def verify_light(data):
    phot, coords, light = data["photometry"], data["coords"], data["mass_and_light"]
    lum, uv = light["luminous_companion_exclusion"], light["white_dwarf_uv_limit"]
    modulus = 5 * math.log10(coords["parallax_corrected_mas"] / 100.0)
    abs_g = phot["phot_g_mean_mag"] + modulus
    abs_ks = phot["external_sed"]["tmass_k"] + modulus
    check("absolute G", abs_g, phot["abs_g"])
    check("absolute Ks", abs_ks, phot["abs_ks"])
    for prefix in ("single_ms", "ms_pair"):
        check(f"{prefix} G excess", abs_g - lum[f"{prefix}_abs_g"], lum[f"{prefix}_brighter_g_mag"])
        check(f"{prefix} Ks excess", abs_ks - lum[f"{prefix}_abs_ks"], lum[f"{prefix}_brighter_ks_mag"])
        require(lum[f"{prefix}_brighter_g_mag"] > 4 and lum[f"{prefix}_brighter_ks_mag"] > 2.5, f"{prefix} is not excluded")
    low, high = 3000.0, 60000.0
    for _ in range(80):
        mid = (low + high) / 2
        if blackbody_ab(mid, uv["nuv_effective_wavelength_m"], uv["wd_radius_rsun"], uv["wd_distance_pc"]) > uv["nuv_limit_ab_used"]:
            low = mid
        else:
            high = mid
    check("white-dwarf temperature limit", (low + high) / 2, uv["wd_teff_upper_limit_k"], rel_tol=1e-9)
    for teff, mag in uv["blackbody_nuv_grid_teff_k_ab"]:
        check(f"blackbody NUV at {teff:.0f} K", blackbody_ab(teff, uv["nuv_effective_wavelength_m"], uv["wd_radius_rsun"],
                                                            uv["wd_distance_pc"]), mag)
    require(phot["external_sed"]["galex_nuv"] is None and phot["external_sed"]["galex_fuv"] is None, "GALEX must be a non-detection")
    print(f"Luminous companions: one 1.29 Msun star {lum['single_ms_brighter_g_mag']:.1f} mag, a 2 x 0.645 Msun pair "
          f"{lum['ms_pair_brighter_g_mag']:.1f} mag brighter in G than the system (excluded)")
    print(f"GALEX NUV non-detection (> {uv['nuv_limit_ab_used']}): white dwarf Teff < {(low + high) / 2:,.0f} K (blackbody)")


def verify_long_baseline(data):
    coords, orbit, fit = data["coords"], data["orbit"], data["astrometry_fit"]
    tm = data["long_baseline_astrometry"]["twomass"]
    cos_dec = math.cos(math.radians(coords["dec_deg"]))
    obs_e = (tm["twomass_ra_deg"] - coords["ra_deg"]) * cos_dec * 3.6e6
    obs_n = (tm["twomass_dec_deg"] - coords["dec_deg"]) * 3.6e6
    f = fit["free_orbit"]
    x, y = kepler_xy([tm["twomass_epoch_jd"] - J2010_JD], f["fit_period_days"], f["fit_eccentricity"],
                     f["fit_periastron_jd_tcb"] - J2010_JD)
    ti = orbit["thiele_innes_mas"]
    orb_e, orb_n = ti["B"] * x[0] + ti["G"] * y[0], ti["A"] * x[0] + ti["F"] * y[0]
    dt = (tm["twomass_epoch_jd"] - J2017P5_JD) / YEAR_DAYS
    res_e = obs_e - (f["fit_pmra_masyr"] * dt + orb_e)
    res_n = obs_n - (f["fit_pmdec_masyr"] * dt + orb_n)
    for label, got, key in (("2MASS observed east", obs_e, "observed_offset_east_mas"), ("2MASS observed north", obs_n, "observed_offset_north_mas"),
                            ("2MASS orbit east", orb_e, "orbit_offset_east_mas"), ("2MASS orbit north", orb_n, "orbit_offset_north_mas"),
                            ("2MASS residual east", res_e, "residual_east_mas"), ("2MASS residual north", res_n, "residual_north_mas")):
        check(label, got, tm[key], rel_tol=1e-7, abs_tol=1e-6)
    require(math.hypot(res_e, res_n) < 100 < math.hypot(tm["dr3_single_star_residual_east_mas"], tm["dr3_single_star_residual_north_mas"]),
            "2MASS position must favour the orbit over DR3's single-star motion")
    cw = data["long_baseline_astrometry"]["catwise2020"]
    for axis in (0, 1):
        corrected = cw["catwise_pm_raw_masyr"][axis] - cw["catwise_field_offset_masyr"][axis]
        check("CatWISE corrected pm", corrected, cw["catwise_pm_corrected_masyr"][axis], abs_tol=0.06)
        tension = abs(corrected - cw["catwise_pm_predicted_masyr"][axis]) / (cw["catwise_pm_err_masyr"][axis] * cw["catwise_error_scale"][axis])
        check("CatWISE tension", tension, cw["catwise_tension_sigma"][axis], rel_tol=0, abs_tol=0.05)
    print(f"2MASS ({tm['twomass_epoch_jyear']:.2f}): residual ({res_e:.1f}, {res_n:.1f}) mas against the orbit; "
          f"DR3 single-star motion misses by ({tm['dr3_single_star_residual_east_mas']:.0f}, {tm['dr3_single_star_residual_north_mas']:.0f}) mas")
    print(f"CatWISE2020: corrected pm within {max(cw['catwise_tension_sigma']):.1f} sigma of the orbit prediction")


def verify_rv(data):
    rv, orbit = data["rv_validation"], data["orbit"]
    epochs = rv["epochs"]
    n = len(epochs["obs_time_rv"])
    usable = [flag and value is not None for flag, value in zip(epochs["rv_validity_flag"], epochs["radial_velocity"])]
    require(n == rv["n_archive_epochs"] == 63, "Archive RV count mismatch")
    require(sum(usable) == rv["n_valid_epochs"] == rv["n_used_epochs"] == 0, "Expected no usable Gaia epoch velocities")
    f = data["astrometry_fit"]["free_orbit"]
    period, e, peri = f["fit_period_days"], f["fit_eccentricity"], f["fit_periastron_jd_tcb"] - J2010_JD
    for row in rv["followup_predictions"]:
        t = row["followup_jd_tcb"] - J2010_JD
        check("follow-up epoch", t, (row["followup_jyear"] - 2010.0) * YEAR_DAYS, rel_tol=1e-12)
        check(f"RV - gamma at {row['followup_jyear']}", rv_offset(t, period, e, peri, orbit["omega_deg"], rv["K1_predicted_kms"]),
              row["rv_minus_gamma_omega_branch_kms"], rel_tol=1e-7, abs_tol=1e-7)
        check(f"RV - gamma at {row['followup_jyear']} (omega + 180)",
              rv_offset(t, period, e, peri, orbit["omega_deg"] + 180, rv["K1_predicted_kms"]),
              row["rv_minus_gamma_omega_plus_180_branch_kms"], rel_tol=1e-7, abs_tol=1e-7)
    for event in data["quadratures"]:
        t = event["jd_tcb"] - J2010_JD
        E = eccentric_anomaly(t, period, e, peri)
        nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))
        require(abs(abs(math.cos(nu + math.radians(orbit["omega_deg"]))) - 1) < 1e-9, "Quadrature is not an RV extreme")
    rows = {row["followup_jyear"]: abs(row["rv_minus_gamma_omega_branch_kms"]) for row in rv["followup_predictions"]}
    print(f"Gaia RVS: {n} epochs, {sum(usable)} with a published velocity (no RV test possible yet)")
    print(f"Predicted |RV - gamma|: {rows[2026.95]:.1f} (2026.95), {rows[2027.5]:.1f} (2027.5), {rows[2028.0]:.1f} km/s (2028.0)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    results = json.loads((here / "results.json").read_text(encoding="utf-8"))
    require(results["source_id"] == SOURCE_ID and results["schema_version"] == 1,
            "Wrong Gaia source or results schema")
    local_canonical = here.parent.parent / "releases" / SOURCE_ID / "canonical_physics.json"
    canonical_path = args.canonical or (local_canonical if local_canonical.is_file() else None)
    verify_canonical(results, canonical_path)
    verify_astrometry(results)
    verify_masses(results)
    verify_light(results)
    verify_long_baseline(results)
    verify_rv(results)
    checked = "canonical_physics.json and the canonical snapshot" if canonical_path else "the canonical snapshot"
    print(f"results.json matches {checked}.")


if __name__ == "__main__":
    main()
