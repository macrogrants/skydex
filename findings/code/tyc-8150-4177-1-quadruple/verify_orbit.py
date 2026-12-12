#!/usr/bin/env python3
"""Recompute two Gaia DR4 photocentre fits and the projected 2+2 hierarchy.

The adjacent results.json carries binned Gaia epoch astrometry and catalogue inputs.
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
            return chi_square(residuals, sigmas) + velocity_fit(data, elements(point))[1]
        return elements(minimize(objective, seed))

    sigmas = [math.hypot(s, cat[tag + "_jitter_mas"]) for s in formal]
    shape = refine(sigmas)
    coeff, residuals = orbit_fit(shape, sigmas)
    return shape, coeff, residuals


def velocity_fit(data, shape):
    """Fit the systemic velocity and two independent velocity coefficients."""
    if not data["valid_rvs"]:
        return None, 0
    times, velocities, errors = zip(*data["valid_rvs"])
    rows = []
    for time in times:
        x, y = kepler_xy(time, *shape)
        radius = math.hypot(x, y)
        rows.append([1, x / radius + shape[1], y / radius])
    coefficients, residuals = least_squares(rows, velocities, errors)
    return coefficients[0], chi_square(residuals, errors)


def measure(record):
    ref = record["reference_day_after_j2010"]
    metrics, catalogue = {}, {}
    for tag, data in record["components"].items():
        catalogue.update(data["catalogue"])
        shape, coeff, residuals = fit_component(data, tag, ref)
        metrics[tag + "_period_d"] = shape[0]
        metrics[tag + "_eccentricity"] = shape[1]
        metrics[tag + "_rms_mas"] = math.sqrt(math.fsum(r*r for r in residuals)/len(residuals))
        a, b, f, g = coeff[5:]
        metrics[tag + "_axis_mas"] = (math.hypot(a+g, b-f) + math.hypot(a-g, b+f))/2
        if data["valid_rvs"]:
            metrics[tag + "_gamma_kms"] = velocity_fit(data, shape)[0]

    def pair(field):
        return [catalogue[t + "_" + field] for t in "AB"]

    def difference(field):
        a, b = pair(field)
        return a - b

    weights = [1 / s**2 for s in pair("plx_error")]
    corrected = [p-b for p, b in zip(pair("parallax"), pair("bias"))]
    parallax = sum(w*p for w, p in zip(weights, corrected)) / sum(weights)
    separation = 3600 * math.hypot(difference("dec_deg"),
        difference("ra_deg") * math.cos(math.radians(sum(pair("dec_deg"))/2)))
    outer = separation * 1000 / parallax
    speed = 4.74047 * math.hypot(difference("pmra"), difference("pmdec")) / parallax
    metrics.update(distance_pc=1000/parallax, separation_arcsec=separation,
                   projected_au=outer, tangential_kms=speed,
                   parallax_offset_sigma=abs(corrected[0]-corrected[1])/math.hypot(*pair("plx_error")))
    for scenario, companion in record["Bb_mass_scenarios_msun"].items():
        masses = [catalogue["A_primary_msun"] + catalogue["Ab_msun"],
                  catalogue["B_primary_msun"] + companion]
        escape = 42.1219 * math.sqrt(sum(masses)/outer)
        metrics[scenario + "_escape_kms"] = escape
        metrics[scenario + "_max_delta_gamma_kms"] = math.sqrt(escape**2-speed**2)
        for tag, mass in zip("AB", masses):
            inner = (mass * (metrics[tag + "_period_d"] / 365.25)**2)**(1 / 3)
            for e in record["outer_eccentricities"]:
                critical = 2.8 * (sum(masses) / mass * (1 + e))**0.4 / (1 - e)**1.2
                metrics[f"{scenario}_{tag}_margin_{e}"] = outer / inner / critical
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path)
    args = parser.parse_args()
    raw = Path(__file__).with_name("results.json").read_bytes()
    if args.canonical and args.canonical.read_bytes() != raw:
        raise ValueError("Canonical record differs from results.json")
    record = json.loads(raw)
    measured = measure(record)
    if measured.keys() != record["expected"].keys():
        raise ValueError("Metric set differs")
    for name, value in measured.items():
        print(f"{name} = {value:.6f}")
        if not math.isclose(value, record["expected"][name], rel_tol=1e-6):
            raise ValueError(f"Mismatch for {name}")
    if min(v for k, v in measured.items() if "_margin_" in k) <= 1:
        raise ValueError("Projected hierarchy test failed")
    print("Projected tests passed. Three-dimensional binding remains unresolved.")


if __name__ == "__main__":
    main()
