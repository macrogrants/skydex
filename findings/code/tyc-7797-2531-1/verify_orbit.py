"""Replay the Gaia DR4 orbit at supplied nonlinear coordinates, with no dependencies.

The input contains binned observations, profiled orbital coordinates, the accepted
grid, and separate physical and deletion fit summaries. This checks the linear
fits and mass conversions. It does not repeat the nonlinear searches or survey
queries. All times are days from J2010.0 TCB.
"""
import json
from math import (acos, atan2, cos, degrees, fsum, hypot, log, pi, sin, sqrt)
from pathlib import Path
from statistics import median

D = json.loads(Path(__file__).with_name("results.json").read_text())
AU_DAY = 1731.45683681  # km/s
A = D["ast"]
V = D["rv"]
T0 = (min(t[0] for t in A+V) + max(t[0] for t in A+V))/2
SA = [hypot(r[2], D["jitter"]["ast_mas"]) for r in A]
SV = [hypot(r[2], D["jitter"]["rv_kms"]) for r in V]
BASE = [[sin(th), cos(th), pf, sin(th)*(t-T0)/365.25, cos(th)*(t-T0)/365.25]
        for t, _, _, th, pf in A]


def dot(x, y):
    return fsum(a*b for a, b in zip(x, y))


def fit(rows, obs, sigma):
    """Weighted least squares by modified Gram-Schmidt QR."""
    cols = [[x/s for x, s in zip(col, sigma)] for col in zip(*rows)]
    y = [r[1]/s for r, s in zip(obs, sigma)]
    n = len(cols)
    upper = [[0.0]*n for _ in cols]
    beta = []
    for i, col in enumerate(cols):
        upper[i][i] = hypot(*col)
        unit = [x/upper[i][i] for x in col]
        beta.append(dot(unit, y))
        for j in range(i+1, n):
            k = upper[i][j] = dot(unit, cols[j])
            cols[j] = [x-k*u for x, u in zip(cols[j], unit)]
    for i in reversed(range(n)):
        beta[i] = (beta[i]-dot(upper[i][i+1:], beta[i+1:]))/upper[i][i]
    return beta, fsum(((dot(row, beta)-r[1])/s)**2
                      for row, r, s in zip(rows, obs, sigma))


def basis(t, orbit):
    p, e, tp = orbit
    n = 2*pi/p
    m = (n*(t-tp)+pi) % (2*pi)-pi
    E = m + (0.85*e if m >= 0 else -0.85*e)
    for _ in range(40):
        step = (E-e*sin(E)-m)/(1-e*cos(E))
        E -= step
        if abs(step) < 1e-14:
            break
    rate = AU_DAY*n/(1-e*cos(E))
    q = sqrt(1-e*e)
    return cos(E)-e, q*sin(E), -rate*sin(E), rate*q*cos(E)


def sky(orbit):
    rows = []
    for row, obs in zip(BASE, A):
        x, y, _, _ = basis(obs[0], orbit)
        s, c = row[:2]
        rows.append(row + [c*x, s*x, c*y, s*y])
    coeff, chi = fit(rows, A, SA)
    a, b, f, g = coeff[5:]
    u, v = (a*a+b*b+f*f+g*g)/2, a*g-b*f
    axis = sqrt(u+sqrt(max(0, u*u-v*v)))
    omega = (atan2(b-f, a+g)+atan2(-b-f, a-g))/2
    return chi, axis, acos(v/axis**2), omega, coeff[2]-D["bias_mas"]


def joint(orbit):
    chi, axis, inc, _, _ = sky(orbit)
    coeff, rvchi = fit([[1, *basis(t, orbit)[2:]] for t, *_ in V], V, SV)
    a1 = hypot(*coeff[1:])/sin(inc)
    return chi+rvchi, a1**3/(orbit[0]/365.25)**2, rvchi


def prediction():
    orbit = D["sky"]
    _, axis, inc, omega, parallax = sky(orbit)
    scale = axis*sin(inc)/parallax

    def shape(t):
        dx, dy = basis(t, orbit)[2:]
        return scale*(dx*sin(omega)+dy*cos(omega))

    def branch(sign):
        obs = [(t, v-sign*shape(t)) for t, v, _ in V]
        (gamma,), chi = fit([[1]]*len(V), obs, SV)
        return chi, lambda t: gamma+sign*shape(t)
    return min((branch(1), branch(-1)), key=lambda pair: pair[0])


def mass(f, host):
    lo, hi = 0, f+2*host
    for _ in range(70):
        m = (lo+hi)/2
        if m**3 < f*(host+m)**2:
            lo = m
        else:
            hi = m
    return hi


def verify():
    expected = D["checks"]
    def check(key, value, places=2):
        got = round(value, places)
        if got != expected[key]:
            raise ValueError(f"{key} gave {got}, expected {expected[key]}")
        print(key, got)

    chi, _, rvchi = joint(D["joint"])
    _, axis, inc, _, _ = sky(D["joint"])
    check("joint_chi2", chi, 5)
    check("period_d", D["joint"][0], 0)
    check("eccentricity", D["joint"][1], 3)
    check("inclination_deg", degrees(inc), 1)
    check("photocentre_mas", axis)
    check("RV_chi2", rvchi, 1)
    check("predicted_RV_chi2", prediction()[0], 1)
    check("constant_RV_chi2", fit([[1]]*len(V), V, SV)[1], 0)
    ar = [row + [r*((t-T0)/365.25)**i for i in range(2, 5) for r in row[:2]]
          for row, (t, *_) in zip(BASE, A)]
    vr = [[((t-T0)/365.25)**i for i in range(5)] for t, *_ in V]
    null = fit(ar, A, SA)[1] + fit(vr, V, SV)[1]
    check("delta_BIC", null-chi+(16-15)*log(len(A)+len(V)), 1)
    profile = [(o[0], joint(o)[0]) for o in D["profile"]]
    best = min(x for _, x in profile)
    allowed = [p for p, x in profile if x-best <= 9]
    check("first_day", min(allowed), 0)
    check("last_day", max(allowed), 0)
    check("end_delta_chi2", profile[-1][1]-best, 1)
    cells = [joint(o) for o in D["accepted_grid"]]
    check("accepted", sum(x-best <= 9 for x, _, _ in cells), 0)
    floor = min(f for x, f, _ in cells if x-best <= 9)
    check("free_floor_0.8", mass(floor, 0.8))
    check("free_floor_1.0", mass(floor, 1.0))
    host = round(median(D["host_estimates_solar"]), 2)
    check("host_median", host)
    physical = [(x, a**3/(p/365.25)**2) for p, a, rho, x in D["physical"] if 0 < rho <= 1]
    low, f = min(physical)
    check("physical_best", mass(f, host))
    check("physical_floor", mass(min(f for x, f in physical if x-low <= 9), host))
    for label in ("loto", "loo_rv"):
        values = [m for t, m in D[label+"_day_mass"]]
        check(label+"_min", min(values))
        check(label+"_max", max(values))
    check("unflagged_count", sum(round(t, 2) not in D["flagged_days"] for t, *_ in V), 0)
    for key, m in zip(("unflagged_floor", "truncated_floor"), D["subset_floors_solar_at_unit_host"]):
        check(key, m)
    print("All checks match at published precision.")


if __name__ == "__main__":
    verify()
