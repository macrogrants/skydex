"""Joint orbit of TYC 7060-1284-1 (Gaia DR4 2900973541973793792) from Gaia DR4 positions and radial velocities.

1. Fits a single star, an orbit to the positions alone, and one orbit to positions and velocities together.
2. Draws from the posterior of the period, the companion's mass and the rest (affine-invariant sampler).
3. Compares the best dark companion with companions that shine: a main-sequence star, close pairs of them, and a white dwarf with one.
   Their light shifts the light centre towards them and shrinks the measured orbit on the sky, but not the velocities.
4. Repeats the dark fit with parts of the data left out and with other parallax zero points.
Prints and writes every orbit number of the write-up (results.json).  Needs numpy, scipy and pandas; takes about two minutes on four cores.
Run it from anywhere:  python fit_orbit.py

Units: mas, km/s, Julian years, solar masses.  Position, proper motion and the mean velocity are linear with flat priors and are
integrated out.  The visible star's mass and the parallax zero point have Gaussian priors.  Extra errors of the positions and of the
velocities are fitted with the orbit.

gaia_transits.csv      one row per transit: along-scan position w from RA 85.1548467231803, Dec -33.57741905022945, its error from the
                       scatter of the CCD observations, scan angle and along-scan parallax factor
radial_velocities.csv  one row per transit: Gaia RVS velocity and its error
"""
import json
import os
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
T0, TP, KMS = 2017.5, 2 * np.pi, 4.740470                             # KMS: km/s in one au per year
ZERO = -0.064, 0.015                                                  # parallax zero point of this star (Gaia DR4) and its error, mas
M1 = 1.13, 0.18, 0.90                                                 # visible star: mean and error (Gaia DR4 nss_masses: 0.95 to 1.31), lowest mass
MG = 1.96                                                             # its absolute magnitude, with 0.22 mag of dust taken off
# mass and absolute G magnitude of main-sequence stars (Pecaut & Mamajek table)
MS = [.3, .52, .66, .77, .9, 1.0, 1.12, 1.3, 1.5, 1.75], [11, 9, 7.5, 6.5, 5.5, 4.7, 4.0, 3.3, 2.6, 1.9]
FLUX = lambda m: 10 ** (-0.4 * (np.interp(np.log(m), np.log(MS[0]), MS[1]) - MG))              # light of such a star relative to the giant


def kepler(M, e):
    M = (M + np.pi) % TP - np.pi; E = M + np.sign(M) * 0.85 * e
    for _ in range(12):
        f, g = E - e * np.sin(E) - M, 1 - e * np.cos(E); s = f / g; E = E - f / (g - 0.5 * s * e * np.sin(E))
    return E


class Data:
    def __init__(self, ast=None, rv=None, keep_ast=None, keep_rv=None):
        a = pd.read_csv(HERE / "gaia_transits.csv") if ast is None else ast; r = pd.read_csv(HERE / "radial_velocities.csv") if rv is None else rv
        a = a if keep_ast is None else a[keep_ast(a)]; r = r if keep_rv is None else r[keep_rv(r)]
        self.ta, self.w, self.sa, self.pf = a.t_jyear.to_numpy() - T0, a.w_mas.to_numpy(), a.sig_mas.to_numpy(), a.parallax_factor.to_numpy(); th = np.radians(a.scan_angle_deg.to_numpy())
        self.s, self.c = np.sin(th), np.cos(th); self.F = np.column_stack([self.s, self.c, self.ta * self.s, self.ta * self.c]); self.tr, self.v, self.sv = r.t_jyear.to_numpy() - T0, r.v_kms.to_numpy(), r.sig_kms.to_numpy()

    def shapes(self, P, e, tp, ci, w, O):
        """Orbit of unit semi-major axis: along-scan offsets, and velocities for a semi-major axis of 1 au.  One row per orbit."""
        P, e, tp, ci, w, O = (np.atleast_1d(np.asarray(x, float))[:, None] for x in (P, e, tp, ci, w, O)); si = np.sqrt(1 - ci ** 2); b = np.sqrt(1 - e * e)
        E = kepler(TP * (self.ta - tp) / P, e); X, Y = np.cos(E) - e, b * np.sin(E); cw, sw, cO, sO = np.cos(w), np.sin(w), np.cos(O), np.sin(O)
        north = (cw * cO - sw * sO * ci) * X + (-sw * cO - cw * sO * ci) * Y; east = (cw * sO + sw * cO * ci) * X + (-sw * sO + cw * cO * ci) * Y
        E = kepler(TP * (self.tr - tp) / P, e); Ed = TP / P / (1 - e * np.cos(E)); return self.s * east + self.c * north, KMS * si * Ed * (-sw * np.sin(E) + cw * b * np.cos(E))

    def loglike(self, P, e, tp, ci, w, O, plx, zero, a_sky, a_rv, ja, jv):
        """-2 ln L (up to a constant) with the linear terms integrated out, and the two chi-squareds.  a_sky, a_rv: semi-major axes in au."""
        u, k = self.shapes(P, e, tp, ci, w, O); n = len(u); col = lambda x: np.broadcast_to(np.atleast_1d(np.asarray(x, float)), n)[:, None]
        Wa = 1 / (self.sa ** 2 + col(ja) ** 2); y = self.w - col(plx) * (self.pf + col(a_sky) * u) - col(zero) * self.pf; H = np.einsum("ij,jk,jl->ikl", Wa, self.F, self.F); b = np.einsum("ij,ij,jk->ik", Wa, y, self.F)
        ca = (Wa * y * y).sum(1) - np.einsum("ij,ij->i", b, np.linalg.solve(H, b[..., None])[..., 0]); Wv = 1 / (self.sv ** 2 + col(jv) ** 2); z = self.v - col(a_rv) * k; cv = (Wv * z * z).sum(1) - (Wv * z).sum(1) ** 2 / Wv.sum(1)
        return ca + cv - np.log(Wa).sum(1) + np.linalg.slogdet(H)[1] - np.log(Wv).sum(1) + np.log(Wv.sum(1)), ca, cv


AU = lambda P, m1, m2: (m2 ** 3 / (m1 + m2) ** 2 * P ** 2) ** (1 / 3)          # semi-major axis of the visible star's orbit
NAMES = ["lnP", "h", "k", "tp", "ci", "w+O", "w-O", "lnplx", "zero", "m1", "lnm2", "lnja", "lnjv"]


def unpack(x):
    x = np.atleast_2d(x); e = x[:, 1] ** 2 + x[:, 2] ** 2; w = np.arctan2(x[:, 1], x[:, 2])                    # h = sqrt(e) sin w, k = sqrt(e) cos w
    return dict(P=np.exp(x[:, 0]), e=e, w=w, tp=x[:, 3], ci=x[:, 4], O=x[:, 5] - w, plx=np.exp(x[:, 7]), zero=x[:, 8], m1=x[:, 9], m2=np.exp(x[:, 10]), ja=np.exp(x[:, 11]), jv=np.exp(x[:, 12]))


def lnpost(x, data):
    """Flat in ln P, eccentricity, orientation, ln parallax and ln companion mass.  tp is the time of mean longitude zero, which stays defined for a circle."""
    p = unpack(x); ok = (p["e"] < .97) & (np.abs(p["ci"]) < 1) & (p["P"] > 1) & (p["P"] < 60) & (p["m2"] > .05) & (p["m2"] < 200) & (p["m1"] > M1[2]) & (p["m1"] < 3) & (p["ja"] > .003) & (p["ja"] < 1) & (p["jv"] > .02) & (p["jv"] < 5)
    out = np.full(len(ok), -np.inf)
    if ok.any():
        q = {k: v[ok] for k, v in p.items()}; a = AU(q["P"], q["m1"], q["m2"]); tp = q["tp"] + q["w"] / TP * q["P"]
        out[ok] = -.5 * data.loglike(q["P"], q["e"], tp, q["ci"], q["w"], q["O"], q["plx"], q["zero"], a, a, q["ja"], q["jv"])[0] - .5 * ((q["zero"] - ZERO[0]) / ZERO[1]) ** 2 - .5 * ((q["m1"] - M1[0]) / M1[1]) ** 2
    return out


def sample(data, x0, steps=6000, walkers=60, seed=1, spread=1.):
    """Affine-invariant ensemble sampler (Goodman & Weare), half of the walkers at a time."""
    rng = np.random.default_rng(seed); sc = spread * np.array([.02, .02, .02, .05, .005, .02, 0, .003, .008, .08, .04, .1, .1]); x = x0 + sc * rng.normal(size=(walkers, 13)); x[:, 9] = np.maximum(x[:, 9], M1[2] + .02); lp = lnpost(x, data); use = np.r_[0:6, 7:13]; d = len(use); half = walkers // 2; keep, acc = [], 0
    for i in range(steps):
        for a, b in ((slice(0, half), slice(half, None)), (slice(half, None), slice(0, half))):
            z = ((rng.random(half) + 1) ** 2) / 2; o = x[b][rng.integers(half, size=half)]; y = x[a].copy(); y[:, use] = o[:, use] + z[:, None] * (x[a][:, use] - o[:, use]); ly = lnpost(y, data)
            go = np.log(rng.random(half)) < (d - 1) * np.log(z) + ly - lp[a]; x[a] = np.where(go[:, None], y, x[a]); lp[a] = np.where(go, ly, lp[a]); acc += go.sum()
        if i >= steps // 4 and i % 5 == 0: keep.append(x.copy())
    return np.array(keep), acc / steps / walkers


def fixed(data, ja, jv):
    """Residual function at fixed extra errors, linear terms projected out: x = lnP, z(e), tp, atanh(ci), w, O, ln plx."""
    wa, wv = 1 / np.hypot(data.sa, ja), 1 / np.hypot(data.sv, jv); Q = np.linalg.qr(data.F * wa[:, None])[0]; g = wv / np.sqrt(wv @ wv)
    def orbit(x): return np.exp(x[0]), .97 / (1 + np.exp(-x[1])), x[2], np.tanh(x[3]), x[4], x[5]
    def res(x, a_sky, a_rv, plx, astro=True, vel=True):
        u, k = data.shapes(*orbit(x)); r = wa * (data.w - plx * (data.pf + a_sky * u[0]) - ZERO[0] * data.pf); s = wv * (data.v - a_rv * k[0]); return np.concatenate(([r - Q @ (Q.T @ r)] if astro else []) + ([s - g * (g @ s)] if vel else []))
    return res, orbit, len(data.w)


def solve(f, starts, n=60):
    best = None
    for x in starts:
        z = least_squares(f, x, x_scale="jac", max_nfev=n, method="trf"); best = z if best is None or z.cost < best.cost else best
    return best


def light(kind, m):
    """Light of a companion of total mass m, relative to the giant."""
    if kind == "dark": return 0.
    if kind.startswith("wd"): return FLUX(max(m - float(kind[2:]), .1))
    q = {"single": 0., "pair": 1., "pair07": .7}[kind.split("*")[0]]; f = float(kind.split("*")[1]) if "*" in kind else 1.; return f * (FLUX(m / (1 + q)) + (FLUX(m * q / (1 + q)) if q else 0))


def companion(data, ja, jv, x0, m1, kind="dark", l=None, m_fixed=None, m_min=None):
    """Best fit with a companion of free mass and the given kind of light (or a fixed share l of the whole light): chi-squared, mass, share."""
    res, orbit, _ = fixed(data, ja, jv); top = dict(single=1., pair=2., pair07=1.7).get(kind.split("*")[0]); hi = 1.02 * m1 * top if top else (float(kind[2:]) + 1.02 * m1 if kind.startswith("wd") else 60.); lo = float(kind[2:]) + .1 if kind.startswith("wd") else .2
    def parts(y):
        m = m_fixed or lo + (hi - lo) / (1 + np.exp(-y[7])); f = light(kind, m); s = f / (1 + f) if l is None else l; return m, s
    def f(y):
        m, s = parts(y); a = AU(np.exp(y[0]), m1, m); return res(y[:7], a * max(1 - s * (m1 + m) / m, .01), a, np.exp(y[6]))
    st = [np.r_[x0, np.log(u / (1 - u))] for u in [np.clip((v - lo) / (hi - lo), .01, .99) for v in ((1.6, 1.9, 2.3) if m_fixed is None else (1.9,))]]; z = solve(f, st); return (2 * z.cost,) + parts(z.x) + (z.x,)


SC = np.array([.02, .2, .3, .05, .5, .5, .01])


def scan(job):
    """Ordinary companion of free mass: the mass is stepped away from the dark solution in both directions, everything else is refitted
    at every step from its neighbour and from the dark solution, and the lowest value is polished.  This avoids local minima."""
    ja, jv, x0, m0, m1, kind, base, zero = job; global ZERO; ZERO = (zero, ZERO[1]); res, _, _ = fixed(Data(), ja, jv)
    top = dict(single=1., pair=2., pair07=1.7).get(kind.split("*")[0]); wd = 0 if top else float(kind[2:]); cap = 1.02 * m1 if m1 >= M1[2] else 1.; hi = cap * (top or 1) + wd      # no star heavier than the giant
    lo = wd + .1 if wd else .9 if top < 1.5 else 1.2; lo = min(lo, hi - .02)
    share = lambda M: (lambda q: q / (1 + q))(light(kind, M))
    def at(M, *starts):
        s = max(1 - share(M) * (m1 + M) / M, .01); g = lambda y: (lambda a: res(y, a * s, a, np.exp(y[6])))(AU(np.exp(y[0]), m1, M)); return min(((2 * z.cost, M, z.x) for z in (least_squares(g, x, x_scale=SC, max_nfev=60) for x in starts)), key=lambda v: v[0])
    c = np.clip(m0, lo, hi); best = first = at(c, x0)
    for G in (np.r_[np.arange(c, hi, .05)[1:], hi], np.r_[np.arange(c, lo, -.05)[1:], lo]):
        x = first[2]
        for M in G: v = at(M, x, x0); x = v[2]; best = min(best, v, key=lambda v: v[0])
    for M in np.clip(np.linspace(best[1] - .05, best[1] + .05, 11), lo, hi): best = min(best, at(M, best[2]), key=lambda v: v[0])
    return m1, kind, zero, round(best[0] - base, 1), round(float(best[1]), 2), round(float(share(best[1])), 4)


def variant(job):
    """Dark companion with part of the data left out or another parallax zero point, visible star at 1.13 solar masses."""
    name, ja, jv, x0, zero, cut, m_all = job; global ZERO; ZERO = (zero, ZERO[1]); D = Data(keep_ast=None if cut is None else lambda r: (r.t_jyear > cut[0]) & (r.t_jyear < cut[1])); best = min((companion(D, ja, jv, x0 + d, M1[0]) for d in (0, np.r_[0, 0, 1, 0, .5, -.5, 0], np.r_[0, 0, -1, 0, -.5, .5, 0])), key=lambda v: v[0]); held = min(companion(D, ja, jv, z[:7], M1[0], m_fixed=m_all)[0] for z in (x0, best[3])); return name, len(D.w), round(best[1], 3), round(float(np.exp(best[3][0])), 2), round(held - best[0], 1)


def main():
    D = Data(); R = {}; pct = lambda v, d=3: [round(float(x), d) for x in np.percentile(v, (2.5, 16, 50, 84, 97.5))]
    # ---- fits with the errors as given plus an extra error found by the joint fit
    start = np.array([np.log(8.2), -2.4, -2.7, 1.7, 0., 0., np.log(1.23)]); ja, jv = .03, .3; rng = np.random.default_rng(0)
    for it in range(4):
        res, orbit, n = fixed(D, ja, jv); f = lambda y: res(y[:7], np.exp(y[7]), np.exp(y[7]), np.exp(y[6])); st = [np.r_[start, np.log(3.7)] + np.r_[0, 0, rng.uniform(-4, 4), s, rng.uniform(0, 6.3, 2), 0, 0] for s in ([0, -3.4] * 6 if it == 0 else [])] or [z.x]
        z = solve(f, st, 200); r = res(z.x[:7], np.exp(z.x[7]), np.exp(z.x[7]), np.exp(z.x[6])); u, k = D.shapes(*orbit(z.x)); ra, rv = r[:n], r[n:]
        ja = np.sqrt(max((ra @ ra / (n - 10)), .05) * np.mean(D.sa ** 2 + ja ** 2) - np.mean(D.sa ** 2)) if ra @ ra / (n - 10) * np.mean(D.sa ** 2 + ja ** 2) > np.mean(D.sa ** 2) + 9e-6 else .003
        jv = np.sqrt(max(rv @ rv / (len(rv) - 4) * np.mean(D.sv ** 2 + jv ** 2) - np.mean(D.sv ** 2), 4e-4))
    x = z.x; P, e, tp, ci, w, O = orbit(x); res, orbit, n = fixed(D, ja, jv); r = res(x[:7], np.exp(x[7]), np.exp(x[7]), np.exp(x[6]))
    F1 = np.column_stack([D.F, D.pf]) / np.hypot(D.sa, ja)[:, None]; y1 = D.w / np.hypot(D.sa, ja); s1 = y1 - F1 @ np.linalg.lstsq(F1, y1, rcond=None)[0]; wv = 1 / (D.sv ** 2 + jv ** 2); c0 = float((wv * (D.v - (wv @ D.v) / wv.sum()) ** 2).sum())
    g = lambda y: res(y[:7], np.exp(y[7]), 0., np.exp(y[6]), vel=False); za = solve(g, [x], 200); h = lambda y: res(y[:7], np.exp(y[7]), np.exp(y[7]) * y[8], np.exp(y[6])); zh = solve(h, [np.r_[x, 1.]], 200); qe = np.sqrt(np.linalg.inv(zh.jac.T @ zh.jac)[8, 8])
    R["data"] = dict(transits=n, velocities=len(D.v), extra_position_error_mas=round(ja, 4), extra_velocity_error_kms=round(jv, 3), position_rms_mas=round(float(np.std(r[:n] * np.hypot(D.sa, ja))), 4), velocity_rms_kms=round(float(np.std(r[n:] * np.hypot(D.sv, jv))), 3))
    R["fits"] = dict(positions_single_star=round(float(s1 @ s1), 1), positions_orbit=round(2 * za.cost, 1), velocities_constant=round(c0, 1), joint_positions=round(float(r[:n] @ r[:n]), 1), joint_velocities=round(float(r[n:] @ r[n:]), 1), velocity_to_sky_orbit_ratio=[round(float(zh.x[8]), 3), round(float(qe), 3)], positions_only_period=round(float(np.exp(za.x[0])), 2), best=dict(P=round(P, 3), e=round(float(e), 3), cos_i=round(float(ci), 3), a_star_au=round(float(np.exp(x[7])), 3), a_star_mas=round(float(np.exp(x[7] + x[6])), 3), parallax_mas=round(float(np.exp(x[6])), 4), periastron_jyear=round(float(T0 + tp), 3), arg_periastron_deg=round(float(np.degrees(w) % 360), 2), node_deg=round(float(np.degrees(O) % 360), 2)))
    # ---- posterior
    m2 = 1.9; x0 = np.r_[np.log(P), np.sqrt(e) * np.sin(w), np.sqrt(e) * np.cos(w), 0, ci, w + O, 0, x[6], ZERO[0], M1[0], np.log(m2), np.log(max(ja, .004)), np.log(max(jv, .03))]; x0[3] = tp - np.arctan2(np.sin(w), np.cos(w)) / TP * P; x0[3] = (x0[3] + P / 2) % P - P / 2
    ch, acc = zip(*[sample(D, x0, seed=s) for s in (1, 2)]); half = [np.percentile(np.exp(c[..., 10]), (16, 50, 84)).round(3).tolist() for c in ch]; ch = np.concatenate([c.reshape(-1, 13) for c in ch]); p = unpack(ch); a = AU(p["P"], p["m1"], p["m2"]); si = np.sqrt(1 - p["ci"] ** 2); K = KMS * TP * a * si / p["P"] / np.sqrt(1 - p["e"] ** 2)
    R["posterior"] = {k: pct(v, d) for k, v, d in (("companion_mass", p["m2"], 3), ("star_mass", p["m1"], 3), ("period_yr", p["P"], 3), ("eccentricity", p["e"], 3), ("inclination_deg", np.degrees(np.arccos(np.abs(p["ci"]))), 2), ("distance_pc", 1000 / p["plx"], 1), ("K_kms", K, 2), ("a_star_au", a, 3), ("separation_au", a * (p["m1"] + p["m2"]) / p["m2"], 2), ("separation_mas", a * (p["m1"] + p["m2"]) / p["m2"] * p["plx"], 2), ("extra_position_error_mas", p["ja"], 4), ("extra_velocity_error_kms", p["jv"], 3))}
    R["posterior"]["probability_mass_above"] = {str(m): round(float((p["m2"] > m).mean()), 4) for m in (1.2, 1.38, 1.5, 1.7, 2.0, 2.2, 2.5, 3.0)}; R["posterior"]["two_chains_mass"] = half; R["posterior"]["acceptance"] = [round(float(v), 3) for v in acc]; R["posterior"]["percentiles"] = [2.5, 16, 50, 84, 97.5]
    # ---- velocity forecast: relative to the mean velocity of the Gaia data
    j = rng.choice(len(ch), 1500, replace=False); T = np.arange(2027., 2033.1, .5); q = {k: v[j] for k, v in p.items()}; tpj = q["tp"] + q["w"] / TP * q["P"]; keep = D.tr; D2 = Data(); D2.tr = np.r_[keep, T - T0]; k = a[j][:, None] * D2.shapes(q["P"], q["e"], tpj, q["ci"], q["w"], q["O"])[1]; W = 1 / (D.sv ** 2 + q["jv"][:, None] ** 2)
    g0 = (W * (D.v - k[:, :len(keep)])).sum(1) / W.sum(1); R["systemic_velocity"] = pct(g0, 2); R["velocity_forecast"] = {"%.1f" % t: pct(g0 + k[:, len(keep) + i], 1) for i, t in enumerate(T)}
    # ---- ordinary companions, at several masses of the visible star; then parts of the data
    x7 = np.r_[x[:7]]; R["companions"] = {}; jobs = []; kinds = ("single", "pair", "pair07", "pair*0.6", "pair*0.5", "pair*0.4", "wd0.8", "wd0.9", "wd1.0", "wd1.1", "wd1.2", "wd1.3")
    for m1 in (.9, 1., 1.13, 1.3):
        c, m, _, xb = companion(D, ja, jv, x7, m1); R["companions"]["%.2f" % m1] = dict(dark_mass=round(m, 3), dark_chi2=round(c, 1), at_mass={str(mm): round(companion(D, ja, jv, xb[:7], m1, m_fixed=mm)[0] - c, 1) for mm in (1.2, 1.3, 1.38, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.5, 3.0)}); jobs += [(ja, jv, xb[:7], m, m1, k, c, ZERO[0]) for k in kinds]
        if m1 == .9: jobs += [(ja, jv, xb[:7], m, m1, k, c, ZERO[0] - 2 * ZERO[1]) for k in ("pair", "pair*0.6")]
    V = [("all data", None, 0), ("positions before 2017.4", (0, 2017.4), 0), ("positions after 2017.4", (2017.4, 3000), 0), ("positions before 2019", (0, 2019), 0), ("positions after 2015.9", (2015.9, 3000), 0), ("zero point 0", None, -ZERO[0]), ("zero point -0.030", None, -.03 - ZERO[0]), ("zero point -0.100", None, -.1 - ZERO[0])]
    R["lighter_giant"] = {}                                             # below the lowest mass allowed above: could a normal pair fit then?
    for m1 in (.5, .6, .7, .8):
        c, m, _, xb = companion(D, ja, jv, x7, m1); R["lighter_giant"]["%.2f" % m1] = dict(dark_mass=round(m, 3), dark_chi2=round(c, 1)); jobs += [(ja, jv, xb[:7], m, m1, k, c, ZERO[0]) for k in ("single", "pair")]
    with Pool(4) as pool: out = pool.map(scan, jobs, chunksize=1); var = pool.map(variant, [(n_, ja, jv, x7, ZERO[0] + dz, cut, R["companions"]["1.13"]["dark_mass"]) for n_, cut, dz in V], chunksize=1)
    for m1, kind, zero, dc, m, l in out: R["companions" if m1 >= M1[2] else "lighter_giant"]["%.2f" % m1][kind if zero == ZERO[0] else kind + " with zero point %.3f" % zero] = dict(worse_by=dc, mass=m, share_of_light=l)
    R["variants"] = {n_: dict(transits=k, mass=m, period=P_, all_data_mass_worse_by=h_) for n_, k, m, P_, h_ in var}
    pd.DataFrame(dict(companion_mass=p["m2"], star_mass=p["m1"], period_yr=p["P"], eccentricity=p["e"], periastron_jyear=T0 + p["tp"] + p["w"] / TP * p["P"], cos_i=p["ci"], arg_periastron_deg=np.degrees(p["w"]) % 360, node_deg=np.degrees(p["O"]) % 360, parallax_mas=p["plx"], zero_point_mas=p["zero"], extra_position_error_mas=p["ja"], extra_velocity_error_kms=p["jv"])).iloc[j].round(4).to_csv(HERE / "posterior_draws.csv", index=False); json.dump(R, open(HERE / "results.json", "w"), indent=1); print(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
