"""Orbit, companion mass and tests for Gaia DR4 2579907518071813120.  Needs numpy and scipy; run with no arguments (one to two minutes, four processes).

Inputs, in this folder: gaia_transits.csv (38 Gaia DR4 transits: along-scan position in mas from RA 18.744445872, Dec 10.175300415) and velocities.csv.  Output: results.json."""
import csv, json, os, time
from multiprocessing import Pool
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__)); T0 = 2017.5; TWO_PI = 2 * np.pi; KMS = 4.740470463533349; EMAX = .985
JITTER = .02                    # mas, added to every transit error
ZERO_POINT = (-.065, .012)      # mas, Gaia parallax zero point and its uncertainty
G_MAG, A_G = 11.5715, .20       # brightness and extinction of the system
APOGEE_ERR = .3                 # km/s, allows for a different velocity zero point
STAR = (1.15, .09)              # adopted mass of the visible star, solar masses; covers the three estimates below
STAR_ESTIMATES = {"Gaia mass table": (1.109, .080), "brightness and APOGEE temperature": (1.13, .076), "brightness and Gaia temperature": (1.21, .083)}
WD_MAX = 1.38                   # about the heaviest a white dwarf can be
M_G = np.array([[2.4, .7], [2.0, 1.4], [1.75, 1.9], [1.5, 2.6], [1.3, 3.3], [1.13, 4.0], [1.06, 4.4], [1.0, 4.7], [.9, 5.5], [.77, 6.5], [.66, 7.5], [.52, 9.], [.3, 11.], [.12, 14.]])   # ordinary dwarfs: mass, absolute G


def read(name):
    with open(os.path.join(HERE, name)) as f: return list(csv.DictReader(f))


def eccentric(M, e):
    M = (M + np.pi) % TWO_PI - np.pi; E = M + .85 * e * np.sign(np.sin(M))
    for _ in range(12):
        f = E - e * np.sin(E) - M; d = 1 - e * np.cos(E); s = f / d; E = E - np.clip(s / (1 - .5 * s * e * np.sin(E) / d), -1., 1.)
    return E


class Data:
    def __init__(self, g, v):
        a = np.radians([float(r["scan_angle_deg"]) for r in g]); self.sn, self.cs = np.sin(a), np.cos(a); f = lambda k: np.array([float(r[k]) for r in g])
        self.t, self.pf, self.y, self.w = f("t_yr") - T0, f("parallax_factor"), f("position_mas"), 1 / np.hypot(f("error_mas"), JITTER)
        self.F = np.column_stack([self.sn, self.cs, self.sn * self.t, self.cs * self.t]) * self.w[:, None]; self.Q = np.linalg.qr(self.F)[0]
        self.tv = np.array([float(r["t_yr"]) for r in v]) - T0; self.v = np.array([float(r["velocity_kms"]) for r in v]); self.wv = 1 / np.array([max(float(r["error_kms"]), APOGEE_ERR if "APOGEE" in r["source"] else 0) for r in v])
    def flat(self, r): return r - self.Q @ (self.Q.T @ r)              # removes position and proper motion
    def level(self, r): return r - self.wv * (self.wv @ r) / (self.wv @ self.wv) if len(self.v) else r


def share(mass, n, plx):
    """Companion's part of the light: n equal ordinary stars of this total mass (0: dark; -m: dark object plus one star of mass m)."""
    if n == 0: return 0.
    k, m = (n, mass / n) if n > 0 else (1, -n); return k * 10 ** (-.4 * (np.interp(-np.log(m), -np.log(M_G[:, 0]), M_G[:, 1]) - (G_MAG - A_G + 5 * np.log10(plx) - 10)))


def orbit(q, M1, n):
    P, e, ci, plx, M2 = np.exp(q[0]), EMAX / (1 + np.exp(-q[1])), np.tanh(q[3]), np.exp(q[6]), np.exp(q[8]); a1 = (M2 ** 3 / (M1 + M2) ** 2 * P * P) ** (1 / 3); return P, e, q[2], ci, q[4], q[5], plx, q[7], M2, a1, share(M2, n, plx)


def path(q, t, M1, n=0):
    P, e, tp, ci, w, O, plx, zp, M2, a1, l = orbit(q, M1, n); E = eccentric(TWO_PI * (t - tp) / P, e); x, y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E); a0 = plx * a1 * (1 - l * (M1 + M2) / M2); cw, sw, cO, sO = np.cos(w), np.sin(w), np.cos(O), np.sin(O)
    return a0 * ((cw * sO + sw * cO * ci) * x + (-sw * sO + cw * cO * ci) * y), a0 * ((cw * cO - sw * sO * ci) * x + (-sw * cO - cw * sO * ci) * y)


def speed(q, t, M1, n=0):
    P, e, tp, ci, w, O, plx, zp, M2, a1, l = orbit(q, M1, n); E = eccentric(TWO_PI * (t - tp) / P, e); d = TWO_PI / P / (1 - e * np.cos(E))
    return KMS * a1 * np.sqrt(1 - ci * ci) * (-np.sin(w) * np.sin(E) * d + np.cos(w) * np.sqrt(1 - e * e) * np.cos(E) * d)


def parts(q, d, M1, n=0):
    x, y = path(q, d.t, M1, n); r = d.flat((d.y - (np.exp(q[6]) + q[7]) * d.pf - d.sn * x - d.cs * y) * d.w); v = d.level((d.v - speed(q, d.tv, M1, n)) * d.wv) if len(d.v) else np.zeros(0); return r, v, (q[7] - ZERO_POINT[0]) / ZERO_POINT[1]


STEP = np.array([.05, .15, .05, .3, .3, .3, .05, .005, .1])


def fit(d, M1, n=0, start=None, tries=12, mass=None, seed=0):
    rng = np.random.default_rng(seed); best = None; free = np.ones(9, bool); free[8] = mass is None
    for i in range(tries):
        if start is None: e = rng.uniform(.8, .95); q = np.r_[np.log(rng.uniform(6, 20)), np.log(e / (EMAX - e)), -1.73 + rng.normal(0, .05), rng.normal(0, 1.2), rng.uniform(0, TWO_PI, 2), np.log(3.02), ZERO_POINT[0], np.log(rng.uniform(.8, 2.2))]
        else: q = start + (rng.normal(0, 1, 9) * STEP if i else 0)
        if mass: q[8] = np.log(mass)
        def f(x): z = q.copy(); z[free] = x; r, v, p = parts(z, d, M1, n); return np.r_[r, v, p, max(0., share(np.exp(z[8]), n, np.exp(z[6])) - .5) * 100]
        try: s = least_squares(f, q[free], x_scale=STEP[free], max_nfev=200)
        except (ValueError, FloatingPointError): continue
        if best is None or 2 * s.cost < best[0]: z = q.copy(); z[free] = s.x; best = (2 * s.cost, z, s.jac)
    return best


def companion(f, M1):
    y = f + 2 * M1
    for _ in range(20): h = y ** 3 - f * (M1 + y) ** 2; y = y - h / (3 * y * y - 2 * f * (M1 + y))
    return y


def level(q, d, M1): return ((d.v - speed(q, d.tv, M1)) @ d.wv ** 2) / (d.wv @ d.wv)
def rng3(v, k=3): return [round(float(x), k) for x in np.percentile(v, [16, 50, 84])]
def days(q): return round(float(np.exp(q[0]) * 365.25))


KINDS = {"one dark object": 0, "dark object with a 0.5 star": -.5, "two equal ordinary stars": 2, "one ordinary star": 1}


def job(a):
    """One fit in its own process: ("scan", star, kind, companion mass, velocities used, start) or ("simulate", star, true mass, seed, start and draws)."""
    d = Data(read("gaia_transits.csv"), read("velocities.csv"))
    if a[0] == "scan": _, M1, kind, mass, use, q = a; d = d if use else Data(read("gaia_transits.csv"), []); return a[:5], round(fit(d, M1, KINDS[kind], np.array(q), 3, mass)[0], 1)
    _, M1, m, seed, u = a; rng = np.random.default_rng(seed); u = np.array(u); u[8] = np.log(m); x, y = path(u, d.t, M1); d.y = (np.exp(u[6]) + u[7]) * d.pf + d.sn * x + d.cs * y + rng.normal(size=len(d.t)) / d.w; d.v = speed(u, d.tv, M1) + rng.normal(size=len(d.v)) / d.wv; return a[:4], float(np.exp(fit(d, M1, 0, u, 2)[1][8]))


def main():
    t0 = time.time(); g, v = read("gaia_transits.csv"), read("velocities.csv"); gaia_v = [r for r in v if r["source"].startswith("Gaia")]; d = Data(g, v); M1 = STAR[0]; out = {}; rng = np.random.default_rng(1)
    A = np.column_stack([d.F, d.pf * d.w]); r = d.y * d.w; single = r - A @ np.linalg.lstsq(A, r, rcond=None)[0]; lone = d.level(d.v * d.wv)
    c, q, J = fit(d, M1, tries=40); p, s, z = parts(q, d, M1); X = rng.multivariate_normal(q, np.linalg.inv(J.T @ J), 20000); o = [np.exp(X[:, 0]), EMAX / (1 + np.exp(-X[:, 1])), np.exp(X[:, 6]), np.exp(X[:, 8])]; fm = o[3] ** 3 / (M1 + o[3]) ** 2; L = np.linalg.lstsq(d.F, (d.y - (np.exp(q[6]) + q[7]) * d.pf - d.sn * path(q, d.t, M1)[0] - d.cs * path(q, d.t, M1)[1]) * d.w, rcond=None)[0]; m1 = np.clip(rng.normal(*STAR, 20000), .8, None); m2 = companion(fm, m1); a = ((m1 + m2) * o[0] ** 2) ** (1 / 3)
    out["orbit"] = {"chi2_single_star_positions": round(float(single @ single)), "chi2_positions": round(float(p @ p), 1), "n_positions": len(d.t), "chi2_velocities": round(float(s @ s), 1), "chi2_velocities_constant": round(float(lone @ lone), 1), "n_velocities": len(d.v), "period_days": rng3(o[0] * 365.25, 0), "period_yr": rng3(o[0], 2), "eccentricity": rng3(o[1]), "inclination_deg": rng3(np.degrees(np.arccos(np.tanh(X[:, 3]))), 1), "parallax_mas": rng3(o[2]), "distance_pc": rng3(1000 / o[2], 1), "mass_function": rng3(fm), "wobble_mas": rng3(o[2] * (fm * o[0] ** 2) ** (1 / 3), 2), "last_closest_approach": rng3(T0 + X[:, 2]), "next_closest_approach": rng3(T0 + X[:, 2] + o[0], 2), "separation_au": rng3(a, 2), "closest_separation_au": rng3(a * (1 - o[1]), 2), "proper_motion_masyr": [round(float(x), 2) for x in L[2:]]}
    out["companion_mass"] = {"adopted star %.2f +- %.2f" % STAR: {"mass": rng3(m2), "range_95": [round(float(x), 2) for x in np.percentile(m2, [2.5, 97.5])], "chance_below_%.2f" % WD_MAX: round(float((m2 < WD_MAX).mean()), 3)}}
    for k, (m, e) in STAR_ESTIMATES.items(): y = companion(fm, np.clip(rng.normal(m, e, 20000), .8, None)); out["companion_mass"][k + " %.2f +- %.2f" % (m, e)] = {"mass": rng3(y), "chance_below_%.2f" % WD_MAX: round(float((y < WD_MAX).mean()), 3)}
    print(json.dumps(out, indent=1), "%.0f s" % (time.time() - t0), flush=True)
    P = Data(g, []); S0 = q.tolist(); stars = [round(STAR[0] + s * STAR[1], 2) for s in (-1, 0, 1)]; masses = sorted({round(float(x), 2) for x in np.r_[np.arange(.8, 2.01, .1), np.arange(1.35, 1.56, .05)]})
    J = [("scan", STAR[0], k, m, True, S0) for k in KINDS for m in masses if not (k.startswith("dark object") and m < .9 or k == "one ordinary star" and m > STAR[0])] + [("scan", s, "one dark object", WD_MAX, u, S0) for s in stars for u in (True, False)] + [("scan", s, "two equal ordinary stars", m, True, S0) for s in (stars[0], stars[2]) for m in (1.1, 1.2, 1.3, 1.4)]
    J += [("simulate", STAR[0], m, i, X[rng.integers(len(X))].tolist()) for m in (1.2, 1.38, 1.45, 1.6) for i in range(20)]
    with Pool(4) as pool: got = pool.map(job, J, chunksize=2)
    scan = [(a[1:], c2) for a, c2 in got if a[0] == "scan"]; alone = fit(P, M1, 0, q, 6); H = {k: min((c2, a[2]) for a, c2 in scan if a[1] == k and a[3]) for k in KINDS}
    out["what_it_can_be"] = {"best chi2, any dark mass": round(c, 1), "lowest chi2 and total companion mass for each kind": H, "two ordinary stars, visible star one sigma lighter and heavier": [min(c2 for a, c2 in scan if a[1].startswith("two") and a[0] == s) for s in (stars[0], stars[2])], "cost of a dark %.2f (visible star: all data, positions alone)" % WD_MAX: {str(s): [round(next(c2 for a, c2 in scan if a == (s, "one dark object", WD_MAX, u)) - b, 1) for u, b in ((True, c), (False, alone[0]))] for s in stars}}
    out["scan"] = {k: sorted((a[2], c2) for a, c2 in scan if a[1] == k and a[0] == STAR[0] and a[3] and a[2] != WD_MAX) for k in KINDS}
    global ZERO_POINT; keep = ZERO_POINT; ZERO_POINT = (0., .001); z0 = fit(d, M1, 0, q, 6)[1]; ZERO_POINT = keep; out["without_the_parallax_zero_point"] = {"distance_pc": round(float(1000 / np.exp(z0[6])), 1), "companion": round(float(np.exp(z0[8])), 3), "Gaia's own orbit, companion without and with the zero point": [round(float(companion((12.2725 / w) ** 3 / (4371.41 / 365.25) ** 2, STAR[0])), 3) for w in (2.9573, 2.9573 - ZERO_POINT[0])]}
    print(json.dumps({k: out[k] for k in ("what_it_can_be", "without_the_parallax_zero_point")}, indent=1), "%.0f s" % (time.time() - t0), flush=True)
    order = np.argsort([float(r["t_yr"]) for r in g]); half = np.floor((d.t + T0) * 2) / 2; S = {}; fv = np.array([r["field_of_view"] for r in g]); rank = np.argsort(order)
    for k, use in [("field of view 1 only", fv == "1"), ("field of view 2 only", fv == "2"), ("odd transits only", rank % 2 == 0), ("even transits only", rank % 2 == 1)] + [("without %.1f-%.1f" % (h, h + .5), half != h) for h in np.unique(half)]:
        b = fit(Data([r for r, u in zip(g, use) if u], v), M1, 0, q, 4); S[k] = {"period_days": days(b[1]), "eccentricity": round(float(EMAX / (1 + np.exp(-b[1][1]))), 3), "companion": round(float(np.exp(b[1][8])), 3)}
    out["parts_of_the_data"] = S; b = alone[1]; e = d.level((d.v - speed(b, d.tv, M1)) * d.wv); D = Data(g, gaia_v); h = fit(D, M1, 0, q, 6)[1]
    out["forecasts"] = {"positions alone predict the velocities, chi2": round(float(e @ e), 1), "positions alone, period and companion": [days(b), round(float(np.exp(b[8])), 3)], "without APOGEE: forecast and measured": [round(float(speed(h, d.tv[-1:], M1)[0] + level(h, D, M1)), 2), round(float(d.v[-1]), 2)]}
    Y = X[:2000]; V = lambda t: np.array([speed(x, np.array([t - T0]), M1)[0] + level(x, d, M1) for x in Y]); out["velocity_to_expect"] = {str(t): [round(float(x), 1) for x in np.percentile(V(t), [2.5, 50, 97.5])] for t in (2027.0, 2027.5, 2028.0, 2028.5, 2029.0)}; full = [speed(x, x[2] + np.r_[np.linspace(-.6, .6, 1500), np.linspace(.6, np.exp(x[0]) - .6, 300)], M1) + level(x, d, M1) for x in Y[:500]]; out["velocity_range"] = {"lowest": rng3([w.min() for w in full], 1), "highest": rng3([w.max() for w in full], 1)}
    R = {}                                                   # simulated systems at the real dates and errors: is the recovered mass right?
    for m in (1.2, 1.38, 1.45, 1.6): s = [x for a, x in got if a[0] == "simulate" and a[2] == m]; R["true %.2f" % m] = {"recovered_mean": round(np.mean(s), 3), "scatter": round(np.std(s), 3), "n": len(s)}
    out["simulated"] = R; out["seconds"] = round(time.time() - t0); print(json.dumps({k: out[k] for k in ("parts_of_the_data", "forecasts", "velocity_to_expect", "simulated", "seconds")}, indent=1))
    with open(os.path.join(HERE, "results.json"), "w") as f: json.dump(out, f, indent=1)


if __name__ == "__main__": main()
