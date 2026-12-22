"""Recompute eclipse depths, mass, BIC and light-time fits from reduced data."""
import json
import math
from pathlib import Path
from statistics import mean, median

data = json.loads(Path(__file__).with_name("results.json").read_text())


def depths():
    # Alternate windows from the half-period search, with a common local baseline.
    ep = data["ephemerides"]["single"]
    outside, even, odd = [], [], []
    for time, flux in data["qlp_btjd_relative_ppt"]:
        cycle = (time - ep["t0"]) / ep["period"]
        distance = abs(cycle - round(cycle)) * ep["period"] / ep["duration"]
        if 1 < distance < 3:
            outside.append(flux)
        if distance < 0.5:
            (odd if round(cycle) % 2 else even).append(flux)
    return [round(median(outside) - mean(group), 2) for group in (odd, even)]


def regression(x, y, errors):
    """Weighted line and residuals. Used twice to project out nuisance terms."""
    weights = [s**-2 for s in errors]

    def center(a):
        return sum(w * v for w, v in zip(weights, a)) / sum(weights)

    mx, my = center(x), center(y)
    norm = sum(w * (u - mx)**2 for w, u in zip(weights, x))
    slope = sum(w * (u - mx) * (v - my) for w, u, v in zip(weights, x, y)) / norm
    intercept = my - slope * mx
    return intercept, slope, [v - intercept - slope*u for u, v in zip(x, y)]


def basis(time, period, e, peri):
    n = math.tau / period
    m = n * (time - peri)
    E = m
    for _ in range(20):
        step = (E - e*math.sin(E) - m) / (1 - e*math.cos(E))
        E -= step
        if abs(step) < 1e-13:
            break
    q = math.sqrt(1 - e*e)
    speed = n * 1731.45683681 / (1 - e*math.cos(E))
    return (math.cos(E) - e, q*math.sin(E),
            -speed*math.sin(E), speed*q*math.cos(E))


def displacement(elements):
    times, velocities, errors = zip(*data["rv_j2010_days_kms_error"])
    _, _, dx, dy = zip(*(basis(t, *elements) for t in times))
    _, b, r = regression(dx, velocities, errors)
    _, a, u = regression(dx, dy, errors)
    h = regression(u, r, errors)[1]
    c = b - a*h

    def light_minutes(btjd):
        x, y, _, _ = basis(btjd + 1802.5, *elements)
        return (c*x + h*y) * 499.004784 / 60

    return light_minutes, math.hypot(c, h)


def timing():
    times, shifts, errors = zip(*data["sector_btjd_shift_min_error"].values())
    _, slope, residual = regression(times, shifts, errors)
    chi = sum((r/s)**2 for r, s in zip(residual, errors))

    def fit(elements):
        delay, projected_au = displacement(elements)
        intercept, trend, u = regression(times, list(map(delay, times)), errors)
        norm = sum((v/s)**2 for v, s in zip(u, errors))
        scale = sum(v*r/s**2 for v, r, s in zip(u, residual, errors)) / norm
        error = norm**-0.5
        snr = abs(scale) / error
        return scale, snr, chi - snr**2, delay, intercept, trend, error, projected_au

    grid = data["joint_grid_delta_chi2_le_4"]
    fits = [fit(row[:3]) for row in grid]
    scales, sigmas, chis = zip(*(row[:3] for row in fits))
    expected = [round(median(-mass/row[i] for row in grid), 2)
                for mass, i in [(1.85, 4), (0.8, 3)]]
    result = dict(scale=round(median(scales), 2), sigma=round(median(sigmas), 1),
                  linear_chi2=round(chi, 1), delay_chi2=round(median(chis), 1),
                  expected=expected)
    # The sector shifts are in minutes relative to the box-search ephemeris.
    period = data["ephemerides"]["double"]["period"]
    center = sum(t/s**2 for t,s in zip(times, errors)) / sum(s**-2 for s in errors)
    slope_err = sum(((t-center)/s)**2 for t,s in zip(times, errors))**-0.5
    result["period_days"] = [round(period*(1+slope/1440), 7),
                             round(period*slope_err/1440, 7)]
    result["bend_minutes"] = bend()
    for key in ("orbit", "common_geometry"):
        orbit = data[key]
        scale, _, _, _, _, _, error, projected = fit([orbit[k] for k in ("P", "e", "Tp")])
        # Use the RV amplitude with the astrometric inclination for the free fit.
        axis = (projected / math.sin(math.radians(orbit["inc_deg"]))
                if key == "orbit" else orbit["a1_au"])
        f = axis**3 / (orbit["P"]/365.25)**2
        mass = companion_mass(f, 1.5)
        result[str(round(orbit["P"])) + "_days"] = dict(
            scale=round(scale, 2), error=round(error, 2),
            expected=round(-1.5/mass, 2), M2_solar=round(mass, 2))
        if key == "common_geometry":
            result["M2_solar"] = round(mass, 2)
    # Recover each sample's mass function from its companion mass at 0.8 solar.
    functions = [m**3/(0.8+m)**2 for _, _, _, m, _ in grid]
    result["expected_at_2p68"] = round(median(
        -2.68/companion_mass(f, 2.68) for f in functions), 1)

    # Pointwise median after subtracting each orbit's linear trend at the sector dates.
    def curve(t):
        return median(s*(f(t) - a - b*t) for s, _, _, f, a, b, _, _ in fits)
    return result, list(zip(times, residual, errors)), curve


def bend():
    """Compare inverse-variance season means at their weighted dates."""
    rows = data["sector_btjd_shift_min_error"]
    seasons = []
    for pair in [("s10", "s11"), ("s37", "s38"), ("s64", "s65")]:
        t, y, err = zip(*(rows[k] for k in pair))
        weights = [s**-2 for s in err]
        means = [sum(v*w for v,w in zip(col, weights))/sum(weights) for col in (t,y)]
        seasons.append((*means, sum(weights)**-0.5))
    dates, shifts, errors = zip(*seasons)
    fraction = (dates[1]-dates[0])/(dates[2]-dates[0])
    coefficients = (fraction-1, 1, -fraction)
    offset = sum(c*y for c,y in zip(coefficients, shifts))
    error = math.hypot(*(c*s for c,s in zip(coefficients, errors)))
    return [round(offset, 1), round(error, 1)]


def companion_mass(f, host):
    lo, hi = 0, 10
    for _ in range(60):
        mass = (lo + hi)/2
        if mass**3 / (host + mass)**2 < f:
            lo = mass
        else:
            hi = mass
    return mass


def verify():
    result, _, _ = timing()
    orbit = data["orbit"]
    null = data["polynomial"]
    n = data["n_ast"] + len(data["rv_j2010_days_kms_error"])
    delta = null["chi2"] - orbit["chi2"] + (null["k"] - 15)*math.log(n)
    g = data["gaia_G"]
    primary, secondary = depths()
    result.update(primary_ppt=primary, secondary_ppt=secondary,
                  G_sigma=round(g["depth_ppt"]/g["err_ppt"], 1),
                  delta_BIC=round(delta, 1), chi2=[round(orbit["chi2"], 1), round(null["chi2"], 1)],
                  fewer_parameters=null["k"]-15,
                  sector37_delta_chi2=round(data["difference_image_fits"]["s37"]["dchi2_at_target"], 1))
    print(json.dumps(result, sort_keys=True))
    if result != data["reference"]:
        raise SystemExit("Mismatch with published precision")
    print("All reference values reproduced.")


if __name__ == "__main__":
    verify()
