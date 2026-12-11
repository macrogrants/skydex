#!/usr/bin/env python3
"""Recompute two Gaia DR4 photocentre fits and the projected 2+2 hierarchy.

The adjacent results.json carries binned Gaia epoch astrometry and catalogue
inputs. The refits start at the catalogue elements and let period, eccentricity
and periastron time vary. The rival models use the same observations and weights and include scan-angle
harmonics and astrometric jerk. The stability test assumes a prograde coplanar
outer orbit with semimajor axis equal to projected separation.
All calculations use the Python standard library.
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


def fit_component(data, tag, reference_day):
    cat = data["catalogue"]
    period = cat[f"{tag}_catalogue_period_d"]
    periastron = cat[f"{tag}_catalogue_t_peri_after_ref_d"] + reference_day
    seed = (0.0, cat[f"{tag}_catalogue_eccentricity"], 0.0)
    transits = data["transits"]
    base = [astrometry_row(row, reference_day) for row in transits]
    values, formal = [row[1] for row in transits], [row[2] for row in transits]

    def elements(point):
        log_ratio, e, phase_offset = point
        return period * math.exp(log_ratio), e, periastron + period * phase_offset

    def orbit_fit(shape, sigmas):
        rows = orbit_rows(transits, base, shape)
        return least_squares(rows, values, sigmas)

    def refine(sigmas):
        def objective(point):
            if not -2 < point[0] < 2 or not 0 <= point[1] < 0.97:
                return math.inf
            _, residuals = orbit_fit(elements(point), sigmas)
            return chi_square(residuals, sigmas)
        return elements(minimize(objective, seed))

    # As in the epoch review, estimate a common excess-noise term at the
    # formal-error orbit, then refit all models with those same weights.
    shape_formal = refine(formal)
    target = len(transits) - 12

    def weighted(jitter):
        return [math.hypot(sigma, jitter) for sigma in formal]

    def chi_at(jitter):
        sigmas = weighted(jitter)
        _, residuals = orbit_fit(shape_formal, sigmas)
        return chi_square(residuals, sigmas)

    low = high = 0.0
    if chi_at(0) > target:
        high = 5.0
        if chi_at(high) > target:
            raise ValueError(f"{tag}: excess noise exceeds the search interval")
        for _ in range(36):
            middle = (low + high) / 2
            if chi_at(middle) > target:
                low = middle
            else:
                high = middle
    jitter = (low + high) / 2
    sigmas = weighted(jitter)
    shape = refine(sigmas)
    coeff, residuals = orbit_fit(shape, sigmas)

    def rms(res):
        return math.sqrt(math.fsum(r * r for r in res) / len(res))

    def bic(chi, k):
        return chi + k * math.log(len(transits))

    orbit_bic = bic(chi_square(residuals, sigmas), 12)
    baseline_bics = {}
    for order, name in ((1, "five_parameter"), (2, "acceleration"), (3, "jerk")):
        design = [astrometry_row(row, reference_day, order) for row in transits]
        _, res = least_squares(design, values, sigmas)
        baseline_bics[name] = bic(chi_square(res, sigmas), len(design[0]))
        if order == 1:
            baseline_rms = rms(res)
    scan_rows = [row + scan_harmonics(transit[3]) for row, transit in zip(base, transits)]
    _, scan_residuals = least_squares(scan_rows, values, sigmas)
    scan_bic = bic(chi_square(scan_residuals, sigmas), len(scan_rows[0]))
    baseline_bics["scan_harmonics"] = scan_bic

    orbit_design = orbit_rows(transits, base, shape)
    combined = [row + scan_harmonics(transit[3]) for row, transit in zip(orbit_design, transits)]
    with_harmonics, _ = least_squares(combined, values, sigmas)
    metrics = {
        f"{tag}_refit_period_d": shape[0],
        f"{tag}_refit_eccentricity": shape[1],
        f"{tag}_refit_a0_mas": photocentre_axis(coeff[5:9]),
        f"{tag}_a0_with_harmonics_mas": photocentre_axis(with_harmonics[5:9]),
        f"{tag}_delta_bic_jerk_minus_orbit": baseline_bics["jerk"] - orbit_bic,
        f"{tag}_jitter_mas": jitter,
        f"{tag}_five_parameter_rms_mas": baseline_rms,
        f"{tag}_orbit_rms_mas": rms(residuals),
        f"{tag}_delta_bic_scan_minus_orbit": scan_bic - orbit_bic,
        f"{tag}_delta_bic_best_nonorbit_minus_orbit": min(baseline_bics.values()) - orbit_bic,
        f"{tag}_transit_count": len(transits),
    }
    return metrics, shape, coeff[5:9], residuals


def photocentre_axis(constants):
    a, b, f, g = constants
    return (math.hypot(a + g, b - f) + math.hypot(a - g, b + f)) / 2


def cross_talk(data, tag, own_shape, other_shape, jitter, reference_day):
    transits = data["transits"]
    base = [astrometry_row(row, reference_day) for row in transits]
    own = orbit_rows(transits, base, own_shape)
    other = orbit_rows(transits, base, other_shape)
    both = [left + right[5:] for left, right in zip(own, other)]
    values = [row[1] for row in transits]
    errors = [math.hypot(row[2], jitter) for row in transits]
    _, own_residuals = least_squares(own, values, errors)
    coeff, residuals = least_squares(both, values, errors)
    return {
        f"{tag}_cross_talk_delta_chi2": chi_square(own_residuals, errors) - chi_square(residuals, errors),
        f"{tag}_cross_talk_extra_a0_mas": photocentre_axis(coeff[9:13]),
    }


def hierarchy(record):
    a, b = (record["components"][tag]["catalogue"] for tag in ("A", "B"))
    pa, pb = (cat[f"{tag}_catalogue_parallax_mas"] - cat[f"{tag}_parallax_bias_mas"]
              for tag, cat in (("A", a), ("B", b)))
    wa, wb = (1 / cat[f"{tag}_parallax_error_mas"] ** 2 for tag, cat in (("A", a), ("B", b)))
    mean_parallax = (wa * pa + wb * pb) / (wa + wb)
    distance = 1000 / mean_parallax
    east = (b["B_ra_deg"] - a["A_ra_deg"]) * math.cos(math.radians(a["A_dec_deg"])) * 3600
    north = (b["B_dec_deg"] - a["A_dec_deg"]) * 3600
    separation = math.hypot(east, north)
    separation_au = separation * distance
    pm = math.hypot(a["A_pmra_mas_yr"] - b["B_pmra_mas_yr"],
                    a["A_pmdec_mas_yr"] - b["B_pmdec_mas_yr"])
    speed = 4.74047 * pm / mean_parallax
    output = {
        "A_corrected_parallax_mas": pa, "B_corrected_parallax_mas": pb,
        "parallax_difference_sigma": (pa - pb) / math.hypot(a["A_parallax_error_mas"],
                                                           b["B_parallax_error_mas"]),
        "distance_pc": distance, "distance_ly": distance * 3.261563777,
        "separation_arcsec": separation, "projected_separation_au": separation_au,
        "position_angle_deg": math.degrees(math.atan2(east, north)) % 360,
        "delta_pm_mas_yr": pm, "delta_v_tan_km_s": speed,
    }

    counts = record["control_cone"]
    area_ratio = (separation / (3600 * counts["control_radius_deg"])) ** 2
    for cut in ("parallax", "parallax_and_pm"):
        output[f"chance_alignment_{cut}"] = -math.expm1(-counts[f"{cut}_match_count"] * area_ratio)

    period_a = a["A_catalogue_period_d"] / 365.25
    period_b = b["B_catalogue_period_d"] / 365.25
    for scenario, masses in record["mass_scenarios"].items():
        mass_a = masses[f"{scenario}_Aa_msun"] + masses[f"{scenario}_Ab_msun"]
        mass_b = masses[f"{scenario}_Ba_msun"] + masses[f"{scenario}_Bb_msun"]
        mass = mass_a + mass_b
        escape = 42.122 * math.sqrt(mass / separation_au)
        output[f"{scenario}_total_msun"] = mass
        output[f"{scenario}_projected_escape_km_s"] = escape
        output[f"{scenario}_v_tan_over_v_esc"] = speed / escape
        output[f"{scenario}_outer_period_yr_if_a_eq_s"] = math.sqrt(separation_au ** 3 / mass)
        for tag, inner, other, period in (("A", mass_a, mass_b, period_a),
                                          ("B", mass_b, mass_a, period_b)):
            semimajor = (inner * period ** 2) ** (1 / 3)
            output[f"{scenario}_{tag}_inner_a_au"] = semimajor
            for e in (0.0, 0.5, 0.8, 0.9):
                # Prograde coplanar criterion with the projected separation as a_out.
                threshold = 2.8 * (1 + other / inner) ** 0.4 * (1 + e) ** 0.4 / (1 - e) ** 1.2
                output[f"{scenario}_{tag}_stability_e{round(10 * e):02d}"] = (
                    separation_au / semimajor / threshold
                )
    return output


def check_metrics(measured, expected):
    for name, value in measured.items():
        if not math.isclose(value, expected[name], rel_tol=0.001, abs_tol=0.001):
            raise ValueError(f"{name}: computed {value:.8g}, expected {expected[name]:.8g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path, help="verify against this canonical physics JSON")
    args = parser.parse_args()
    source = args.canonical or Path(__file__).with_name("results.json")
    with source.open(encoding="utf-8") as stream:
        record = json.load(stream)

    reference_day = record["reference_day_after_j2010"]
    fits = {}
    print("Pair   Gaia period (d)   Epoch refit (d)   ΔBIC glare   ΔBIC jerk   ΔBIC best rival")
    for tag, component in record["components"].items():
        metrics, shape, _, _ = fit_component(component, tag, reference_day)
        check_metrics(metrics, component["refit"])
        fits[tag] = (metrics, shape)
        period = component["catalogue"][f"{tag}_catalogue_period_d"]
        print(f"{tag:4} {period:16.1f} {shape[0]:17.2f} "
              f"{metrics[f'{tag}_delta_bic_scan_minus_orbit']:12.0f} "
              f"{metrics[f'{tag}_delta_bic_jerk_minus_orbit']:11.0f} "
              f"{metrics[f'{tag}_delta_bic_best_nonorbit_minus_orbit']:17.0f}")
    for tag, other in (("A", "B"), ("B", "A")):
        component = record["components"][tag]
        metrics, shape = fits[tag]
        cross = cross_talk(component, tag, shape, fits[other][1], metrics[f"{tag}_jitter_mas"], reference_day)
        check_metrics(cross, component["refit"])
        print(f"{tag}: a₀ {metrics[f'{tag}_refit_a0_mas']:.3f} mas, "
              f"with glare {metrics[f'{tag}_a0_with_harmonics_mas']:.3f} mas, "
              f"other orbit adds {cross[f'{tag}_cross_talk_extra_a0_mas']:.3f} mas")

    measured = hierarchy(record)
    check_metrics(measured, record["hierarchy"])
    escape_min = min(measured[f"{case}_projected_escape_km_s"] for case in record["mass_scenarios"])
    escape_max = max(measured[f"{case}_projected_escape_km_s"] for case in record["mass_scenarios"])
    print(f"Projected separation {measured['projected_separation_au']:.2f} au, "
          f"Δv_tan {measured['delta_v_tan_km_s']:.3f} km/s < "
          f"v_esc {escape_min:.2f}–{escape_max:.2f} km/s")
    for scenario in record["mass_scenarios"]:
        ratios = [min(measured[f"{scenario}_{tag}_stability_e{e:02d}"] for tag in ("A", "B"))
                  for e in (0, 5, 8, 9)]
        print(f"{scenario}: minimum Mardling–Aarseth margins at e_out = 0, 0.5, 0.8, 0.9: "
              f"{', '.join(f'{ratio:.2f}×' for ratio in ratios)}")


if __name__ == "__main__":
    main()
