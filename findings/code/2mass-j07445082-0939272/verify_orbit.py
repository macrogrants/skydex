"""Verify Gaia DR4 3040827881977465344 from the epoch data in results.json.

Run with Python 3. The verifier needs no dependencies or network access.
Pass --canonical to compare with a separate canonical physics file.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path


SOURCE_ID = "3040827881977465344"
CANONICAL_SHA256 = "d6c8dd135d543ff5956423ae7b624aaee83dd0bec621be23d464a67e31194269"
AU_KM = 149_597_870.7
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


def check(label, calculated, expected, *, abs_tol=1e-8):
    require(
        math.isclose(calculated, expected, rel_tol=1e-8, abs_tol=abs_tol),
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
    canonical = {**results, "astrometry_fit": {
        **fit, "chi2_dof_orbit": fit["chi2_dof_free_orbit"],
    }}
    serialized = json_bytes(canonical)
    require(hashlib.sha256(serialized).hexdigest() == CANONICAL_SHA256,
            "results.json differs from the canonical physics snapshot")
    if canonical_path is not None:
        require(serialized == json_bytes(json.loads(canonical_path.read_text(encoding="utf-8"))),
                f"results.json differs from {canonical_path}")


def dot(left, right):
    return math.fsum(a * b for a, b in zip(left, right))


def residuals(design, observations, sigma):
    """Project out weighted least-squares columns with modified Gram-Schmidt."""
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


def orbital_columns(times, cos_scan, sin_scan, period, eccentricity, periastron):
    ecc = [eccentric_anomaly(t, period, eccentricity, periastron) for t in times]
    x = [math.cos(u) - eccentricity for u in ecc]
    y = [math.sqrt(1.0 - eccentricity**2) * math.sin(u) for u in ecc]
    return [[a * b for a, b in zip(basis, projection)]
            for basis in (x, y) for projection in (cos_scan, sin_scan)]


def rms(values):
    return math.sqrt(dot(values, values) / len(values))


def chi2(values, sigma):
    return math.fsum((value / error)**2 for value, error in zip(values, sigma))


def verify_astrometry(data):
    fit = data["astrometry_fit"]
    transits = fit["transits"]
    orbit = data["orbit"]
    times = transits["t_days"]
    observed = transits["w_al"]
    errors = transits["sigma_al"]
    angles = transits["scan_angle_rad"]
    parallax_factor = transits["parallax_factor_al"]
    n = fit["n_transits"]
    require(all(len(column) == n for column in transits.values()), "Transit count mismatch")
    periastron = orbit["t_peri_tcb_days"] + data["ref_epoch_jd_tcb"] - fit["transits_ref_epoch_jd_tcb"]
    c = list(map(math.cos, angles))
    s = list(map(math.sin, angles))
    mean = math.fsum(times) / n
    dt = [(t - mean) / YEAR_DAYS for t in times]
    design = [c, s, [u * v for u, v in zip(dt, c)], [u * v for u, v in zip(dt, s)], parallax_factor]

    single = residuals(design, observed, errors)
    fixed_columns = orbital_columns(times, c, s, orbit["period_days"], orbit["eccentricity"], periastron)
    ti = [orbit["thiele_innes_mas"][k] for k in "ABFG"]
    fixed = residuals(design, [w - dot(ti, row) for w, row in zip(observed, zip(*fixed_columns))], errors)

    free, cap = fit["free_orbit"], fit["e_le_0p80_orbit"]
    ref = fit["transits_ref_epoch_jd_tcb"]
    orbit_residuals = []
    for solution, prefix in ((free, "fit"), (cap, "cap")):
        basis = orbital_columns(times, c, s, solution[f"{prefix}_period_days"],
                                solution[f"{prefix}_eccentricity"],
                                solution[f"{prefix}_periastron_jd_tcb"] - ref)
        orbit_residuals.append(residuals(design + basis, observed, errors))
    free_resid, cap_resid = orbit_residuals
    single_rms, free_rms = rms(single), rms(free_resid)
    collapse = single_rms / free_rms
    check("single-star RMS", single_rms, fit["rms_single_star_mas"])
    check("free-orbit RMS", free_rms, fit["rms_orbit_mas"])
    check("catalogue-orbit RMS", rms(fixed), fit["rms_catalogue_orbit_fixed_mas"])
    check("single-star chi-square/dof", chi2(single, errors) / (n - 5), fit["chi2_dof_single_star"])
    check("free-orbit chi-square/dof", chi2(free_resid, errors) / (n - 12), fit["chi2_dof_free_orbit"])
    check("catalogue-orbit chi-square/dof", chi2(fixed, errors) / (n - 5), fit["chi2_dof_orbit"])
    check("RMS collapse", collapse, fit["collapse_factor"])
    delta = chi2(cap_resid, errors) - chi2(free_resid, errors)
    check("eccentricity-cap delta chi-square", delta, cap["delta_chi2_e_le_0p80"])
    offsets = [t - periastron for t in times]
    gap = min(t for t in offsets if t >= 0) - max(t for t in offsets if t <= 0)
    check("periastron gap", gap, orbit["periastron_coverage"]["astrometry_periastron_gap_days"])
    check("phase coverage", (max(times) - min(times)) / orbit["period_days"],
          orbit["periastron_coverage"]["astrometry_span_cycles"])
    print(f"Astrometry ({n} transits): {single_rms:.5f} -> {free_rms:.5f} mas ({collapse:.1f}x)")
    print(f"Periastron gap: {gap:.2f} d. Delta chi-square for e <= 0.80: {delta:.2f}")


def companion_mass(mass_function, primary):
    low, high = 0.0, primary + 4 * mass_function
    for _ in range(64):
        mass = (low + high) / 2.0
        if mass**3 / (primary + mass)**2 < mass_function:
            low = mass
        else:
            high = mass
    return (low + high) / 2.0


def verify_masses(data):
    orbit = data["orbit"]
    light = data["mass_and_light"]
    dilution = data["photocenter_dilution"]
    coords = data["coords"]
    f_ast = (orbit["a0_mas"] / coords["parallax_corrected_mas"])**3 / (orbit["period_days"] / YEAR_DAYS)**2
    check("astrometric mass function", f_ast, light["f_ast_msun"])
    primary = light["m1_msun"]
    dark_mass = companion_mass(f_ast, primary)
    check("catalogue dark minimum mass", dark_mass, light["m2_min_msun"], abs_tol=0.005)

    joint = light["gaia_only_joint_orbit"]
    period = joint["joint_period_days"]
    e = joint["joint_eccentricity"]
    inc = math.radians(joint["joint_inclination_deg"])
    a1 = joint["joint_K1_kms"] * period * 86400 * math.sqrt(1 - e**2) / (math.tau * AU_KM * math.sin(inc))
    a0 = joint["joint_a0_mas"] / joint["joint_parallax_corrected_mas"]
    raw_a0 = joint["joint_a0_mas"] / joint["joint_parallax_raw_mas"]
    ratio, raw_ratio = a0 / a1, raw_a0 / a1
    check("joint a0 in AU", a0, dilution["a0_au"])
    check("joint a1 in AU", a1, dilution["a1_au"])
    check("corrected a0/a1", ratio, dilution["a0_over_a1"])
    check("raw a0/a1", raw_ratio, dilution["a0_over_a1_raw"])
    rv_mass = companion_mass(a1**3 / (period / YEAR_DAYS)**2, primary)
    check("joint RV-inferred mass", rv_mass, light["m2_from_a1_msun"])
    fraction = (1.0 - ratio) * rv_mass / (primary + rv_mass)
    check("nominal companion light fraction", fraction, dilution["companion_light_fraction"])
    print(f"Astrometric mass function: {f_ast:.6f} M_sun. Conditional dark minimum: {dark_mass:.2f} M_sun")
    print(f"Joint RV-inferred mass: {rv_mass:.2f} M_sun. a0/a1: {ratio:.4f} corrected, {raw_ratio:.4f} raw")


def verify_rv(data):
    orbit, validation = data["orbit"], data["rv_validation"]
    epochs = validation["epochs"]
    valid = [(t, v, err) for t, v, err, flag in zip_strict(
        epochs["obs_time_rv"], epochs["radial_velocity"], epochs["radial_velocity_error"],
        epochs["rv_validity_flag"]
    ) if flag and all(x is not None and math.isfinite(x) for x in (t, v, err)) and err > 0]
    require(len(epochs["obs_time_rv"]) == validation["n_archive_epochs"], "Archive RV count mismatch")
    require(len(valid) == validation["n_used_epochs"], "Used RV count mismatch")
    t, velocity, sigma = zip(*valid)
    e = orbit["eccentricity"]
    omega = math.radians(orbit["omega_deg"])
    peri = orbit["t_peri_tcb_days"] + data["ref_epoch_jd_tcb"] - validation["rv_ref_epoch_jd_tcb"]
    ecc = [eccentric_anomaly(epoch, orbit["period_days"], e, peri) for epoch in t]
    anomaly = [math.atan2(math.sqrt(1.0 - e**2) * math.sin(E), math.cos(E) - e) for E in ecc]
    shape = [math.cos(nu + omega) + e * math.cos(omega) for nu in anomaly]
    weights = [err**-2 for err in sigma]
    center = dot(weights, shape) / math.fsum(weights)
    delta_shape = [x - center for x in shape]
    leverage = dot(weights, [x**2 for x in delta_shape])
    k = dot(weights, [x * v for x, v in zip(delta_shape, velocity)]) / leverage
    check("epoch-RV K1", k, validation["K1_rv_kms"])
    check("epoch-RV K1 uncertainty", 1.0 / math.sqrt(leverage), validation["K1_rv_err_kms"])
    for sign, field in ((1, "chi2_fixed_k_ast"), (-1, "chi2_node_flipped")):
        rest = [v - sign * validation["node_test_K1_kms"] * x for x, v in zip(shape, velocity)]
        gamma = dot(weights, rest) / math.fsum(weights)
        check(field, chi2([v - gamma for v in rest], sigma), validation[field])
    print(f"Epoch RVs: {len(valid)}/{validation['n_archive_epochs']} used. K1 = {k:.2f} km/s")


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
    verify_rv(results)
    checked = "canonical_physics.json and the canonical snapshot" if canonical_path else "the canonical snapshot"
    print(f"results.json matches {checked}.")


if __name__ == "__main__":
    main()
