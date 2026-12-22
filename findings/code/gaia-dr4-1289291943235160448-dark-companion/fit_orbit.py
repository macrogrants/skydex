"""Astrometric orbit of Gaia DR4 1289291943235160448 from Gaia DR4 transits and archival positions.

Fits a single star and an orbit to the Gaia transits, then an orbit to all positions, and draws from the posterior of the
period and of the mass of a dark companion.  Prints and writes every number of the write-up (results.json).
Needs numpy, scipy and pandas; takes about a minute.  Run it from anywhere:  python fit_orbit.py

Units: mas, Julian years, solar masses.  Positions, proper motion, colour and refraction terms, survey offsets and shared
errors are linear with Gaussian priors and are integrated out, which leaves parallax and A, B, F, G to solve for at each
trial period P, eccentricity e and time of periastron tp.  The parallax zero point (-0.0537 mas) is already taken off.

gaia_transits.csv     one row per transit: along-scan position w (from RA 223.523782828, Dec +32.578276641), its error with 0.10 mas
                      added in quadrature, scan angle, parallax factor and the colour term of the along-scan position
ground_positions.csv  one row per exposure: x (east) and y (north) from the same point, tied to Gaia by nearby reference stars; pa, pd
                      parallax factors; zx, zy direction of the refraction term; errors that a survey or a season has in common
absolute_magnitude.csv  density of the dwarf's absolute G magnitude from its Gaia BP/RP spectrum
comparison_stars.csv  the same Gaia fit on 24 other stars
"""
import json
import os
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
T0 = 2017.5
G0 = 17.707556 - 2.74 * 0.0165                  # G corrected for extinction
M1_OF_MG = [5, 5.62, 6.13, 6.55, 7.2], [0.95, 0.87, 0.75, 0.68, 0.60]      # mass of the K dwarf from its absolute magnitude
# Scatter of reference stars held out from the frame ties: a factor on the quoted errors, and errors (mas) that exposures share
ZTF = dict(scale=1.22, offset=3.5, field_drift=0.5, field_band=4.0, season_field=1.26, season_band_field=2.67)
PS1 = dict(scale=1.149, offset=3.45, early_night=14.837, late_night=3.048, season=2.237)
REFRACTION = 50.0
NODES = np.unique(np.r_[2018.16, np.arange(2018.17, 2018.72, 0.03), np.concatenate([np.arange(y - 0.13, y + 0.81, 0.13) for y in range(2019, 2027)])]) - T0


# -- data ---------------------------------------------------------------------------------------------------
def gaia():
    d = pd.read_csv(HERE / "gaia_transits.csv"); a = np.radians(d.scan_angle_deg.to_numpy()); s, c, t = np.sin(a), np.cos(a), d.t_jyear.to_numpy() - T0
    return dict(name="gaia", t=t, y=d.w_mas.to_numpy(), F=np.column_stack([s, c, t * s, t * c]), plx=d.parallax_factor.to_numpy(), east=s, north=c,
                sig=d.sig_mas.to_numpy(), U=0.085 * d.colour_factor.to_numpy()[:, None])


def shared(mask, width):
    """An error of that size that the exposures in ``mask`` have in common, east and north independently."""
    v = np.asarray(mask, float) * width; z = 0 * v; return [np.r_[v, z], np.r_[z, v]]


def survey(name, d, U, scale):
    n = len(d); t, o, z = d.t_jyear.to_numpy() - T0, np.ones(n), np.zeros(n)
    for b in sorted(set(d.band.astype(str))):
        m = (d.band.astype(str) == b).to_numpy(float)
        if m.sum() >= 3:
            U.append(REFRACTION * np.r_[m * d.zx, m * d.zy])
    return dict(name=name, t=np.r_[t, t], y=np.r_[d.x_mas, d.y_mas], F=np.column_stack([np.r_[o, z], np.r_[z, o], np.r_[t, z], np.r_[z, t]]),
                plx=np.r_[d.pa, d.pd], east=np.r_[o, z], north=np.r_[z, o], sig=scale * np.tile(d.sig_mas, 2), U=np.column_stack(U))


def ground():
    d = pd.read_csv(HERE / "ground_positions.csv", keep_default_na=False); out = []
    p = d[d.survey == "ps1"].reset_index(drop=True); U = shared(p.t_jyear > 0, PS1["offset"])
    for night in sorted(set(p.field_or_night)):
        m = p.field_or_night == night; U += shared(m, PS1["early_night"] if p.season[m].iloc[0] <= 2010 else PS1["late_night"])
    for season in sorted(set(p.season)):
        U += shared(p.season == season, PS1["season"])
    out.append(survey("ps1", p, U, PS1["scale"]))
    r = d[d.survey.isin(["ptf", "sdss", "urat1"])].reset_index(drop=True); U = []
    for s in sorted(set(r.survey)):
        U += shared(r.survey == s, r.offset_sig_mas[r.survey == s].median())
    for _, q in r[r.season_sig_mas > 0].groupby(["survey", "season", "band"]):
        U += shared(r.index.isin(q.index), q.season_sig_mas.iloc[0])
    out.append(survey("ptf, sdss, urat1", r, U, 1.0))
    z = d[d.survey == "ztf"].reset_index(drop=True); t = z.t_jyear.to_numpy() - T0; f = z.field_or_night.astype(str); s = z.season.astype(str); U = shared(t < 99, ZTF["offset"])
    for k in sorted(set(f)):
        U += shared((f == k) * (t - 4.5), ZTF["field_drift"])
    for key, width in ((z.band + f, ZTF["field_band"]), (s + f, ZTF["season_field"]), (s + z.band + f, ZTF["season_band_field"])):
        for k in sorted(set(key)):
            U += shared(key == k, width)
    b = survey("ztf", z, U, ZTF["scale"]); b["nodes"] = True; out.append(b)
    return out


# -- model --------------------------------------------------------------------------------------------------
def kepler(M, e):
    M = (M + np.pi) % (2 * np.pi) - np.pi; E = M + np.sign(M) * 0.85 * e
    for _ in range(60):
        f, g = E - e * np.sin(E) - M, 1 - e * np.cos(E); h = e * np.sin(E); step = f / g; step = f / (g - 0.5 * step * h); E = E - step
        if np.abs(step).max() < 1e-12:
            break
    return E


def cubic(t, k=4):
    """Weights that interpolate values at NODES to the times t: the orbit is smooth, and 4,497 exposures need not be evaluated singly."""
    j = np.clip(np.searchsorted(NODES, t) - k // 2, 0, len(NODES) - k); at = j[:, None] + np.arange(k); x = NODES[at]; w = np.ones((len(t), k))
    for a in range(k):
        for b in range(k):
            if a != b:
                w[:, a] *= (t - x[:, b]) / (x[:, a] - x[:, b])
    m = np.zeros((len(t), len(NODES))); m[np.arange(len(t))[:, None], at] = w; return m


class Model:
    def __init__(self, blocks):
        parts = []
        for b in blocks:
            w = 1 / b["sig"] ** 2; U = b["U"]; small = np.linalg.inv(np.eye(U.shape[1]) + U.T @ (U * w[:, None]))
            if b.get("nodes"):
                t, S = NODES, cubic(b["t"])
            else:
                t, i = np.unique(b["t"], return_inverse=True); S = np.zeros((len(b["t"]), len(t))); S[np.arange(len(i)), i] = 1
            M = np.column_stack([b["F"], b["plx"], S * b["east"][:, None], S * b["north"][:, None], b["y"]]); W = M * w[:, None]
            K = M.T @ W - (W.T @ U) @ small @ (U.T @ W); s = 1 / np.sqrt(np.diag(K) + 1e-300); lam, v = np.linalg.eigh(K * s[:, None] * s)      # M' C^-1 M
            ok = lam > lam.max() * 1e-14; parts.append((t, (v[:, ok] * np.sqrt(lam[ok])).T / s)); n = len(t)
        self.names = [b["name"] for b in blocks]; self.edges = np.cumsum([0] + [len(R) for _, R in parts]); self.t = np.concatenate([t for t, _ in parts])
        E, N = np.zeros((2, self.edges[-1], len(self.t))); j = 0
        for (t, R), i in zip(parts, self.edges):
            n = len(t); E[i:i + len(R), j:j + n] = R[:, 5:5 + n]; N[i:i + len(R), j:j + n] = R[:, 5 + n:5 + 2 * n]; j += n
        F, plx, y = (np.concatenate([R[:, k] for _, R in parts]) for k in (slice(0, 4), 4, -1)); self.raw = F, plx, E, N, y
        Q = np.linalg.qr(F)[0]; plx, E, N, y = (m - Q @ (Q.T @ m) for m in (plx, E, N, y)); self.yy, self.pp, self.yp = y @ y, plx @ plx, y @ plx
        self.EE, self.EN, self.NN, self.pE, self.pN, self.yE, self.yN = E.T @ E, E.T @ N, N.T @ N, E.T @ plx, N.T @ plx, E.T @ y, N.T @ y
        self.chi2_single = self.yy - self.yp ** 2 / self.pp

    def xy(self, P, e, tp):
        P, e, tp = (np.atleast_1d(np.asarray(v, float))[:, None] for v in (P, e, tp)); E = kepler(2 * np.pi * (self.t - tp) / P, e)
        return np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)

    def solve(self, P, e, tp):
        """Chi-squared, the best parallax, A, B, F, G, and their normal matrix, for each trial orbit."""
        X, Y = self.xy(P, e, tp); H, r = np.empty((len(X), 5, 5)), np.empty((len(X), 5)); H[:, 0, 0], r[:, 0] = self.pp, self.yp
        side = [(X, "N"), (X, "E"), (Y, "N"), (Y, "E")]; G = dict(NN=self.NN, EE=self.EE, EN=self.EN, NE=self.EN.T)
        for i, (u, a) in enumerate(side, 1):
            H[:, 0, i] = H[:, i, 0] = u @ (self.pN if a == "N" else self.pE); r[:, i] = u @ (self.yN if a == "N" else self.yE)
            for j, (v, b) in enumerate(side[i - 1:], i):
                H[:, i, j] = H[:, j, i] = np.einsum("ij,ij->i", u @ G[a + b], v)
        b = np.linalg.solve(H, r[..., None])[..., 0]; return self.yy - np.einsum("ij,ij->i", r, b), b, H

    def by_block(self, P, e, tp):
        F, plx, E, N, y = self.raw; X, Y = self.xy(P, e, tp); b = self.solve(P, e, tp)[1][0]
        z = y - plx * b[0] - E @ (b[2] * X[0] + b[4] * Y[0]) - N @ (b[1] * X[0] + b[3] * Y[0]); z = z - F @ np.linalg.lstsq(F, z, rcond=None)[0]
        return {n: float(z[i:j] @ z[i:j]) for n, i, j in zip(self.names, self.edges, self.edges[1:])}

    def best(self, period=None):
        """The best orbit, or the best one with that period: (chi-squared, P, e, tp)."""
        def orbit(v):
            return (np.exp(v[0]) if period is None else period), 1 - np.exp(-np.exp(v[1])), v[2]
        out = []
        for P, e, tp in ((12.0, 0.83, 0.69), (16.4, 0.875, 0.687), (20.0, 0.97, 0.74), (40.0, 0.95, 0.72)):
            v = np.array([np.log(P), np.log(-np.log(1 - e)), tp])
            for _ in range(3):
                r = minimize(lambda q: self.solve(*orbit(q))[0][0] if 1.0 < orbit(q)[0] < 2000 and q[1] < 2.0 else 1e9, v, method="Nelder-Mead",
                             options=dict(xatol=1e-7, fatol=1e-8, maxiter=3000)); v = r.x
            out.append((float(r.fun), *map(float, orbit(v))))
        return min(out)


# -- what an orbit says -------------------------------------------------------------------------------------
def elements(b):
    A, B, F, G = np.asarray(b).T[1:]; u, v = np.hypot(A + G, B - F) / 2, np.hypot(A - G, B + F) / 2; a = u + v
    return a, np.arccos(np.clip((u * u - v * v) / a ** 2, -1, 1)), (np.arctan2(B - F, A + G) - np.arctan2(B + F, A - G)) / 2


def dark_mass(f, m1):
    m = (f + m1) ** 2 / f
    for _ in range(80):
        m = m - (m ** 3 - f * (m1 + m) ** 2) / (3 * m * m - 2 * f * (m1 + m))
    return m


def describe(model, o):
    chi2, P, e, tp = o; _, b, H = model.solve(P, e, tp); a, i, _ = (v[0] for v in elements(b)); plx = b[0, 0]
    return dict(chi2=chi2, period_yr=P, eccentricity=e, periastron=tp + T0, a0_mas=a, inclination_deg=np.degrees(i), parallax_mas=plx, parallax_err=np.linalg.inv(H[0])[0, 0] ** 0.5,
                mass_function=(a / plx) ** 3 / P ** 2, photocentre_scale=a / P ** (2 / 3), chi2_by_data=model.by_block(P, e, tp))


def posterior(model, seed=11, k=17, each=16, shortest=4.5, longest=1000.0):
    """Percentiles under priors flat in ln P, e and the companion's mass (0.05 to 30), random orientation, and the absolute magnitude of the BP/RP spectrum."""
    u = qmc.Sobol(3, scramble=True, seed=seed).random_base2(k); rng = np.random.default_rng(seed)
    P = shortest * (longest / shortest) ** u[:, 0]; e = 1 - 10 ** (-3.5 * u[:, 1]); tp = 2017.9 - T0 + 0.6 * u[:, 2]; r = [model.solve(P[i:i + 1024], e[i:i + 1024], tp[i:i + 1024]) for i in range(0, len(P), 1024)]
    chi2, b, H = (np.concatenate(v) for v in zip(*r)); ok = np.flatnonzero(chi2 < chi2.min() + 26); L = np.linalg.cholesky(np.linalg.inv(H[ok]))
    b = (b[ok][:, None] + np.einsum("nij,nkj->nki", L, rng.standard_normal((len(ok), each, 5)))).reshape(-1, 5)
    lw = np.repeat(-0.5 * (chi2[ok] + np.linalg.slogdet(H[ok])[1]) + np.log((1 - e[ok]) / P[ok]), each); P, e, tp = (np.repeat(v[ok], each) for v in (P, e, tp))
    m = b[:, 0] > 0.05; b, lw, P, e, tp = b[m], lw[m], P[m], e[m], tp[m]
    a, i, om = elements(b); plx = b[:, 0]; MG = G0 + 5 * np.log10(plx) - 10; m1 = np.interp(MG, *M1_OF_MG); f = (a / plx) ** 3 / P ** 2; m2 = dark_mass(f, m1); si = np.sin(i)
    table = pd.read_csv(HERE / "absolute_magnitude.csv"); prior = np.interp(MG, table.MG, table.density, left=0, right=0)
    with np.errstate(divide="ignore", invalid="ignore"):                              # to flat priors in the mass and the orientation
        lw = lw + np.log(3 * f * (m2 + m1) ** 3 / (m2 ** 2 * (m2 + 3 * m1) * a ** 4 * si ** 2 * plx)) + np.log(prior)
    lw[(m2 < 0.05) | (m2 > 30) | ~np.isfinite(lw)] = -np.inf; w = np.exp(lw - lw.max()); w /= w.sum()

    def q(v):
        j = np.argsort(v); return [float(x) for x in np.interp([0.025, 0.16, 0.5, 0.84, 0.975], np.cumsum(w[j]), v[j])]

    def rv(year):
        E = kepler(2 * np.pi * (year - T0 - tp) / P, e)
        return 2 * np.pi * 4.740470463 * a / plx * si / P * (-np.sin(E) * np.sin(om) + np.sqrt(1 - e * e) * np.cos(E) * np.cos(om)) / (1 - e * np.cos(E))
    out = dict(period_yr=q(P), eccentricity=q(e), periastron=q(tp + T0), next_periastron=q(tp + T0 + P), a0_mas=q(a), inclination_deg=q(np.degrees(i)), parallax_mas=q(plx), companion_mass=q(m2),
               periastron_separation_au=q(((m1 + m2) * P ** 2) ** (1 / 3) * (1 - e)), chance_mass_below_2p2=float(w[m2 < 2.2].sum()), chance_mass_above_5=float(w[m2 > 5].sum()), effective_draws=float(1 / (w @ w)))
    for years in (1, 2, 3):
        d = np.abs(rv(2027.25 + years) - rv(2027.25)); out["velocity_change_%d_yr_kms" % years] = q(d); out["chance_above_1_kms_%d_yr" % years] = float(w[d > 1].sum())
    return out


if __name__ == "__main__":
    g = gaia(); alone, everything = Model([g]), Model([g] + ground()); R = dict(transits=len(g["y"]), ground_positions=len(pd.read_csv(HERE / "ground_positions.csv")))
    R["gaia_single_star_chi2"] = float(alone.chi2_single); R["gaia_orbit"] = describe(alone, alone.best()); best = everything.best(); R["joint_orbit"] = describe(everything, best)
    periods = [6.0, 7.5, 10.0, 12.0, 20.0, 30.0, 55.0, 100.0]; R["chi2_rise_at_period"] = {str(p): everything.best(p)[0] - best[0] for p in periods}
    c = pd.read_csv(HERE / "comparison_stars.csv"); gain = c.chi2_gain_of_an_orbit; R["comparison_stars"] = dict(number=len(c), median_gain=float(gain.median()), largest_gain=float(gain.max()))
    R["percentiles"] = [2.5, 16, 50, 84, 97.5]; R["posterior_gaia"] = posterior(alone); R["posterior_all"] = posterior(everything)
    R = json.loads(json.dumps(R), parse_float=lambda v: float("%.7g" % float(v))); (HERE / "results.json").write_text(json.dumps(R, indent=1) + "\n", newline="\n"); print(json.dumps(R, indent=1))
