#!/usr/bin/env python3
"""Refit HD 34855 and its wide companion from Gaia DR4 epoch data.

The adjacent results.json contains the binned along-scan data, epoch velocities,
catalogue inputs and reference results. Only the Python standard library is used.
"""

import argparse
import json
import math
from pathlib import Path


def least_squares(rows, values, sigmas):
    """Return the coefficients and observed-minus-model residuals."""
    columns = zip(*rows)
    basis, triangular = [], []
    for column in columns:
        vector = [value / sigma for value, sigma in zip(column, sigmas)]
        projections = []
        for unit in basis:
            projection = math.fsum(x * q for x, q in zip(vector, unit))
            projections.append(projection)
            vector = [x - projection * q for x, q in zip(vector, unit)]
        norm = math.sqrt(math.fsum(x * x for x in vector))
        if norm < 1e-12:
            raise ValueError("Rank-deficient astrometric fit")
        triangular.append(projections + [norm])
        basis.append([x / norm for x in vector])

    weighted = [y / sigma for y, sigma in zip(values, sigmas)]
    coeff = [math.fsum(y * q for y, q in zip(weighted, unit)) for unit in basis]
    for i in reversed(range(len(coeff))):
        tail = math.fsum(triangular[j][i] * coeff[j] for j in range(i + 1, len(coeff)))
        coeff[i] = (coeff[i] - tail) / triangular[i][i]
    return coeff, [y - math.fsum(c * v for c, v in zip(coeff, row))
                   for row, y in zip(rows, values)]


def chi_square(residuals, sigmas):
    return math.fsum((r / s) ** 2 for r, s in zip(residuals, sigmas))


def kepler_xy(time, period, eccentricity, periastron):
    mean = math.remainder(math.tau * (time - periastron) / period, math.tau)
    anomaly = mean + eccentricity * math.sin(mean)
    for _ in range(40):
        step = (anomaly - eccentricity * math.sin(anomaly) - mean) / (
            1 - eccentricity * math.cos(anomaly)
        )
        anomaly -= step
        if abs(step) < 1e-12:
            return (math.cos(anomaly) - eccentricity,
                    math.sqrt(1 - eccentricity ** 2) * math.sin(anomaly))
    raise ValueError("Kepler solver did not converge")


def astrometry_row(transit, reference_day, order=1):
    time, _, _, scan, parallax_factor = transit
    east, north = math.sin(scan), math.cos(scan)
    dt = (time - reference_day) / 365.25
    row = [east, north, parallax_factor, east * dt, north * dt]
    for power in range(2, order + 1):
        factor = dt ** power / math.factorial(power)
        row.extend((east * factor, north * factor))
    return row


def scan_harmonics(scan):
    return [component(k * scan) for k in range(2, 6) for component in (math.cos, math.sin)]


def orbit_rows(transits, base, shape):
    rows = []
    for transit, row in zip(transits, base):
        x, y = kepler_xy(transit[0], *shape)
        east, north = row[:2]
        # Thiele–Innes order A, B, F, G gives north A X + F Y and east B X + G Y.
        rows.append(row + [north * x, east * x, north * y, east * y])
    return rows


def minimize(objective, seed):
    """Three-dimensional Nelder–Mead around the published orbit."""
    def vertex(point):
        return objective(point), point

    simplex = [vertex(seed)]
    for index, step in enumerate((0.012, 0.04, 0.04)):
        point = list(seed)
        point[index] += step
        simplex.append(vertex(tuple(point)))

    for _ in range(350):
        simplex.sort()
        best = simplex[0]
        if max(abs(x - y) for _, point in simplex for x, y in zip(best[1], point)) < 1e-9:
            return best[1]
        worst = simplex[-1]
        center = tuple(math.fsum(coords) / 3 for coords in zip(*(point for _, point in simplex[:3])))

        def trial(scale):
            return vertex(tuple(c + scale * (c - w) for c, w in zip(center, worst[1])))

        reflected = trial(1)
        if reflected < best:
            simplex[-1] = min(reflected, trial(2))
        elif reflected < simplex[-2]:
            simplex[-1] = reflected
        else:
            contracted = trial(0.5 if reflected < worst else -0.5)
            if contracted < min(reflected, worst):
                simplex[-1] = contracted
            else:
                simplex = [best] + [
                    vertex(tuple((a + b) / 2 for a, b in zip(best[1], point)))
                    for _, point in simplex[1:]
                ]
    raise ValueError("Orbital refit did not converge")


def fit_jitter(fit_chi, dof):
    """Find the additive noise that brings chi-square to the stated dof."""
    if fit_chi(0) <= dof:
        return 0.0
    low, high = 0.0, 20.0
    if fit_chi(high) > dof:
        raise ValueError("Excess noise exceeds search interval")
    for _ in range(40):
        middle = (low + high) / 2
        if fit_chi(middle) > dof:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def fit_astrometry(transits, catalogue_shape, reference_day):
    period, eccentricity, periastron = catalogue_shape
    base = [astrometry_row(row, reference_day) for row in transits]
    values, formal = zip(*[(row[1], row[2]) for row in transits])

    def refine(sigmas):
        def shape(point):
            log_ratio, e, phase = point
            return period * math.exp(log_ratio), e, periastron + period * phase

        def objective(point):
            if not -0.7 < point[0] < 0.7 or not 0 <= point[1] < 0.97:
                return math.inf
            _, res = least_squares(orbit_rows(transits, base, shape(point)), values, sigmas)
            return chi_square(res, sigmas)

        return shape(minimize(objective, (0.0, eccentricity, 0.0)))

    formal_shape = refine(formal)
    formal_design = orbit_rows(transits, base, formal_shape)

    def weights(jitter):
        return [math.hypot(sigma, jitter) for sigma in formal]

    def fixed_chi(jitter):
        sigmas = weights(jitter)
        _, res = least_squares(formal_design, values, sigmas)
        return chi_square(res, sigmas)

    count = len(transits)
    jitter = fit_jitter(fixed_chi, count - 12)
    sigmas = weights(jitter)
    shape = refine(sigmas)
    coeff, residuals = least_squares(orbit_rows(transits, base, shape), values, sigmas)
    jerk_harmonic = [astrometry_row(row, reference_day, 3) + scan_harmonics(row[3])
                     for row in transits]
    _, null_res = least_squares(jerk_harmonic, values, sigmas)
    a, b, f, g = coeff[5:]
    plus, minus = math.hypot(a + g, b - f), math.hypot(a - g, b + f)
    metrics = dict(
        transit_count=count, period_d=shape[0], eccentricity=shape[1],
        photocentre_mas=(plus + minus) / 2,
        inclination_deg=math.degrees(math.acos((plus - minus) / (plus + minus))),
        jitter_mas=jitter,
        delta_bic_jerk_harmonics=(chi_square(null_res, sigmas) -
                                chi_square(residuals, sigmas) + 5 * math.log(count)),
    )
    return metrics, shape, coeff, [r / s for r, s in zip(residuals, sigmas)]


def valid_rvs(epochs):
    return [row[:3] for row in epochs if row[3] and None not in row[:3] and row[2] > 0]


def radial_velocity_fit(epochs, shape):
    times, velocity, formal = zip(*valid_rvs(epochs))
    e = shape[1]
    design = []
    for time in times:
        x, y = kepler_xy(time, *shape)
        radius = math.hypot(x, y)
        design.append([1.0, x / radius + e, -y / radius])

    def fit(jitter):
        sigmas = [math.hypot(sigma, jitter) for sigma in formal]
        coeff, res = least_squares(design, velocity, sigmas)
        return coeff, chi_square(res, sigmas)

    jitter = fit_jitter(lambda j: fit(j)[1], len(times) - 3)
    (gamma, k_cos, k_sin), _ = fit(jitter)
    _, constant_res = least_squares([[1.0]] * len(times), velocity, formal)
    return dict(A_rv_count=len(times), A_rv_k_km_s=math.hypot(k_cos, k_sin),
                A_rv_omega_deg=math.degrees(math.atan2(k_sin, k_cos)) % 360,
                A_rv_gamma_km_s=gamma, A_rv_jitter_km_s=jitter,
                A_rv_delta_chi2_formal=chi_square(constant_res, formal) - fit(0)[1])


def geometry(a, b):
    ra1, dec1, ra2, dec2 = map(math.radians, (a["ra_deg"], a["dec_deg"], b["ra_deg"], b["dec_deg"]))
    dra, ddec = ra2 - ra1, dec2 - dec1
    angle = 2 * math.asin(math.sqrt(math.sin(ddec / 2) ** 2 +
                                   math.cos(dec1) * math.cos(dec2) * math.sin(dra / 2) ** 2))
    east = math.sin(dra) * math.cos(dec2)
    north = math.cos(dec1) * math.sin(dec2) - math.sin(dec1) * math.cos(dec2) * math.cos(dra)
    return math.degrees(angle) * 3600, math.degrees(math.atan2(east, north)) % 360


def hierarchy(a, b, fields, fit_a, fit_b, rv):
    pa, pb = (star["parallax_mas"] - star["parallax_bias_mas"] for star in (a, b))
    wa, wb = (1 / star["parallax_error_mas"] ** 2 for star in (a, b))
    mean = (wa * pa + wb * pb) / (wa + wb)
    distance = 1000 / mean
    dmu = math.hypot(a["pmra_mas_yr"] - b["pmra_mas_yr"], a["pmdec_mas_yr"] - b["pmdec_mas_yr"])
    separation, position_angle = geometry(a, b)
    projected_au = separation * distance
    speed = 4.74047 * dmu / mean
    # The dark-companion approximation equates the photocentre and primary orbit.
    period_a, period_b = (fit["period_d"] / 365.25 for fit in (fit_a, fit_b))
    primary_orbit_au = fit_a["photocentre_mas"] / pa
    mass_function = primary_orbit_au ** 3 / period_a ** 2
    companion = a["primary_mass_msun"]
    for _ in range(100):
        companion = (mass_function * (a["primary_mass_msun"] + companion) ** 2) ** (1 / 3)
    ma = a["primary_mass_msun"] + companion
    mb_low = b["primary_mass_msun"] + b["dark_companion_mass_msun"]
    mb_high = b["primary_mass_msun"] + b["companion_upper_msun"]
    escape = 42.122 * math.sqrt((ma + mb_low) / projected_au)
    au_km = 149597870.7
    k_edge_on = (math.tau * primary_orbit_au * au_km /
                 (fit_a["period_d"] * 86400 * math.sqrt(1 - fit_a["eccentricity"] ** 2)))
    inclination = 180 - math.degrees(math.asin(rv["A_rv_k_km_s"] / k_edge_on))
    match_count = sum(sid not in (a["source_id"], b["source_id"]) and abs(plx - pa) < 1
                      and math.hypot(pmra - a["pmra_mas_yr"], pmdec - a["pmdec_mas_yr"]) < 10
                      for sid, plx, pmra, pmdec in fields)
    metrics = dict(
        distance_pc=distance, distance_ly=distance * 3.261563777,
        A_corrected_parallax_mas=pa, B_corrected_parallax_mas=pb,
        separation_arcsec=separation, B_position_angle_deg=position_angle,
        projected_separation_au=projected_au, delta_pm_mas_yr=dmu,
        delta_v_tan_km_s=speed, projected_escape_km_s=escape, v_tan_over_escape=speed / escape,
        A_dark_companion_min_msun=companion, A_rv_implied_inclination_deg=inclination,
        A_rv_inclination_offset_sigma=abs(inclination - a["inclination_deg"]) / a["inclination_error_deg"],
        field_source_count=len(fields), field_match_count=match_count,
        chance_alignment_upper=-math.expm1(-(match_count + 1) * (separation / 3600) ** 2),
    )
    for tag, mass, other, period in (("A", ma, mb_low, period_a), ("B", mb_high, ma, period_b)):
        inner_au = (mass * period ** 2) ** (1 / 3)
        metrics[f"{tag}_relative_semimajor_au"] = inner_au
        for e in (0.0, 0.5, 0.9):
            # Prograde coplanar case with a_out set to the projected separation.
            threshold = 2.8 * (1 + other / mass) ** 0.4 * (1 + e) ** 0.4 / (1 - e) ** 1.2
            metrics[f"{tag}_stability_at_e{round(10 * e):02d}"] = projected_au / inner_au / threshold
    return metrics


def calculate(record):
    a, b = (record["components"][tag] for tag in ("A", "B"))
    reference = record["reference_day_after_j2010"]
    fit_a = fit_astrometry(a["transits"], a["catalogue_shape"], reference)
    fit_b_all = fit_astrometry(b["transits"], b["catalogue_shape"], reference)

    def spike_angle(row):
        return (math.degrees(row[3]) - record["A_pa_from_B_deg"] + 180) % 360 - 180

    outliers = [row for row, r in zip(b["transits"], fit_b_all[3]) if abs(r) > 5]
    if len(outliers) != 1 or abs(abs(spike_angle(outliers[0])) - 90) >= 2:
        raise ValueError("Expected one >5-sigma residual at diffraction-spike geometry")
    outlier = outliers[0]
    b_clean = [row for row in b["transits"] if row != outlier]
    b_glare = [row for row in b["transits"] if abs(abs(spike_angle(row)) - 90) >= 30]
    fit_b_clean = fit_astrometry(b_clean, b["catalogue_shape"], reference)
    fit_b_glare = fit_astrometry(b_glare, b["catalogue_shape"], reference)
    fits = dict(A=fit_a, B_all=fit_b_all, B_clean=fit_b_clean, B_glare=fit_b_glare)
    metrics = {f"{tag}_{key}": value for tag, fit in fits.items() for key, value in fit[0].items()}
    rv = radial_velocity_fit(a["rv_epochs"], fit_a[1])
    metrics.update(rv)
    metrics.update(B_rv_count=len(b["rv_epochs"]), B_rv_valid_count=len(valid_rvs(b["rv_epochs"])),
                   B_spike_psi_deg=spike_angle(outlier), B_spike_time_d=outlier[0],
                   B_spike_residual_sigma=fit_b_all[3][b["transits"].index(outlier)])
    catalogue_a, catalogue_b = ({key.removeprefix(f"{tag}_input_"): value for key, value in star["catalogue"].items()}
                                for tag, star in (("A", a), ("B", b)))
    metrics.update(hierarchy(catalogue_a, catalogue_b, record["local_field"],
                             fit_a[0], fit_b_clean[0], rv))
    return metrics, fits, b_clean


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path, help="compare the adjacent result with this canonical JSON")
    args = parser.parse_args()
    record = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    if args.canonical and json.loads(args.canonical.read_text(encoding="utf-8")) != record:
        raise SystemExit("Canonical and public records differ")

    measured, _, _ = calculate(record)
    expected = record["measurements"]
    if measured.keys() != expected.keys():
        raise SystemExit("Measured and expected quantities differ")
    for name, value in measured.items():
        if not math.isclose(value, expected[name], rel_tol=0.001, abs_tol=1e-5):
            raise SystemExit(f"{name}: computed {value:.8g}, expected {expected[name]:.8g}")

    for tag in ("A", "B_all", "B_clean", "B_glare"):
        print(f"{tag:7s} {measured[f'{tag}_transit_count']:2d} transits, "
              f"P = {measured[f'{tag}_period_d']:.2f} d, "
              f"ΔBIC (jerk + harmonics minus orbit) = {measured[f'{tag}_delta_bic_jerk_harmonics']:.1f}")
    print(f"B removed transit: ψ = {measured['B_spike_psi_deg']:.1f}°")
    print(f"A RV fit ({measured['A_rv_count']} epochs): K = {measured['A_rv_k_km_s']:.2f} km/s, "
          f"i = {measured['A_rv_implied_inclination_deg']:.1f}°")
    print(f"Δv_tan = {measured['delta_v_tan_km_s']:.2f} < "
          f"v_esc, projected = {measured['projected_escape_km_s']:.2f} km/s")
    print(f"Mardling–Aarseth margins at e_out = 0.9 with a_out set to the projected separation: "
          f"{measured['A_stability_at_e09']:.2f}× (A), {measured['B_stability_at_e09']:.2f}× (B)")
    print("OK: verified " + ("canonical and public records" if args.canonical else "public record"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
