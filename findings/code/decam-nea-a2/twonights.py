#!/usr/bin/env python3
"""twonights.py: is the object seen in two nights one asteroid? Measured straight from the calibrated single images.

Companion of trackcheck.py (same loader, same comparison of "on" with "off" images). No difference images, no stacks,
no block centroids, own orbit code. Two steps:
 measure()  slides a trail-shaped template over every single image of a night and finds the exact path relative to the
            straight reference track:  along(h) = a + r h + q h^2/2,  across(h) = c + rc h + qc h^2/2  (arcsec, h = hours from t0).
            Its errors come from trails planted with known paths beside the track in the same images.
 link()     fits one orbit (Sun, Earth, Moon; light time; observer on the turning Earth) directly to the images of both
            nights, and compares it with two free paths that know nothing of each other. If it is one asteroid, the orbit
            must do as well as the two free paths, apart from noise: loss = S1^2 + S2^2 (free) - S1^2 - S2^2 (one orbit).
            The free paths have 8 numbers a night, the orbit 6 in all, so the loss should be near 10.
 alone()    uses one night only: which distances does the bend of its path allow?
Positions: A3's ten public ones, or a JSON list of ten [UTC, RA, Dec] rows (five per night) in the file named by NEA_POSITIONS.
"""
import json, os, sys, warnings
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.ndimage import spline_filter, map_coordinates
from scipy.optimize import least_squares, minimize, minimize_scalar
from scipy.stats import chi2
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric
from astropy.utils import iers
import astropy.units as u
import trackcheck as tc
iers.conf.auto_download = False
warnings.filterwarnings("ignore")

# ---------------------------------------------------------------- one night: the path
BOX = np.array([4.5, 2.0, 2.5, 1.3, 0.5, 0.6])            # half-widths searched: a, r, q, c, rc, qc
STEP0 = np.array([0.7, 0.4, 0.5, 0.25, 0.12, 0.15])
KAL, KAC = tc.DA[1] - tc.DA[0], tc.DC[1] - tc.DC[0]
CLIP = float(os.environ.get("NEA_CLIP", 6))               # cap on one image's S/N; raise it (15) for objects that single images show at S/N above 3


def path(p, h):
    return p[..., 0:1] + p[..., 1:2] * h + p[..., 2:3] * h * h / 2, p[..., 3:4] + p[..., 4:5] * h + p[..., 5:6] * h * h / 2


def maps(ex, keep=None):
    """One S/N map per image over the (along, across) offsets, with one noise value per image."""
    Z, M, ks = [], [], []
    for k in sorted(ex["store"]):
        on, off, b, m = ex["store"][k]; z = on - b
        if (keep is not None and k not in keep) or np.isfinite(z).mean() < 0.8 or not np.isfinite(m).any():
            continue
        s = np.nanpercentile(m, 75); Z.append(np.nan_to_num(np.clip(z / s, -3, CLIP))); M.append(s); ks.append(k)
    M = np.array(M)
    return np.array(Z), np.median(M) / M, M, np.array(ks)


class Fit:
    def __init__(self, Z, w, h):
        self.Z, self.w, self.h, self.k = Z, w, h, np.arange(len(h), dtype=float)
        self.C = spline_filter(Z, order=3, mode="mirror"); self.n = np.sqrt((w ** 2).sum())

    def value(self, al, ac):
        x, y = (al - tc.DA[0]) / KAL, (ac - tc.DC[0]) / KAC
        v = map_coordinates(self.C, [self.k, np.clip(x, 0, len(tc.DA) - 1), np.clip(y, 0, len(tc.DC) - 1)], order=3, mode="mirror", prefilter=False)
        return np.where((x > -0.5) & (x < len(tc.DA) - 0.5) & (y > -0.5) & (y < len(tc.DC) - 0.5), v, 0)

    def total(self, al, ac):
        return float((self.w * self.value(al, ac)).sum() / self.n)

    def score(self, p):
        al, ac = path(np.asarray(p)[None], self.h)
        return self.total(al[0], ac[0])

    def coarse(self, n=6000, seed=1):
        P = np.random.default_rng(seed).uniform(-1, 1, (n, 6)) * BOX; P[:, [2, 5]] *= 0.6
        al, ac = path(P, self.h); ia, ic = np.rint((al - tc.DA[0]) / KAL).astype(int), np.rint((ac - tc.DC[0]) / KAC).astype(int)
        ok = (ia >= 0) & (ia < len(tc.DA)) & (ic >= 0) & (ic < len(tc.DC))
        v = self.Z[np.arange(len(self.h)), np.clip(ia, 0, len(tc.DA) - 1), np.clip(ic, 0, len(tc.DC) - 1)]
        return P[np.argsort(-(np.where(ok, v, 0) * self.w).sum(1))[:4]]

    def local(self, p0, step=STEP0):
        q = minimize(lambda p: -self.score(p), p0, method="Nelder-Mead",
                     options=dict(initial_simplex=np.vstack([p0, p0 + np.diag(step)]), maxiter=900, xatol=0.01, fatol=0.002))
        return q.x, -q.fun

    def best(self):
        p, s = max((self.local(p) for p in self.coarse()), key=lambda t: t[1])
        return self.local(p, STEP0 / 3)


    def free(self, p6):
        """Best smooth path of any shape up to third order: total S/N."""
        g = lambda x: self.total(*[u[0] + c * self.h ** 3 / 6 for u, c in zip(path(x[None, :6], self.h), x[6:])])
        x = np.r_[p6, 0, 0]; st = np.r_[STEP0, 0.35, 0.12]
        for f in (1, 0.4):
            q = minimize(lambda x: -g(x), x, method="Nelder-Mead", options=dict(initial_simplex=np.vstack([x, x + np.diag(st * f)]), maxiter=2000, xatol=0.01, fatol=0.002)); x = q.x
        return -q.fun


def measure(name, images, chips, track, times, exptime=120.0, fwhm=1.2, nplant=120, nboot=200, seed=17, minuse=0.9, save=None, log=print):
    times = np.sort(np.asarray(times)); H = (times - track.t0) * 24; L = track.rate * exptime / 3600
    bank = tc.Bank(L, fwhm); rng = np.random.default_rng(seed); tr = [track.at(times)]; s0, c0 = np.sin(track.pa), np.cos(track.pa)
    for _ in range(nplant):                                           # beside the track, so that they stay on the same images
        al, ac = rng.uniform(-60, 60), rng.uniform(25, 250) * rng.choice((-1, 1)); tr.append(track.at(times, al * s0 + ac * c0, al * c0 - ac * s0))
    res = tc.collect(images, chips, tr, bank, track.pa, times); main = tc.excess(res, times, 0)
    Z, w, M, ks = maps(main); F = Fit(Z, w, H[ks]); p, S = F.best(); chip = main["chip"][ks]
    amp = float(S * F.n / (w / M).sum())                             # mean flux of the object in cutout units
    boot = []
    for _ in range(nboot):
        i = rng.integers(0, len(ks), len(ks)); boot.append(Fit(Z[i], w[i], H[ks][i]).local(p, STEP0 / 2)[0])
    boot = np.array(boot); diff, loss, Sp = [], [], []
    for j in range(1, nplant + 1):
        q = rng.uniform(-1, 1, 6) * np.array([2, 0.6, 1.3, 0.6, 0.2, 0.3]); al, ac = path(q[None], H)
        pl = np.array([amp * (bank.W @ tc.weights(L, fwhm, al[0, k], ac[0, k]).ravel().astype(np.float32) / (bank.W ** 2).sum(1))
                       for k in range(len(times))], np.float32).reshape(len(times), len(tc.DA), len(tc.DC))
        z_, w_, _, k_ = maps(tc.excess(res, times, j, plant=pl), set(ks))
        if len(k_) < minuse * len(ks):
            continue
        G = Fit(z_, w_, H[k_]); f, s = G.best(); diff.append(f - q); loss.append(G.free(f) ** 2 - G.score(q) ** 2); Sp.append(s)
    diff = np.array(diff); m = np.median(diff, 0); sd = 1.4826 * np.median(abs(diff - m), 0) + 1e-9; ok = (abs(diff - m) < 5 * sd).all(1)
    v = F.value(*[x[0] for x in path(p[None], H[ks])])
    out = dict(name=name, t0_mjd_utc=track.t0, images=len(ks), total_sn=round(S, 2), positive=int((v > 0).sum()), median_sn=round(float(np.median(v)), 2),
               chips={str(c): [int((chip == c).sum()), int((v[chip == c] > 0).sum()), round(float(np.median(v[chip == c])), 2)] for c in sorted(set(chip))},
               path=[round(float(x), 4) for x in p], error_bootstrap=[round(float(x), 4) for x in 1.4826 * np.median(abs(boot - np.median(boot, 0)), 0)],
               planted=dict(n=len(diff), failed=int((~ok).sum()), median_total_sn=round(float(np.median(Sp)), 2), bias=[round(float(x), 4) for x in diff[ok].mean(0)],
                            error=[round(float(x), 4) for x in diff[ok].std(0, ddof=1)], cov=[[float(f"{x:.4g}") for x in r] for r in np.cov(diff[ok].T)],
                            loss_median=round(float(np.median(loss)), 2), loss_95=round(float(np.percentile(loss, 95)), 2)))
    if save:
        np.savez_compressed(save, Z=Z, w=w, h=H[ks], chip=chip.astype(str), out=json.dumps(out))
    log(json.dumps(out))
    return out


# ---------------------------------------------------------------- orbit
LOC = EarthLocation.from_geodetic(-70.80653 * u.deg, -30.16967 * u.deg, 2207 * u.m)
AU, CAUD = u.au, 173.144632674
GMS = 0.01720209895 ** 2; GME = GMS / 332946.05; GMM = GMS / 27068703.
PUBLIC = [("2020-10-20T00:15:25.448", 354.0805458, -5.5879659), ("2020-10-20T01:07:23.981", 354.0580829, -5.5094797),
          ("2020-10-20T02:07:00.364", 354.0322261, -5.4192891), ("2020-10-20T03:19:00.995", 354.0009859, -5.3104916),
          ("2020-10-20T03:58:34.400", 353.9838687, -5.2505598), ("2020-10-21T00:15:34.972", 353.5580321, -3.4820709),
          ("2020-10-21T00:56:19.258", 353.5422279, -3.4255813), ("2020-10-21T01:35:56.150", 353.5271494, -3.3708222),
          ("2020-10-21T02:37:48.976", 353.5032402, -3.2846350), ("2020-10-21T03:20:36.638", 353.4863433, -3.2246858)]
if os.environ.get("NEA_POSITIONS"):
    PUBLIC = [tuple(r) for r in json.load(open(os.environ["NEA_POSITIONS"]))]
PT = Time([p[0] for p in PUBLIC], scale="utc"); PRA = np.array([p[1] for p in PUBLIC]); PDE = np.array([p[2] for p in PUBLIC])
TRK = [tc.Track(PT.mjd[:5], PRA[:5], PDE[:5]), tc.Track(PT.mjd[5:], PRA[5:], PDE[5:])]


def bary(name, jd):
    return get_body_barycentric(name, Time(jd, format="jd", scale="tdb"), ephemeris="builtin").xyz.to_value(AU).T


def ephem(lo, hi):
    g = np.linspace(lo, hi, int((hi - lo) * 48) + 60)
    return [CubicSpline(g, bary(b, g)) for b in ("sun", "earth", "moon")]


T0 = float(PT.tdb.jd.mean()); NEAR = ephem(T0 - 3, T0 + 3)


def observer(mjd_utc):
    t = Time(mjd_utc, format="mjd", scale="utc")
    return t.tdb.jd, bary("earth", t.tdb.jd) + LOC.get_gcrs_posvel(t)[0].xyz.to_value(AU).T


def acc(t, y, S=NEAR):
    a = np.zeros(3)
    for GM, b in zip((GMS, GME, GMM), S):
        d = y[:3] - b(t); a -= GM * d / np.linalg.norm(d) ** 3
    return np.concatenate([y[3:], a])


def state(p):
    """p = RA, Dec (deg), their rates (deg/day), distance from Earth's centre (au) and its rate (au/day) at T0 -> barycentric state."""
    a, d = np.radians(p[0]), np.radians(p[1]); E = NEAR[1]
    R = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]); A = np.array([-np.sin(a), np.cos(a), 0]); D = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    return np.concatenate([E(T0) + p[4] * R, E(T0, 1) + p[5] * R + p[4] * (np.radians(p[2]) * np.cos(d) * A + np.radians(p[3]) * D)])


def predict(p, tdb, ob):
    y = state(p); kw = dict(method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
    f = solve_ivp(acc, (T0, max(tdb.max(), T0) + 0.02), y, **kw).sol; b = solve_ivp(acc, (T0, min(tdb.min(), T0) - 0.02), y, **kw).sol; tau = 0.0
    for _ in range(4):
        t = tdb - tau; v = np.where(t >= T0, f(np.maximum(t, T0))[:3], b(np.minimum(t, T0))[:3]).T - ob; rr = np.linalg.norm(v, axis=1); tau = rr / CAUD
    return np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360, np.degrees(np.arcsin(v[:, 2] / rr))


def relative(ra, de, mjd, n):
    """Sky positions minus the reference track of night n: arcsec along and across the reference motion."""
    t = TRK[n]; x, y = tc.gnomonic(ra, de, t.ra0, t.dec0); h = (mjd - t.t0) * 24; s, c = np.sin(t.pa), np.cos(t.pa)
    dx, dy = x - np.polyval(t.px, h), y - np.polyval(t.py, h)
    return dx * s + dy * c, dx * c - dy * s


def offsets(p, n, mjd, tob):
    return relative(*predict(p, *tob), mjd, n)


def elements(p):
    y = state(p); r, v = y[:3] - NEAR[0](T0), y[3:] - NEAR[0](T0, 1); e0 = np.radians(23.4392911)
    R = np.array([[1, 0, 0], [0, np.cos(e0), np.sin(e0)], [0, -np.sin(e0), np.cos(e0)]]); r, v = R @ r, R @ v
    rn = np.linalg.norm(r); a = 1 / (2 / rn - v @ v / GMS); h = np.cross(r, v); ev = np.cross(v, h) / GMS - r / rn; e = np.linalg.norm(ev)
    return dict(a=a, e=e, q=a * (1 - e), Q=a * (1 + e), i=np.degrees(np.arccos(h[2] / np.linalg.norm(h))), h=h, ev=ev)


SCALE = np.array([1e-3, 1e-3, 1e-3, 1e-3, 1e-2, 1e-3]); STEP = np.array([1e-5, 1e-5, 1e-5, 1e-5, 2e-4, 2e-5])


def solve(f, p0, k=6, **kw):
    J = lambda x: np.column_stack([(f(x + d) - f(x - d)) / (2 * d.max()) for d in np.diag(STEP[:k])])
    return least_squares(f, np.asarray(p0, float), jac=J, x_scale=SCALE[:k], xtol=1e-11, ftol=1e-11, gtol=1e-11, **kw)


def fit_positions(rhos=(0.03, 0.06, 0.12, 0.2, 0.35, 0.7)):
    """Best orbit through the ten reported positions, started from several distances."""
    m = PT.mjd; K = [slice(0, 5), slice(5, 10)]; tob = [observer(m[k]) for k in K]; dt = PT.tdb.jd[5:].mean() - PT.tdb.jd[:5].mean()
    obs = [np.concatenate(relative(PRA[k], PDE[k], m[k], n)) for n, k in enumerate(K)]
    f = lambda p: np.concatenate([np.concatenate(offsets(p, n, m[k], tob[n])) - obs[n] for n, k in enumerate(K)])
    s0 = [PRA.mean(), PDE.mean(), (PRA[5:].mean() - PRA[:5].mean()) / dt, (PDE[5:].mean() - PDE[:5].mean()) / dt]; best = None
    for r in rhos:
        for rd in (-0.05 * r, 0.05 * r):
            q = solve(f, [*s0, r, rd], max_nfev=60)
            if q.x[4] > 0 and (best is None or q.cost < best.cost):
                best = q
    return best.x


# ---------------------------------------------------------------- both nights
class Both:
    def __init__(self, nights):
        """nights: two dicts with Z, w, h, out (as saved by measure)."""
        self.r = [n["out"] if isinstance(n["out"], dict) else json.loads(str(n["out"])) for n in nights]
        self.F = [Fit(np.asarray(n["Z"], float), np.asarray(n["w"], float), np.asarray(n["h"], float)) for n in nights]
        self.mjd = [TRK[i].t0 + self.F[i].h / 24 for i in (0, 1)]; self.tob = [observer(m) for m in self.mjd]
        self.y, self.C, self.W, self.P = [], [], [], []
        for r, F in zip(self.r, self.F):
            N = r["planted"]["n"] - r["planted"]["failed"]; C = np.array(r["planted"]["cov"]) * (N - 1) / (N - 8)
            self.y.append(np.array(r["path"]) - r["planted"]["bias"]); self.C.append(C); self.W.append(np.linalg.cholesky(np.linalg.inv(C)).T)
            self.P.append(np.linalg.pinv(np.column_stack([np.ones_like(F.h), F.h, F.h ** 2 / 2])))

    def model(self, p, n):
        al, ac = offsets(p, n, self.mjd[n], self.tob[n])
        return np.r_[self.P[n] @ al, self.P[n] @ ac]

    def by_paths(self, p0):
        """One orbit fitted to the two measured paths (12 numbers, 6 unknowns)."""
        s = solve(lambda p: np.concatenate([self.W[n] @ (self.y[n] - self.model(p, n)) for n in (0, 1)]), p0, max_nfev=60)
        return s.x, 2 * s.cost, np.linalg.inv(s.jac.T @ s.jac)

    def by_images(self, p, C):
        """One orbit fitted straight to all images of both nights."""
        A = np.linalg.cholesky(C)
        for _ in range(6):
            b = [offsets(p, n, self.mjd[n], self.tob[n]) for n in (0, 1)]
            D = [[[(u1 - v1) for u1, v1 in zip(offsets(p + 0.5 * A[:, i], n, self.mjd[n], self.tob[n]), offsets(p - 0.5 * A[:, i], n, self.mjd[n], self.tob[n]))] for i in range(6)] for n in (0, 1)]
            D = [np.array(d) for d in D]                              # parameter, (along, across), image
            S = lambda x: [self.F[n].total(b[n][0] + x @ D[n][:, 0], b[n][1] + x @ D[n][:, 1]) for n in (0, 1)]
            f = lambda x: -(S(x)[0] ** 2 + S(x)[1] ** 2)
            q = minimize(f, np.zeros(6), method="Nelder-Mead", options=dict(initial_simplex=np.vstack([np.zeros(6), 0.8 * np.eye(6)]), maxiter=2500, xatol=0.01, fatol=0.01))
            p = p + A @ q.x
            if np.abs(q.x).max() < 0.1:
                break
        al = [offsets(p, n, self.mjd[n], self.tob[n]) for n in (0, 1)]
        return p, [self.F[n].total(*al[n]) for n in (0, 1)], al


    def alone(self, n, p, C, rhos=np.geomspace(0.05, 0.7, 19), nrd=11):
        """Best total S/N of bound orbits at each distance, from night n alone."""
        out = []; A = np.linalg.cholesky(np.array(self.C[n]))
        def fit(rho, rd, x4):
            for _ in range(3):
                q = np.r_[x4, rho, rd]; b = offsets(q, n, self.mjd[n], self.tob[n]); D = []
                for i in range(4):
                    d = np.zeros(6); d[i] = 1e-4; u1, v1 = offsets(q + d, n, self.mjd[n], self.tob[n]), offsets(q - d, n, self.mjd[n], self.tob[n]); D.append([(u1[0] - v1[0]) / 2, (u1[1] - v1[1]) / 2])
                D = np.array(D); M = np.array([[*(self.P[n] @ d[0]), *(self.P[n] @ d[1])] for d in D])      # effect on the path numbers
                W = self.W[n]; y = self.y[n] - np.r_[self.P[n] @ b[0], self.P[n] @ b[1]]; x0 = np.linalg.lstsq((W @ M.T), W @ y, rcond=None)[0]
                f = lambda x: -self.F[n].total(b[0] + x @ D[:, 0], b[1] + x @ D[:, 1]); st = np.linalg.pinv(M.T) @ np.diag(np.sqrt(np.diag(self.C[n]))); st = st[:, [0, 1, 3, 4]].T
                z = minimize(f, x0, method="Nelder-Mead", options=dict(initial_simplex=np.vstack([x0, x0 + st]), maxiter=500, xatol=1e-3, fatol=0.005)); x4 = x4 + z.x * 1e-4
                if np.abs(z.x * 1e-4).max() < 3e-4:
                    break
            return -z.fun, x4
        for rho in rhos:
            best = -9
            for rd in np.linspace(-0.02, 0.02, nrd) * (rho / 0.18) ** 0.7:
                e = elements(np.r_[p[:4], rho, rd])
                if e["a"] < 0 or e["e"] > 0.99:
                    continue
                try:
                    best = max(best, fit(rho, rd, np.array(p[:4]))[0])
                except Exception:
                    pass
            out.append([rho, best])
        return np.array(out)


def link(nights, log=print, full=True):
    B = Both(nights); p0 = fit_positions(); p1, x2, C = B.by_paths(p0); p, S, al = B.by_images(p1, C); free = [r["total_sn"] for r in B.r]
    plain = [B.F[n].score(B.r[n]["path"]) for n in (0, 1)]; free = [B.F[n].free(np.array(B.r[n]["path"])) for n in (0, 1)]; loss = free[0] ** 2 + free[1] ** 2 - S[0] ** 2 - S[1] ** 2
    c = np.mean([r["planted"]["loss_median"] for r in B.r]) / chi2.median(8)          # how much noisier than ideal, from the planted trails
    e = elements(p); out = dict(names=[r["name"] for r in B.r], free_sn=np.round(free, 2).tolist(), one_orbit_sn=np.round(S, 2).tolist(), loss=round(loss, 1), scale=round(c, 2),
        probability=float(f"{chi2.sf(max(loss, 0) / c, 10):.2g}"), gain_over_parabolas=round(S[0] ** 2 + S[1] ** 2 - plain[0] ** 2 - plain[1] ** 2, 1), chi2_paths=round(x2, 1), probability_paths=float(f"{chi2.sf(x2, 6):.2g}"),
        distance_au=[round(p[4], 4), round(float(np.sqrt(C[4, 4])), 4)], **{k: round(float(e[k]), 4) for k in "aeqQi"})
    if full:
        for n in (0, 1):
            v = B.F[n].value(*al[n]); out[f"night{n+1}"] = dict(images=len(v), positive=int((v > 0).sum()), median_sn=round(float(np.median(v)), 2), path_measured=np.round(B.y[n], 2).tolist(),
                error=np.round(np.sqrt(np.diag(B.C[n])), 2).tolist(), path_of_orbit=np.round(np.r_[B.P[n] @ al[n][0], B.P[n] @ al[n][1]], 2).tolist())
    if log:
        log(json.dumps(out))
    return out, p, C, B
