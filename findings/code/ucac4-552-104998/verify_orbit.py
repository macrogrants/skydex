"""Gaia DR4 1823363391258033792. Run with Python 3.9 or newer."""
import json
from math import atan2, cos, degrees, hypot, log10, radians, sin, sqrt, tau
from pathlib import Path
from statistics import mean, median, variance


def fit(rows):
    """Weighted linear fit. Each row contains predictors, response and error."""
    n = len(rows[0][0])
    matrix = [[sum(x[i] * v[j] / s**2 for x, y, s in rows for v in [x + [y]])
               for j in range(n + 1)] for i in range(n)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda j: abs(matrix[j][i]))
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        matrix[i] = [a / matrix[i][i] for a in matrix[i]]
        for j in range(n):
            if j != i:
                matrix[j] = [a - matrix[j][i] * b for a, b in zip(matrix[j], matrix[i])]
    beta = [row[-1] for row in matrix]
    residual = [y - sum(a*b for a, b in zip(x, beta)) for x, y, s in rows]
    return beta, residual, sum((r / row[2])**2 for r, row in zip(residual, rows))


def check(key, value, reference):
    if abs(value - reference) <= 1e-8:
        return
    raise ValueError(f"{key}: {value} differs from {reference}")


def calculate():
    data = json.loads(Path(__file__).with_name("results.json").read_text())
    orbit = data["spectroscopy"]
    period, e, epoch = (orbit[k] for k in ("P", "e", "T0"))

    # Fix P, e and periastron time. Recover K and omega from the velocities.
    rows = []
    for t, velocity, error in data["RV"]:
        m = tau * (t - epoch) / period
        E = m
        for _ in range(10):
            E -= (E - e*sin(E) - m) / (1 - e*cos(E))
        nu = atan2(sqrt(1-e*e)*sin(E), cos(E)-e)
        rows.append(([1, cos(nu), sin(nu)], velocity, error))
    (_, a, b), _, chi = fit(rows)
    K, omega = hypot(a, b), atan2(-b, a)
    check("K", K, orbit["K"])
    check("omega", degrees(omega) % 360, orbit["omega"])
    check("RV chi squared", chi, orbit["chi2"])
    f = 1.0361e-7 * period * K**3 * (1-e*e)**1.5
    check("mass function", f, orbit["f_spec"])
    lo, hi = 0, 10
    for _ in range(80):
        mass = (lo + hi) / 2
        if mass**3 / (mass + data["primary_mass"])**2 < f:
            lo = mass
        else:
            hi = mass
    check("edge-on mass", mass, data["edge_on_mass"])

    # Relative millimagnitudes. Add robust scatter in quadrature.
    scale = median(y for t, y, s in data["G"])
    mags = [(t, -2500*log10(y/scale), 1085.7*s/y) for t, y, s in data["G"]]
    mid = median(y for t, y, s in mags)
    scatter = 1.4826 * median(abs(y-mid) for t, y, s in mags)
    kept = [(t, y, hypot(s, scatter)) for t, y, s in mags
            if abs(y-mid) < 6*max(scatter, 0.1)]
    center = mean(t for t, y, s in kept)
    phases = [((t-epoch)/period) % 1 for t, y, s in kept]
    rows = [([1, (t-center)/1000, cos(2*tau*p), sin(2*tau*p),
              cos(tau*p), sin(tau*p)], y, s) for p, (t, y, s) in zip(phases, kept)]
    _, _, null = fit([(x[:2], y, s) for x, y, s in rows])
    (offset, slope, c, d), _, chi = fit([(x[:4], y, s) for x, y, s in rows])
    amp = hypot(c, d)
    check("amplitude", amp, data["half_period"]["semi_amplitude_mmag"])
    check("delta chi squared", null-chi, data["half_period"]["delta_chi2"])

    # Superior conjunction at true longitude 270 degrees for the giant.
    nu = radians(270) - omega
    E = atan2(sqrt(1-e*e)*sin(nu), e+cos(nu))
    conjunction = ((E-e*sin(E))/tau) % 1
    inside = [abs((p-conjunction+0.5) % 1 - 0.5) < 0.02 for p in phases]
    check("count", sum(inside), data["eclipse"]["n_in"])
    _, residual, _ = fit(rows)
    for values, key in [([y for x, y, s in rows], "mean"), (residual, "resid")]:
        on, off = [[y for y, flag in zip(values, inside) if flag == state]
                   for state in (True, False)]
        dip = mean(on)-mean(off)
        check(key, dip, data["eclipse"][key+"_in_minus_out_mmag"])
        if key == "mean":
            check("standard error", sqrt(variance(on)/len(on)+variance(off)/len(off)),
                  data["eclipse"]["se_mmag"])
    print(f"K = {K:.5f} km/s, f = {f:.6f}, M2 = {mass:.2f} solar masses")
    print(f"P/2 = {period/2:.4f} d, semi-amplitude = {amp:.1f} mmag, delta chi2 = {null-chi:.4f}")
    print(f"Residual dip = {dip:.4f} mmag. All values agree within 1e-8.")
    points = sorted((p, y-offset-slope*x[1]) for p, (x, y, s) in zip(phases, rows))
    curve = [(j/200, c*cos(2*tau*j/200)+d*sin(2*tau*j/200)) for j in range(201)]
    return points, curve, conjunction


if __name__ == "__main__":
    calculate()
