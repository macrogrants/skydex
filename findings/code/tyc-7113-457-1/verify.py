#!/usr/bin/env python3
"""Recompute the page's numbers from data.json. Python standard library only."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "data.json")))
TAU = 2 * math.pi


def solve(matrix, vector):
    """Gaussian elimination with partial pivoting."""
    n = len(vector)
    rows = [list(matrix[i]) + [vector[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(col + 1, n):
            factor = rows[r][col] / rows[col][col]
            for k in range(col, n + 1):
                rows[r][k] -= factor * rows[col][k]
    out = [0.0] * n
    for i in reversed(range(n)):
        out[i] = (rows[i][n] - sum(rows[i][k] * out[k] for k in range(i + 1, n))) / rows[i][i]
    return out


def fit(times, values, weights, period, harmonic):
    """Weighted fit of a constant plus one sinusoid. Returns coefficients and residuals."""
    basis = [(1.0, math.cos(TAU * harmonic * t / period), math.sin(TAU * harmonic * t / period))
             for t in times]
    normal = [[sum(w * w * b[i] * b[j] for b, w in zip(basis, weights)) for j in range(3)]
              for i in range(3)]
    rhs = [sum(w * w * b[i] * y for b, w, y in zip(basis, weights, values)) for i in range(3)]
    coeff = solve(normal, rhs)
    resid = [y - sum(c * x for c, x in zip(coeff, b)) for b, y in zip(basis, values)]
    return coeff, resid


def variance(values):
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def dark_mass(giant, mass_function):
    """Companion mass from m^3 / (giant + m)^2 = mass_function, on a 0.001 grid."""
    grid = [0.5 + 0.001 * k for k in range(4500)]
    return min(grid, key=lambda m: abs(m ** 3 / (giant + m) ** 2 - mass_function))


def weighted_mean(rows):
    weights = [1 / r[2] ** 2 for r in rows]
    mean = sum(w * r[1] for w, r in zip(weights, rows)) / sum(weights)
    return mean, sum(weights) ** -0.5


# 1. The giant's velocity orbit.
t, v, e = zip(*DATA["rv"]["rows"])
w = [1 / s for s in e]


def rv_chi2(period):
    return sum((r / s) ** 2 for r, s in zip(fit(t, v, w, period, 1)[1], e))


P = min((230 + 0.01 * k for k in range(200)), key=rv_chi2)
c, _ = fit(t, v, w, P, 1)
K = math.hypot(c[1], c[2])
print(f"Giant's velocity: period {P:.2f} d, half-range {K:.2f} km/s, "
      f"chi2 {rv_chi2(P):.1f} for {len(t)} points (circular fit)")

# 2. The giant's brightness.
tg, g, _ = zip(*DATA["gaia_g"]["rows"])
ones = [1.0] * len(g)
frequencies = [1 / 900 + (1 / 20 - 1 / 900) * k / 19999 for k in range(20000)]
P2 = 1 / min(frequencies, key=lambda f: sum(r * r for r in fit(tg, g, ones, 1 / f, 1)[1]))
_, rg = fit(tg, g, ones, P2, 1)
explained = 100 * (1 - variance(rg) / variance(g))
print(f"Gaia brightness: best period {P2:.1f} d (half the orbit is {P / 2:.1f}), "
      f"explains {explained:.0f}% of the variance")
c2, _ = fit(tg, g, ones, P, 2)
half_mag = math.hypot(c2[1], c2[2])
half_flux = 100 * (10 ** (0.4 * half_mag) - 1)
print(f"Tidal stretching: half-range {half_mag:.4f} mag = {half_flux:.1f}% in flux "
      f"(full range {200 * half_mag:.1f}% if magnitudes are read as percent)")

# 3. Do the faintest moments fall where the stars line up?
steps = [P * k / 19999 for k in range(20000)]
vm = [c[1] * math.cos(TAU * p / P) + c[2] * math.sin(TAU * p / P) for p in steps]
gm = [c2[1] * math.cos(2 * TAU * p / P) + c2[2] * math.sin(2 * TAU * p / P) for p in steps]
lined_up = [steps[i] for i in range(len(steps) - 1) if (vm[i] > 0) != (vm[i + 1] > 0)]
faintest = [steps[i] for i in range(1, len(steps) - 1) if gm[i] > gm[i - 1] and gm[i] > gm[i + 1]]
print("Stars lined up on days", [round(x, 1) for x in lined_up],
      "; faintest on days", [round(x, 1) for x in faintest])

# 4. The eclipse.
h, y, _ = zip(*DATA["tess_fold"]["rows"])
inside = [yy for hh, yy in zip(h, y) if abs(hh) < 0.5]
outside = [yy for hh, yy in zip(h, y) if 2 < abs(hh) < 4]
depth = sum(outside) / len(outside) - sum(inside) / len(inside)
print(f"Eclipse: {depth:.2f} ppt deep, every {DATA['tess_period_days']:.7f} d")

# 5. Companion mass if it gives no light, against the giant's mass.
#    1.072 is our mass function from the photocentre orbit and bias-corrected parallax.
MASS_FUNCTION = 1.072
masses = {giant: dark_mass(giant, MASS_FUNCTION) for giant in (0.826, 1.0, 1.3, 1.58, 1.91, 2.0)}
for giant, companion in masses.items():
    note = {0.826: "  <- ESA's giant, our first headline",
            1.58: "  <- Jayasinghe's giant (Gaia DR4 parameters)"}.get(giant, "")
    print(f"Companion mass for a {giant} solar-mass giant: {companion:.2f}{note}")

# 6. First-order tidal half-range for a giant of 61.8 solar radii (Jayasinghe's DR4 radius),
#    inclination 65.2 deg, limb darkening 0.70, gravity darkening 0.08 at 0.67 micron, 4050 K.
#    Morris & Naftilan (1993) leading term; no correction for a nearly lobe-filling star.
x = 14388.0 / (0.67 * 4050)
tau = 0.08 * x / (1 - math.exp(-x))
alpha = 0.15 * (15 + 0.70) * (1 + tau) / (3 - 0.70)
predicted = {}
for giant in (0.826, 1.58):
    companion = masses[giant]
    axis = 215.03 * ((giant + companion) * (P / 365.25) ** 2) ** (1 / 3)
    predicted[giant] = 100 * alpha * companion / giant * (61.8 / axis) ** 3 \
        * math.sin(math.radians(65.2)) ** 2
    print(f"First-order tidal half-range for a {giant} solar-mass giant: "
          f"{predicted[giant]:.1f}% (measured {half_flux:.1f}%)")

# 7. Do the eclipse positions agree with their own error bars?
positions = [r for r in DATA["eclipse_position"]["rows"] if r[0] != 8]
mean, mean_err = weighted_mean(positions)
chi2 = sum(((r[1] - mean) / r[2]) ** 2 for r in positions)
early, early_err = weighted_mean([r for r in positions if r[0] < 100])
late, late_err = weighted_mean([r for r in positions if r[0] >= 100])
plain = sum(r[1] for r in positions) / len(positions)
scatter = math.sqrt(sum((r[1] - plain) ** 2 for r in positions) / (len(positions) - 1))
print(f"Eclipse positions: chi2 {chi2:.0f} for {len(positions) - 1} degrees of freedom about "
      f"the mean; sectors 7 to 88 {early:+.2f} +/- {early_err:.2f} arcsec, sectors 108 to 110 "
      f"{late:+.2f} +/- {late_err:.2f} arcsec; scatter between sectors {scatter:.1f} arcsec")

checks = [
    (P, 231.03, 0.011), (K, 33.07, 0.01), (P2, 115.5, 0.1), (explained, 96, 1),
    (half_flux, 3.1, 0.1), (depth, 2.76, 0.01), (masses[0.826], 2.09, 0.006),
    (masses[1.58], 2.70, 0.006), (predicted[0.826], 6.2, 0.2), (predicted[1.58], 2.9, 0.2),
    (len(positions), 7, 0), (chi2, 162, 1), (early, 2.90, 0.01), (late, -1.31, 0.01),
    (scatter, 2.2, 0.1),
]
if any(abs(value - expected) > tolerance for value, expected, tolerance in checks):
    raise SystemExit("A recomputed number differs from the page")
print("All recomputed numbers match the page")
