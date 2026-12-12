"""Recalculate the local orbit, transit omissions, clipping and velocity tests.

The blind search, competing minima, bootstrap percentiles and joint elements
are supplied. Each Gauss-Newton step solves the linear parameters anew.
"""
import json
from math import atan2, cos, sin, radians, sqrt, tau, pi, isclose
from pathlib import Path
from statistics import median

data = json.loads(Path(__file__).with_name("results.json").read_text())
best = data["best"]


def check(label, value, reference, tol=1e-6):
    if not isclose(value, reference, rel_tol=0, abs_tol=tol):
        raise ValueError(f"{label}: {value} differs from {reference}")


def transits(limit=float("inf")):
    for group in data["ccd"]:
        center = median(row[1] for row in group)
        scatter = max(median(r[2] for r in group),
                      1.4826 * median(abs(r[1]-center) for r in group))
        kept = [r for r in group if abs(r[1]-center) <= limit * scatter]
        weights = [r[2]**-2 for r in kept]
        total = sum(weights)

        def mean(i, func=float):
            return sum(w*func(r[i]) for w, r in zip(weights, kept))/total

        yield (mean(0), mean(1), total**-0.5, atan2(mean(3, sin), mean(3, cos)),
               kept[0][4], len(kept))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def linear(rows, values):
    """Least squares via pivoted elimination on the small normal equations."""
    cols = list(zip(*rows))
    matrix = [[dot(x, y) for y in cols] + [dot(x, values)] for x in cols]
    for i in range(len(cols)):
        j = max(range(i, len(cols)), key=lambda k: abs(matrix[k][i]))
        matrix[i], matrix[j] = matrix[j], matrix[i]
        pivot = matrix[i] = [v/matrix[i][i] for v in matrix[i]]
        for j, row in enumerate(matrix):
            if j != i:
                matrix[j] = [x-row[i]*y for x, y in zip(row, pivot)]
    return [row[-1] for row in matrix]


def anomaly(t, period, e, epoch):
    m = tau*((t-epoch)/period % 1)
    u = pi
    for _ in range(30):
        delta = (u-e*sin(u)-m)/(1-e*cos(u))
        u -= delta
        if abs(delta) < 1e-13:
            return u
    raise ArithmeticError("Kepler equation")


def fit(obs, params):
    rows, values = [], []
    for t, y, error, angle, factor, _ in obs:
        s, c = sin(angle), cos(angle)
        dt = (t-2740.7564891130187)/365.25
        row = [s, c, factor, dt*s, dt*c]
        if params:
            u = anomaly(t, *params)
            e = params[1]
            x, z = cos(u)-e, sqrt(1-e*e)*sin(u)
            row.extend([x*c, x*s, z*c, z*s])
        else:
            for k in range(2, 6):
                row.extend([cos(k*angle), sin(k*angle)])
        rows.append([v/error for v in row])
        values.append(y/error)
    coeff = linear(rows, values)
    residuals = [y-dot(row, coeff) for y, row in zip(values, rows)]
    return dot(residuals, residuals), coeff, residuals


def elements(sol):
    return [sol[k] for k in ("P", "e", "T0")]


def refit(obs, reference):
    p = elements(best)
    for _ in range(30):
        score, _, residuals = fit(obs, p)
        derivatives = []
        for i, h in enumerate((1e-5, 1e-6, 1e-5)):
            shifted = p.copy()
            shifted[i] += h
            plus = fit(obs, shifted)[2]
            shifted[i] -= 2*h
            minus = fit(obs, shifted)[2]
            derivatives.append([(a-b)/(2*h) for a, b in zip(plus, minus)])
        step = linear(zip(*derivatives), residuals)
        trial = [a-b for a, b in zip(p, step)]
        if fit(obs, trial)[0] >= score:
            break
        p = trial
        if max(map(abs, step)) < 1e-8:
            break
    score, coeff, _ = fit(obs, p)
    a, b, f, g = coeff[5:]
    u = (a*a+b*b+f*f+g*g)/2
    axis = sqrt(u+sqrt(u*u-(a*g-b*f)**2))
    function = (axis/(coeff[2]-data["parallax_bias"]))**3/(p[0]/365.25)**2
    low, high = 0, 100
    for _ in range(70):
        mass = (low+high)/2
        if mass**3/(data["host_mass"]+mass)**2 < function:
            low = mass
        else:
            high = mass
    for key, value in zip(("P", "e", "chi2", "a0", "m2_dark"), (*p[:2], score, axis, mass)):
        check(key, value, reference[key], 0.0002)
    return p[0], mass


def velocity(t, sol):
    e, w = sol["e"], radians(sol["omega"])
    u = anomaly(t, *elements(sol))
    nu = atan2(sqrt(1-e*e)*sin(u), cos(u)-e)
    axis = sol["a0"]/(sol["plx"]-data["parallax_bias"])
    k = tau*axis*sin(radians(sol["inc"]))*149597870.7/(86400*sol["P"]*sqrt(1-e*e))
    return k*(cos(nu+w)+e*cos(w))


def ratio(rv):
    rows = [[1/s, velocity(t, best)/s] for t, _, s in rv]
    gamma, scale = linear(rows, [v/s for _, v, s in rv])
    x, y = zip(*rows)
    error = (dot(y, y)-dot(x, y)**2/dot(x, x))**-0.5
    return gamma, scale, error


def joint_score(sol, obs, rv):
    # Remove the orbit and solve only position and proper motion.
    w, node, inc = map(radians, (sol["omega"], sol["node"], sol["inc"]))
    rows, values = [], []
    for t, y, s, angle, pf, _ in obs:
        u = anomaly(t, *elements(sol))
        x, z = cos(u)-sol["e"], sqrt(1-sol["e"]**2)*sin(u)
        along = ((x*cos(w)-z*sin(w))*cos(angle-node)
                 + (x*sin(w)+z*cos(w))*cos(inc)*sin(angle-node))
        dt = (t-2740)/365.25
        rows.append([sin(angle)/s, cos(angle)/s, dt*sin(angle)/s, dt*cos(angle)/s])
        values.append((y-pf*sol["plx"]-sol["a0"]*along)/s)
    b = linear(rows, values)
    return (sum((v-dot(row, b))**2 for v, row in zip(values, rows))
            + sum(((v-sol["gamma"]-velocity(t, sol))/s)**2 for t, v, s in rv))


def main():
    obs, rv = list(transits()), data["rv"]
    check("transits", len(obs), 52)
    check("valid velocities", len(rv), 9)
    period, mass = refit(obs, best)
    check("published period", round(period, 2), 191.03)
    check("published mass", round(mass, 2), 2.40)
    omissions = []
    check("scan harmonics", fit(obs, None)[0], data["scan_chi2"])
    half = data["half_year"]
    check("alias", fit(obs, elements(half))[0]-best["chi2"], half["dchi2_vs_best"])
    check("omissions", len(data["omit_transit"]), len(obs))
    for i, sol in enumerate(data["omit_transit"]):
        check("date", obs[i][0], sol["dropped_t_days"])
        omissions.append(refit(obs[:i]+obs[i+1:], sol))
        if sol["period_flipped"] or sol["dchi2_rival"] <= 0:
            raise ValueError("Competing period")
    periods, masses = zip(*omissions)
    for values, bounds in ((periods, (190.70, 191.21)), (masses, (2.28, 2.75))):
        check("minimum", round(min(values), 2), bounds[0])
        check("maximum", round(max(values), 2), bounds[1])
    for limit, target, sol in zip((3, 2.5), (2.35, 2.31), data["clipping"]):
        subset = list(transits(limit))
        check("CCD count", sum(r[-1] for r in subset), 460-sol["ccd_dropped"])
        check("clipped mass", round(refit(subset, sol)[1], 2), target)
    for key, value in zip(("gamma", "a1_over_a0", "kappa_err"), ratio(rv)):
        check(key, value, data["fixed_rv"][key])
    ratios = [ratio(rv[:i]+rv[i+1:])[1] for i in range(len(rv))]
    for value, expected in zip((min(ratios), max(ratios)), data["omit_rv"]):
        check("RV omission", value, expected)
    joint = data["joint"]
    base = joint_score(joint, obs, rv)
    check("joint", base, joint["chi2_total"])
    for point in data["lamost"]:
        check("prediction", joint["gamma"]+velocity(point["t"], joint),
              point["pred_from_gaia_joint_dark"])
        augmented = rv+[[point["t"], point["rv"], point["err"]]]
        change = joint_score(point["joint_dark_with_point"], obs, augmented)-base
        check("LAMOST", change, point["delta_chi2_total_from_adding_point"])
    print("PASS  52 transit omissions, CCD clipping, alias, scan harmonics, RVs and LAMOST")
    print("No drift at reported precision.")


if __name__ == "__main__":
    main()
