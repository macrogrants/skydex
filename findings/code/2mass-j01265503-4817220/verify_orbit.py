#!/usr/bin/env python3
"""Refit Gaia DR4 transits and velocities and test the companion light budget.

The adjacent results.json carries the weighted Gaia transit means, the epoch
velocities, the SkyMapper control sample and the Montreal cooling grids.
The period search is local to the published Gaia solution. The jitter terms
are fixed at the values estimated from separate astrometry and velocity fits.
"""
import argparse
import json
from math import acos, atan2, cos, degrees, hypot, isclose, log10, radians, sin, sqrt, tau
from pathlib import Path
from random import Random
from statistics import median, pstdev


def check(condition, label):
    if not condition:
        raise ValueError(label)


def close(label, actual, expected, tolerance):
    check(isclose(actual, expected, rel_tol=0, abs_tol=tolerance),
          f"{label}: got {actual:.10g}, expected {expected:.10g} within {tolerance:g}")


def solve(matrix, rhs):
    """Solve the small weighted normal equations with partial pivoting."""
    rows = [list(row) + [value] for row, value in zip(matrix, rhs)]
    n = len(rows)
    for j in range(n):
        pivot = max(range(j, n), key=lambda i: abs(rows[i][j]))
        rows[j], rows[pivot] = rows[pivot], rows[j]
        rows[j] = [v / rows[j][j] for v in rows[j]]
        for i in range(j + 1, n):
            scale = rows[i][j]
            rows[i] = [a - scale * b for a, b in zip(rows[i], rows[j])]
    result = [0.0] * n
    for i in reversed(range(n)):
        result[i] = rows[i][-1] - sum(rows[i][j] * result[j] for j in range(i + 1, n))
    return result


def weighted_fit(design, values, errors):
    cols = list(zip(*(tuple(x / s for x in row) for row, s in zip(design, errors))))
    y = [v / s for v, s in zip(values, errors)]
    normal = [[sum(x * z for x, z in zip(a, b)) for b in cols] for a in cols]
    coeff = solve(normal, [sum(x * z for x, z in zip(a, y)) for a in cols])
    residuals = [v - sum(c * x for c, x in zip(coeff, row))
                 for v, row in zip(y, zip(*cols))]
    return coeff, sum(r * r for r in residuals), normal


def kepler(time, period, eccentricity, periastron):
    mean = (tau * (time - periastron) / period) % tau
    angle = mean
    for _ in range(6):
        angle -= (angle - eccentricity * sin(angle) - mean) / (1 - eccentricity * cos(angle))
    return angle


def orbit_problem(astrometry, velocities, ast_jitter, rv_jitter, harmonic_max=1):
    ast_base = []
    for time, _, _, theta, factor in astrometry:
        east, north = sin(theta), cos(theta)
        dt = (time - 2739.375) / 365.25
        harmonics = [value for k in range(2, harmonic_max + 1)
                     for value in (sin(k * theta), cos(k * theta))]
        ast_base.append([east, north, factor, east * dt, north * dt, *harmonics])
    ast_values = [row[1] for row in astrometry]
    ast_errors = [hypot(row[2], ast_jitter) for row in astrometry]
    rv_values = [row[1] for row in velocities]
    rv_errors = [hypot(row[2], rv_jitter) for row in velocities]

    def at(parameters):
        period, eccentricity, periastron = parameters
        if not (11.9 < period < 12.2 and 0 <= eccentricity < 0.6):
            return float("inf"), None
        root = sqrt(1 - eccentricity ** 2)
        ast_design = []
        for (time, *_), base in zip(astrometry, ast_base):
            angle = kepler(time, period, eccentricity, periastron)
            x, y = cos(angle) - eccentricity, root * sin(angle)
            east, north = base[:2]
            ast_design.append([*base, north * x, east * x, north * y, east * y])
        ast_coeff, ast_chi, ast_normal = weighted_fit(ast_design, ast_values, ast_errors)
        rv_design = []
        for time, *_ in velocities:
            angle = kepler(time, period, eccentricity, periastron)
            rate = tau / period / (1 - eccentricity * cos(angle))
            rv_design.append([1, -rate * sin(angle), rate * root * cos(angle)])
        rv_coeff, rv_chi, rv_normal = weighted_fit(rv_design, rv_values, rv_errors)
        return ast_chi + rv_chi, (ast_coeff, rv_coeff, ast_chi, rv_chi, ast_normal, rv_normal)

    return at


def minimize(problem):
    """Nelder–Mead in P, e and periastron time after solving the linear terms."""
    start = (12.04696, 0.01, 2740.565)
    steps = (0.001, 0.01, 0.5)
    vertices = [start] + [
        tuple(v + step * (i == j) for j, v in enumerate(start))
        for i, step in enumerate(steps)
    ]
    simplex = [(problem(point)[0], point) for point in vertices]

    def trial(center, worst, scale):
        point = tuple(c + scale * (c - w) for c, w in zip(center, worst))
        return problem(point)[0], point

    for _ in range(350):
        simplex.sort()
        if simplex[-1][0] - simplex[0][0] < 1e-10:
            return simplex[0][1]
        worst = simplex[-1][1]
        center = tuple(sum(axis) / 3 for axis in zip(*(x[1] for x in simplex[:3])))
        reflect = trial(center, worst, 1)
        if reflect < simplex[0]:
            simplex[-1] = min(reflect, trial(center, worst, 2))
        elif reflect < simplex[-2]:
            simplex[-1] = reflect
        else:
            contract = trial(center, worst, 0.5 if reflect < simplex[-1] else -0.5)
            if contract < min(reflect, simplex[-1]):
                simplex[-1] = contract
            else:
                best = simplex[0][1]
                simplex[1:] = [trial(best, point, -0.5) for _, point in simplex[1:]]
    raise ValueError("Local orbit fit failed to converge")


def photocentre(a, b, f, g):
    u = (a*a + b*b + f*f + g*g) / 2
    v = a*g - b*f
    a0 = sqrt(u + sqrt((u + v) * (u - v)))
    return a0, acos(v / a0 ** 2)


def covariance_factor(normal, start):
    """Cholesky factor of a selected block of the inverse normal matrix."""
    n = len(normal)
    covariance = [solve(normal, [int(i == j) for i in range(n)])[start:]
                  for j in range(start, n)]
    factor = [[0.0] * len(covariance) for _ in covariance]
    for i, row in enumerate(covariance):
        for j in range(i + 1):
            term = row[j] - sum(factor[i][k] * factor[j][k] for k in range(j))
            factor[i][j] = sqrt(term) if i == j else term / factor[j][j]
    return factor


def ratio_uncertainty(fit, values):
    ast_factor = covariance_factor(fit["ast_normal"], len(fit["ast_normal"]) - 4)
    rv_factor = covariance_factor(fit["rv_normal"], 1)
    rng = Random(20261211)

    def draw(mean, factor):
        normal = [rng.gauss(0, 1) for _ in mean]
        return [v + sum(z * weight for z, weight in zip(normal, row))
                for v, row in zip(mean, factor)]

    ratios = []
    for _ in range(4000):
        a0, inc = photocentre(*draw(fit["ti"], ast_factor))
        c, h = draw(fit["rv_ch"], rv_factor)
        plx = rng.gauss(values["parallax_corrected_mas"], hypot(0.017439948, 0.007))
        # The C and H basis is in (km/s) days. The P and e terms cancel
        # when converting the RV semiamplitude back to a1 sin(i).
        a1_mas = hypot(c, h) * 86400 / (149597870.7 * sin(inc)) * plx
        ratios.append(a0 / a1_mas)
    return median(ratios), pstdev(ratios)


def refit(inputs, values, harmonic_max=1):
    astrometry = inputs["gaia_transits"]
    velocities = [row[:3] for row in inputs["gaia_rv_epochs"] if row[3]]
    problem = orbit_problem(astrometry, velocities, values["ast_jitter_mas"],
                            values["rv_jitter_kms"], harmonic_max)
    period, ecc, tp = minimize(problem)
    _, (ast, rv, chi_ast, chi_rv, ast_normal, rv_normal) = problem((period, ecc, tp))
    a, b, f, g = ast[-4:]
    a0, inc = photocentre(a, b, f, g)
    sum_angle = atan2(b - f, a + g)
    diff_angle = atan2(-b - f, a - g)
    omega = (sum_angle + diff_angle) / 2
    if sum_angle < diff_angle:
        omega += tau / 2
    _, c, h = rv
    k = tau / period * hypot(c, h) / sqrt(1 - ecc**2)
    a1_km = k * period * 86400 * sqrt(1 - ecc**2) / (tau * sin(inc))
    a1_au = a1_km / 149597870.7
    ratio = a0 / (a1_au * values["parallax_corrected_mas"])
    phase_offset = (degrees(atan2(c, h) - omega) + 180) % 360 - 180
    return dict(period=period, eccentricity=ecc, tp=tp, a0=a0, inclination=degrees(inc),
                K=k, ratio=ratio, chi_ast=chi_ast, chi_rv=chi_rv, phase_offset=phase_offset,
                mass_function=(a1_au ** 3 / (period / 365.25) ** 2), ti=ast[-4:],
                rv_ch=rv[1:], ast_normal=ast_normal, rv_normal=rv_normal)


def sky_position(ti, angle, eccentricity):
    a, b, f, g = ti
    x, y = cos(angle) - eccentricity, sqrt(1 - eccentricity ** 2) * sin(angle)
    return b * x + g * y, a * x + f * y


def fit_sequence(points, at):
    x_mean = sum(x for x, _ in points) / len(points)
    y_mean = sum(y for _, y in points) / len(points)
    slope = (sum((x - x_mean) * (y - y_mean) for x, y in points)
             / sum((x - x_mean) ** 2 for x, _ in points))
    residuals = [y - y_mean - slope * (x - x_mean) for x, y in points]
    mid = median(residuals)
    scatter = 1.4826 * median(abs(r - mid) for r in residuals)
    return y_mean + slope * (at - x_mean), scatter


def photometry_checks(inputs, values):
    target = inputs["target_photometry"]
    control = inputs["control_photometry"]
    bands = ("G", "BP", "RP", "u", "v", "g", "r", "i", "J")
    dm = 5 * log10(100 / inputs["photometric_parallax_mas"][0])
    mk = target[1] - dm
    observed = [m - dm for m in target[3:]]
    model = []
    for i, band in enumerate(bands, 3):
        points = [(row[1] - offset, row[i] - offset)
                  for row in control if row[i] is not None
                  and (band not in "uvgri" or row[2] == 0)
                  for offset in [5 * log10(100 / row[0])]]
        model.append(fit_sequence(points, mk))

    for label, x, y in (("u_g", 6, 8), ("v_g", 7, 8), ("J_Ks", 11, 1)):
        points = [(row[1] - 5 * log10(100 / row[0]), row[x] - row[y])
                  for row in control if row[x] is not None and row[y] is not None
                  and (y == 1 or row[2] == 0)]
        expected, sigma = fit_sequence(points, mk)
        close(label, (target[x] - target[y] - expected) / sigma,
              values[f"{label}_residual_sigma"], 1e-6)
        close(f"{label} comparison sample", len(points), values[f"{label}_control_count"], 0)

    minima = []
    for atmosphere, mass, grid in inputs["cooling_grids"]:
        def chi(row):
            return sum(((m + 2.5 * log10(10 ** (-0.4 * dwarf) + 10 ** (-0.4 * wd))) / s) ** 2
                       for m, (dwarf, s), wd in zip(observed[:8], model[:8], row[1:9]))
        best = min(grid, key=chi)
        minima.append((atmosphere, mass, best[0], chi(best),
                       10 ** (-0.4 * (best[1] - observed[0])), best[9] + dm))
    for atmosphere, mass, temperature, chi2, beta, nuv in minima:
        tag = f"{atmosphere}_{mass.replace('.', 'p')}"
        for key, actual in (("temperature_k", temperature), ("chi2", chi2),
                            ("beta_G", beta), ("nuv_mag", nuv)):
            close(f"{tag} {key}", actual, values[f"{tag}_{key}"], 1e-6)
    return minima


def secondary_mass(primary, mass_function):
    low, high = 0.0, 2.0
    for _ in range(60):
        mass = (low + high) / 2
        if mass**3 / (primary + mass)**2 < mass_function:
            low = mass
        else:
            high = mass
    return (low + high) / 2


def verify(record):
    values, inputs = record["measurements"], record["inputs"]
    close("astrometry count", len(inputs["gaia_transits"]), values["transits_used"], 0)
    close("RV count", sum(row[3] for row in inputs["gaia_rv_epochs"]), values["rv_valid"], 0)
    close("control count", len(inputs["control_photometry"]), values["control_count"], 0)
    nominal = refit(inputs, values)
    for label, key, tolerance in (
        ("period", "joint_period_days", 0.000003),
        ("a0", "joint_a0_mas", 0.00003),
        ("inclination", "joint_inclination_deg", 0.003),
        ("K", "joint_K_kms", 0.002),
        ("ratio", "ratio_a0_a1_median", 0.0005),
        ("chi_ast", "joint_chi2_ast", 0.002),
        ("chi_rv", "joint_chi2_rv", 0.002),
        ("phase_offset", "rv_minus_ast_omega_deg", 0.02),
        ("mass_function", "mass_function_true_msun", 0.0005),
    ):
        close(label, nominal[label], values[key], tolerance)
    mc_ratio, mc_sd = ratio_uncertainty(nominal, values)
    close("covariance Monte Carlo median", mc_ratio, values["ratio_a0_a1_median"], 0.001)
    close("covariance Monte Carlo standard deviation", mc_sd, values["ratio_a0_a1_sd"], 0.001)
    close("dark-companion discrepancy", (1 - mc_ratio) / mc_sd,
          values["ratio_sigma_below_one"], 0.45)
    harmonics = []
    for k in (3, 5):
        fit = refit(inputs, values, k)
        close(f"scan angle through k={k}", fit["ratio"], values[f"scan_k{k}_ratio"], 0.0001)
        close(f"scan angle k={k} chi-square gain", nominal["chi_ast"] - fit["chi_ast"],
              values[f"scan_k{k}_delta_chi2"], 0.002)
        check(abs(fit["ratio"] - nominal["ratio"]) < values["ratio_a0_a1_sd"],
              "Scan harmonics shift the light budget")
        harmonics.append(fit["ratio"])

    photometry = photometry_checks(inputs, values)
    beta_low, beta_high = sorted((min(row[4] for row in photometry), max(row[4] for row in photometry)))
    da_nuv = [row[5] for row in photometry if row[0] == "DA"]
    close("DA NUV lower bound", min(da_nuv), values["da_nuv_bright_mag"], 0.005)
    close("DA NUV upper bound", max(da_nuv), values["da_nuv_faint_mag"], 0.005)
    check(min(da_nuv) <= values["galex_nuv_mag"] <= max(da_nuv), "GALEX does not match the predicted NUV")
    for tag in ("esa", "ks"):
        primary = values[f"{tag}_primary_msun"]
        secondary = secondary_mass(primary, nominal["mass_function"])
        beta = (1 - nominal["ratio"]) * secondary / (primary + secondary)
        close(f"{tag} secondary mass", secondary, values[f"{tag}_secondary_msun"], 0.001)
        close(f"{tag} dynamical G light fraction", beta, values[f"{tag}_beta_G"], 0.0005)
        check(beta_low <= beta <= beta_high, f"{tag} dynamical and optical G light fractions disagree")

    for tag in ("esa", "flame"):
        mk_system = round(values["target_absolute_ks_mag"], 4)
        flux = 10 ** (0.4 * (mk_system - values[f"{tag}_single_rival_ks_mag"]))
        close(f"{tag} single M dwarf Ks flux", flux, values[f"{tag}_single_rival_flux_factor"], 1e-6)
        pair_ratio = 1 - values[f"{tag}_pair_light_fraction"] / values[f"{tag}_pair_mass_fraction"]
        close(f"{tag} M-dwarf pair discrepancy", (values["ratio_a0_a1_median"] - pair_ratio) / values["ratio_a0_a1_sd"],
              values[f"{tag}_pair_discrepancy_sigma"], 1e-6)

    print(f"Gaia joint fit: {nominal['period']:.5f} d, K={nominal['K']:.2f} km/s, "
          f"a0/a1={nominal['ratio']:.5f}; independent covariance draw {mc_ratio:.5f} ± {mc_sd:.5f}")
    print(f"Verified reported a0/a1={values['ratio_a0_a1_median']:.3f} ± {values['ratio_a0_a1_sd']:.3f}; "
          f"scan-angle refits {harmonics[0]:.3f}, {harmonics[1]:.3f}")
    print(f"Optical fits: {min(row[2] for row in photometry):,.0f}–{max(row[2] for row in photometry):,.0f} K, "
          f"G fraction {beta_low:.3f}–{beta_high:.3f}; DA NUV {min(da_nuv):.2f}–{max(da_nuv):.2f}, "
          f"GALEX {values['galex_nuv_mag']:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path, help="Also compare against the canonical JSON")
    args = parser.parse_args()
    try:
        record = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
        if args.canonical:
            canonical = json.loads(args.canonical.read_text(encoding="utf-8"))
            check(record == canonical, "Public and canonical records differ")
        verify(record)
    except (OSError, ValueError, KeyError, ArithmeticError) as exc:
        parser.exit(1, f"Verification failed: {exc}\n")
    print("OK: verified orbit, scan-angle invariance and three-way light budget")


if __name__ == "__main__":
    main()
