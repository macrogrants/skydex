"""Verify Gaia DR4 2052732859824129024 from the epochs in results.json.

Run with Python 3. The verifier needs no dependencies or network access.
Pass --canonical to compare with a separate canonical physics file.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path


SOURCE_ID = "2052732859824129024"
CANONICAL_SHA256 = "09d5bfbc123221c2b3254bc4c6fa3b24a3f6dc5663ed03dccdb24859d804b50a"
AU_KM = 149_597_870.7
DAY_SECONDS = 86_400
YEAR_DAYS = 365.25


def require(condition, label):
    if not condition:
        raise ValueError(label)


def zip_strict(*columns):
    """zip() that rejects unequal lengths, like zip(strict=True), which needs Python 3.10."""
    columns = [list(column) for column in columns]
    if len({len(column) for column in columns}) > 1:
        raise ValueError("zip_strict() arguments have different lengths")
    return zip(*columns)


def check(label, calculated, expected):
    require(
        math.isclose(calculated, expected, rel_tol=1e-8, abs_tol=1e-8),
        f"{label}: calculated {calculated}, expected {expected}",
    )


def json_bytes(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def verify_canonical(results, canonical_path):
    fit = results["astrometry_fit"]
    require(
        fit["chi2_dof_orbit"] == fit["chi2_dof_catalogue_orbit_fixed"],
        "Skydex's chi2_dof_orbit must refer to the fixed catalogue orbit",
    )
    canonical = {**results, "astrometry_fit": {
        **fit, "chi2_dof_orbit": fit["chi2_dof_free_orbit"],
    }}
    serialized = json_bytes(canonical)
    require(hashlib.sha256(serialized).hexdigest() == CANONICAL_SHA256,
            "results.json differs from the canonical physics snapshot")
    if canonical_path is not None:
        upstream = json.loads(canonical_path.read_text(encoding="utf-8"))
        require(serialized == json_bytes(upstream), f"results.json differs from {canonical_path}")


def dot(left, right):
    return math.fsum(a * b for a, b in zip_strict(left, right))


def weighted_fit(design, observations, sigma):
    """Solve weighted least squares with modified Gram-Schmidt QR."""
    orthonormal, triangular, projected = [], [], []
    weighted = [y / s for y, s in zip_strict(observations, sigma)]
    for column in design:
        basis = [c / s for c, s in zip_strict(column, sigma)]
        factors = []
        for unit in orthonormal:
            projection = dot(basis, unit)
            factors.append(projection)
            basis = [x - projection * u for x, u in zip_strict(basis, unit)]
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
    residuals = [y - dot(coefficients, row) for y, row in zip_strict(observations, zip(*design))]
    return coefficients, residuals


def eccentric_anomaly(time, period, eccentricity, periastron):
    mean = math.remainder(math.tau * (time - periastron) / period, math.tau)
    low, high = mean - eccentricity, mean + eccentricity
    for _ in range(54):
        mid = (low + high) / 2.0
        if mid - eccentricity * math.sin(mid) < mean:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def orbital_columns(times, cos_scan, sin_scan, period, e, peri):
    anomalies = [eccentric_anomaly(t, period, e, peri) for t in times]
    x = [math.cos(E) - e for E in anomalies]
    y = [math.sqrt(1 - e**2) * math.sin(E) for E in anomalies]
    # A and F are north. B and G are east. Scan angles are measured from north.
    return [[a * b for a, b in zip_strict(basis, projection)]
            for basis in (x, y) for projection in (cos_scan, sin_scan)]


def catalogue_thiele_innes(orbit):
    axis = orbit["catalogue_a0_mas"]
    omega, node, inc = (math.radians(orbit[key]) for key in (
        "catalogue_omega_deg", "catalogue_node_deg", "catalogue_inclination_deg"
    ))
    cw, sw, cn, sn, ci = math.cos(omega), math.sin(omega), math.cos(node), math.sin(node), math.cos(inc)
    return [
        axis * (cw * cn - sw * sn * ci),
        axis * (cw * sn + sw * cn * ci),
        axis * (-sw * cn - cw * sn * ci),
        axis * (-sw * sn + cw * cn * ci),
    ]


def rms(values):
    return math.sqrt(dot(values, values) / len(values))


def chi2(values, sigma):
    return math.fsum((value / error)**2 for value, error in zip_strict(values, sigma))


def verify_astrometry(data):
    fit = data["astrometry_fit"]
    t = fit["transits"]
    times, observed, errors = t["t_days"], t["w_al"], t["sigma_al"]
    angles, parallax_factor = t["scan_angle_rad"], t["parallax_factor_al"]
    n = fit["n_transits"]
    require(all(len(column) == n for column in t.values()), "Transit count mismatch")
    mean = math.fsum(times) / n
    dt = [(time - mean) / YEAR_DAYS for time in times]
    c, s = list(map(math.cos, angles)), list(map(math.sin, angles))
    design = [c, s, [u * v for u, v in zip(dt, c)], [u * v for u, v in zip(dt, s)], parallax_factor]

    _, single = weighted_fit(design, observed, errors)
    free = fit["free_orbit"]
    ref = fit["transits_ref_epoch_jd_tcb"]
    columns = orbital_columns(times, c, s, free["fit_period_days"], free["fit_eccentricity"],
                              free["fit_periastron_jd_tcb"] - ref)
    _, fitted = weighted_fit(design + columns, observed, errors)

    catalogue = data["orbit"]["catalogue"]
    peri = catalogue["catalogue_t_peri_tcb_days"] + (data["ref_epoch_jd_tcb"] - ref)
    columns = orbital_columns(times, c, s, catalogue["catalogue_period_days"],
                              catalogue["catalogue_eccentricity"], peri)
    ti = catalogue_thiele_innes(catalogue)
    _, fixed = weighted_fit(design, [w - dot(ti, row) for w, row in zip(observed, zip(*columns))], errors)

    single_rms, free_rms = rms(single), rms(fitted)
    collapse = single_rms / free_rms
    check("single-star RMS", single_rms, fit["rms_single_star_mas"])
    check("free-orbit RMS", free_rms, fit["rms_orbit_mas"])
    check("catalogue-orbit RMS", rms(fixed), fit["rms_catalogue_orbit_fixed_mas"])
    check("single-star chi-square/dof", chi2(single, errors) / (n - 5), fit["chi2_dof_single_star"])
    check("free-orbit chi-square/dof", chi2(fitted, errors) / (n - 12), fit["chi2_dof_free_orbit"])
    check("catalogue-orbit chi-square/dof", chi2(fixed, errors) / (n - 5), fit["chi2_dof_orbit"])
    check("RMS collapse", collapse, fit["collapse_factor"])
    print(f"Astrometry ({n} transits): {single_rms:.5f} -> {free_rms:.5f} mas ({collapse:.1f}x)")

    orbit = data["orbit"]
    joint_peri = orbit["t_peri_tcb_days"] + (data["ref_epoch_jd_tcb"] - ref)
    columns = orbital_columns(times, c, s, orbit["period_days"], orbit["eccentricity"], joint_peri)
    coefficients, joint_residuals = weighted_fit(design + columns, observed, errors)
    for key, value in zip_strict("ABFG", coefficients[5:]):
        check(f"joint Thiele-Innes {key}", value, orbit["thiele_innes_mas"][key])
    check("joint raw parallax", coefficients[4], data["photocenter_dilution"]["joint_parallax_raw_mas"])
    return chi2(joint_residuals, errors)


def verify_rv(data, astrometry_chi2):
    orbit, validation = data["orbit"], data["rv_validation"]
    epochs = validation["epochs"]
    valid = [(t, v, err, "Gaia") for t, v, err, flag in zip_strict(
        epochs["obs_time_rv"], epochs["radial_velocity"], epochs["radial_velocity_error"],
        epochs["rv_validity_flag"]
    ) if flag and all(x is not None and math.isfinite(x) for x in (t, v, err)) and err > 0]
    require(len(epochs["obs_time_rv"]) == validation["n_archive_epochs"], "Archive RV count mismatch")
    require(len(valid) == validation["n_used_epochs"], "Used RV count mismatch")
    archival = validation["archival_measurements"]
    require(len(archival) == validation["n_archival_rvs"], "Archival RV count mismatch")
    ref = validation["rv_ref_epoch_jd_tcb"]
    points = valid + [
        (r["jd_utc_approx"] - ref, r["rv_kms"], r["rv_fit_error_kms"], r["survey"])
        for r in archival
    ]
    times, velocities, errors, surveys = zip(*points)
    names = tuple(dict.fromkeys(surveys))
    e = orbit["eccentricity"]
    peri = orbit["t_peri_tcb_days"] + (data["ref_epoch_jd_tcb"] - ref)
    anomalies = [eccentric_anomaly(t, orbit["period_days"], e, peri) for t in times]
    nu = [math.atan2(math.sqrt(1 - e**2) * math.sin(E), math.cos(E) - e) for E in anomalies]
    design = [[math.cos(v) + e for v in nu], [-math.sin(v) for v in nu]]
    design.extend([[float(survey == name) for survey in surveys] for name in names])
    (rv_cos, rv_sin, gaia_gamma, apogee_gamma, lamost_gamma), residuals = weighted_fit(design, velocities, errors)
    k = math.hypot(rv_cos, rv_sin)
    check("joint RV K1", k, validation["K1_rv_kms"])
    check("joint RV omega", math.degrees(math.atan2(rv_sin, rv_cos)) % 360, orbit["rv_omega_deg"])
    check("Gaia RV zero point", gaia_gamma, validation["gamma_kms"])
    check("APOGEE RV zero point", apogee_gamma, validation["apogee_dr17"]["apogee_fit_offset_kms"])
    check("LAMOST RV zero point", lamost_gamma, validation["lamost_dr11"]["lamost_fit_offset_kms"])
    combined_chi2 = astrometry_chi2 + chi2(residuals, errors)
    dof = data["astrometry_fit"]["n_transits"] + len(points) - (14 + len(names))
    check("joint chi-square", combined_chi2, orbit["joint_chi2"])
    require(dof == orbit["joint_dof"], "Joint degrees of freedom mismatch")
    print(f"Joint fit ({len(valid)} Gaia + {len(archival)} archival RVs): "
          f"K1 = {k:.4f} km/s, chi-square/dof = {combined_chi2:.2f}/{dof}")
    return k


def companion_mass(mass_function, primary):
    low, high = 0.0, primary + 4 * mass_function
    for _ in range(64):
        mass = (low + high) / 2
        if mass**3 / (primary + mass)**2 < mass_function:
            low = mass
        else:
            high = mass
    return (low + high) / 2


def verify_masses(data, k):
    orbit = data["orbit"]
    catalogue = orbit["catalogue"]
    light, dilution, coords = data["mass_and_light"], data["photocenter_dilution"], data["coords"]
    primary = light["m1_msun"]
    apokasc = light["apokasc_2"]["primary_mass_msun"]

    def astrometric_mass_function(parallax):
        a0 = catalogue["catalogue_a0_mas"] / parallax
        return a0**3 / (catalogue["catalogue_period_days"] / YEAR_DAYS)**2

    f_ast = astrometric_mass_function(coords["parallax_corrected_mas"])
    raw_f_ast = astrometric_mass_function(coords["parallax_raw_mas"])
    dark_mass = companion_mass(f_ast, primary)
    check("astrometric mass function", f_ast, light["f_ast_msun"])
    check("raw astrometric mass function", raw_f_ast, light["f_ast_raw_msun"])
    check("catalogue dark minimum mass", dark_mass, light["m2_min_msun"])
    check("raw dark minimum mass", companion_mass(raw_f_ast, primary), light["m2_dark_raw_parallax_msun"])
    check("APOKASC-2 dark minimum mass", companion_mass(f_ast, apokasc), light["m2_dark_apokasc_msun"])

    p, e = orbit["period_days"], orbit["eccentricity"]
    sin_i = math.sin(math.radians(orbit["inclination_deg"]))
    a1_sin_i = k * p * DAY_SECONDS * math.sqrt(1 - e**2) / (math.tau * AU_KM)
    a1 = a1_sin_i / sin_i
    f_rv = a1_sin_i**3 / (p / YEAR_DAYS)**2
    f_total = a1**3 / (p / YEAR_DAYS)**2
    check("spectroscopic mass function", f_rv, light["f_rv_msun"])
    check("inclination-corrected mass function", f_total, light["f_rv_inclination_corrected_msun"])
    rv_mass = companion_mass(f_total, primary)
    rv_seismic = companion_mass(f_total, apokasc)
    check("RV-inferred mass at Gaia primary mass", rv_mass, light["m2_from_a1_msun"])
    check("RV-inferred mass at APOKASC-2 primary mass", rv_seismic, light["m2_from_a1_apokasc_msun"])

    raw_parallax = dilution["joint_parallax_raw_mas"]
    corrected = raw_parallax - coords["tentative_zero_point_mas"]
    a0 = orbit["a0_mas"] / corrected
    ratio, raw_ratio = a0 / a1, (orbit["a0_mas"] / raw_parallax) / a1
    check("joint corrected parallax", corrected, dilution["joint_parallax_corrected_mas"])
    check("joint a0 in AU", a0, dilution["a0_au"])
    check("joint a1 in AU", a1, dilution["a1_au"])
    check("corrected a0/a1", ratio, dilution["a0_over_a1"])
    check("raw a0/a1", raw_ratio, dilution["a0_over_a1_raw"])
    print(f"Mass functions: astrometric {f_ast:.6f} M_sun, spectroscopic {f_rv:.6f} M_sun")
    print(f"Conditional dark minimum: {dark_mass:.2f} M_sun (Gaia primary mass)")
    print(f"Joint RV-inferred mass: {rv_seismic:.2f} M_sun (APOKASC-2), {rv_mass:.2f} M_sun (Gaia)")
    print(f"a0/a1: {ratio:.4f} corrected, {raw_ratio:.4f} raw")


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
    astrometry_chi2 = verify_astrometry(results)
    k = verify_rv(results, astrometry_chi2)
    verify_masses(results, k)
    checked = "canonical_physics.json and the canonical snapshot" if canonical_path else "the canonical snapshot"
    print(f"results.json matches {checked}.")


if __name__ == "__main__":
    main()
