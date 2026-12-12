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
            return chi_square(residuals, sigmas)
        return elements(minimize(objective, seed))

    sigmas = [math.hypot(s, cat[tag + "_jitter_mas"]) for s in formal]
    shape = refine(sigmas)
    coeff, residuals = orbit_fit(shape, sigmas)
    jerk = [astrometry_row(row, reference_day, 3) for row in transits]
    _, null = least_squares(jerk, values, sigmas)
    delta = chi_square(null, sigmas) - chi_square(residuals, sigmas) - 3 * math.log(len(base))
    return shape, coeff, residuals, delta


def measure(record):
    ref = record["reference_day_after_j2010"]
    metrics, catalogue = {}, {}
    for tag, data in record["components"].items():
        catalogue.update(data["catalogue"])
        kept = [row for row in data["transits"] if row[0] > record["cut_day"]]
        if len(data["transits"]) - len(kept) != 3:
            raise ValueError("Expected three early transits")
        full = fit_component(data, tag, ref)
        cut = fit_component(dict(data, transits=kept), tag, ref)
        metrics[tag + "_period_d"] = full[0][0]
        metrics[tag + "_delta_bic"] = cut[3]

    def pair(field):
        return [catalogue[t + "_" + field] for t in "AB"]

    def difference(field):
        a, b = pair(field)
        return a - b

    weights = [1 / s**2 for s in pair("plx_error")]
    parallax = sum(w * (p - b) for w, p, b in zip(
        weights, pair("parallax"), pair("bias"))) / sum(weights)
    separation = 3600 * math.hypot(difference("dec_deg"),
        difference("ra_deg") * math.cos(math.radians(catalogue["A_dec_deg"])))
    outer = separation * 1000 / parallax
    masses = pair("total_mass_msun")
    metrics.update(distance_pc=1000 / parallax, separation_arcsec=separation,
                   tangential_kms=4.74047 * math.hypot(difference("pmra"), difference("pmdec")) / parallax,
                   escape_kms=42.122 * math.sqrt(sum(masses) / outer))

    # Coplanar Mardling–Aarseth test for each inner binary, using ESA periods.
    e = record["outer_eccentricity"]
    for tag, mass, period in zip("AB", masses, pair("catalogue_period_d")):
        inner = (mass * (period / 365.25)**2)**(1 / 3)
        critical = 2.8 * (sum(masses) / mass * (1 + e))**0.4 / (1 - e)**1.2
        metrics[tag + "_margin"] = outer / inner / critical
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path)
    args = parser.parse_args()
    record = json.loads(Path(__file__).with_name("results.json").read_text())
    if args.canonical and json.loads(args.canonical.read_text()) != record:
        raise ValueError("Canonical record differs from results.json")
    measured = measure(record)
    for name, value in measured.items():
        print(f"{name} = {value:.6f}")
        if not math.isclose(value, record["expected"][name], rel_tol=1e-6):
            raise ValueError(f"Mismatch for {name}")
    if measured["tangential_kms"] >= measured["escape_kms"] or min(
            measured[t + "_margin"] for t in "AB") <= 1:
        raise ValueError("Projected hierarchy test failed")


if __name__ == "__main__":
    main()
