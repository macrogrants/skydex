"""Orbit search in ELG-64's Gaia DR4 per-transit along-scan astrometry (numpy only).

Conventions (Gaia DR4 epoch astrometry data model):
  t    days from J2017.5 (barycentric TCB); tau = t / 365.25
  w    along-scan position (mas) relative to the reference point (ra0, dec0)
  base model  w = dra* sin(psi) + ddec cos(psi) + parallax pf + tau (pmra* sin(psi) + pmdec cos(psi)) + colour cf
  the colour coefficient has a Gaussian prior of 0.085 (the AGIS pseudocolour prior)
  orbit (Thiele-Innes)  A X cos(psi) + B X sin(psi) + F Y cos(psi) + G Y sin(psi),  X = cos E - e,  Y = sqrt(1-e^2) sin E
  sky offsets of the photocentre: dra* = B X + G Y, ddec = A X + F Y

Eclipse-phased orbits: an eclipse needs i ~ 90 deg, so the star moves on the sky along one line (the line of
nodes) as  s(t) = a1 (r/a) cos(nu + omega), and conjunction (s = 0, the companion in front) is at the eclipse
midpoint t_c. For each (P, e, omega) the time of periastron follows from nu(t_c) = 90 deg - omega, and the
two components of a1 along the line of nodes enter linearly:  [s(t) sin(psi), s(t) cos(psi)].
"""
import math

import numpy as np

YR = 365.25
COLOUR_PRIOR = 0.085
T_GAIA_TO_J2017P5 = -2739.375          # t (days from J2017.5) = t_gaia (BJD - 2455197.5) - 2739.375


def load(path, err="s"):
    """Per-transit table; err = 's' (formal centroid errors) or 's_agis' (with AGIS's excess noise added per CCD)."""
    import csv
    rows = list(csv.DictReader(open(path)))
    f = lambda k: np.array([float(r[k]) for r in rows])
    return dict(t=f("t"), psi=np.radians(f("psi")), pf=f("pf"), w=f("w"), s=f(err), cf=f("cf"), n=f("n"))


def base(d, order=1):
    """Design columns: position (2), parallax, then polynomial motion terms up to `order` (1 = PM), colour last."""
    sp, cp, tau = np.sin(d["psi"]), np.cos(d["psi"]), d["t"] / YR
    cols = [sp, cp, d["pf"]]
    fact = 1.0
    for k in range(1, order + 1):
        fact *= k
        cols += [tau ** k / fact * sp, tau ** k / fact * cp]
    cols.append(d["cf"])
    return np.column_stack(cols)


def wls(X, y, sig):
    """Weighted least squares with the colour prior on the last column; returns beta, cov, chi2 (data part)."""
    Xa = np.vstack([X / sig[:, None], np.eye(X.shape[1])[-1] / COLOUR_PRIOR])
    ya = np.append(y / sig, 0.0)
    q, r = np.linalg.qr(Xa)
    beta = np.linalg.solve(r, q.T @ ya)
    cov = np.linalg.inv(r.T @ r)
    res = (y - X @ beta) / sig
    return beta, cov, float(res @ res)


def ml_jitter(d, X):
    """Maximum-likelihood extra per-transit noise (mas) for design X."""
    def nll(j):
        sig = np.sqrt(d["s"] ** 2 + j ** 2)
        _, _, c2 = wls(X, d["w"], sig)
        return 0.5 * c2 + np.sum(np.log(sig))
    grid = np.concatenate([[0.0], np.geomspace(0.002, 2.0, 120)])
    v = [nll(j) for j in grid]
    k = int(np.argmin(v))
    lo, hi = grid[max(k - 1, 0)], grid[min(k + 1, len(grid) - 1)]
    for _ in range(40):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if nll(m1) < nll(m2):
            hi = m2
        else:
            lo = m1
    j = 0.5 * (lo + hi)
    return (0.0 if nll(0.0) <= nll(j) else j), min(nll(0.0), nll(j))


def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def ti_columns(d, P, e, tp):
    E = kepler_E(2 * np.pi * (d["t"] - tp) / P, e)
    X, Y = np.cos(E) - e, math.sqrt(1 - e * e) * np.sin(E)
    sp, cp = np.sin(d["psi"]), np.cos(d["psi"])
    return np.column_stack([X * cp, X * sp, Y * cp, Y * sp])


def periodogram(d, sig, P_grid, e_grid=(0.0, 0.3, 0.6, 0.85), n_tp=12, y=None):
    """Max over (e, Tp) of chi2(5p) - chi2(5p + Thiele-Innes) at each period."""
    y = d["w"] if y is None else y
    X5 = base(d, 1)
    _, _, c5 = wls(X5, y, sig)
    out = np.zeros(len(P_grid)); best = []
    for k, P in enumerate(P_grid):
        bmax, barg = -1.0, None
        for e in e_grid:
            for tp in np.linspace(0, P, n_tp, endpoint=False):
                _, _, c = wls(np.column_stack([X5[:, :-1], ti_columns(d, P, e, tp), X5[:, -1]]), y, sig)
                if c5 - c > bmax:
                    bmax, barg = c5 - c, (e, tp)
        out[k] = bmax; best.append(barg)
    return out, best


def eclipse_u(t_days, P_days, e, omega, t_c):
    """(r/a) cos(nu + omega) for an orbit with conjunction (nu + omega = 90 deg) at t_c."""
    nu_c = math.pi / 2 - omega
    E_c = 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu_c / 2), math.sqrt(1 + e) * math.cos(nu_c / 2))
    M_c = E_c - e * math.sin(E_c)
    E = kepler_E(M_c + 2 * np.pi * (t_days - t_c) / P_days, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return (1 - e * np.cos(E)) * np.cos(nu + omega)


def eclipse_fit(d, sig, P_yr, e, omega, t_c):
    """Fit 5p + colour + the two along-node components; returns a1 (mas), the larger 1-sigma axis (mas), dchi2."""
    X5 = base(d, 1)
    _, _, c5 = wls(X5, d["w"], sig)
    u = eclipse_u(d["t"], P_yr * YR, e, omega, t_c)
    sp, cp = np.sin(d["psi"]), np.cos(d["psi"])
    X = np.column_stack([X5[:, :-1], u * sp, u * cp, X5[:, -1]])
    b, cov, c = wls(X, d["w"], sig)
    a = math.hypot(b[5], b[6])
    smax = math.sqrt(float(np.linalg.eigvalsh(cov[5:7, 5:7])[-1]))
    return a, smax, c5 - c


def m2_from_a1(a1_mas, P_yr, m1, d_kpc):
    """Dark-companion mass (Msun) whose photocentre (= primary) orbit has semi-major axis a1."""
    target = a1_mas * d_kpc / P_yr ** (2 / 3)
    lo, hi = 0.0, 1000.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if mid / (m1 + mid) ** (2 / 3) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
