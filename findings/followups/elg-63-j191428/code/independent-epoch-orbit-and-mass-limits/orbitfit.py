"""Joint Keplerian fits of Gaia DR4 per-transit along-scan astrometry, epoch radial velocities
and pre-Gaia catalogue positions, for orbits longer than the Gaia DR4 baseline.

numpy + scipy only. Conventions (as in the Gaia DR4 epoch astrometry data model):
  t   days from J2017.5 (barycentric TCB), tau = t / 365.25
  w   along-scan position [mas] relative to the reference point (ra0, dec0)
  model w = dra* sin(psi) + ddec cos(psi) + parallax pf + tau (pmra* sin + pmdec cos)
            + colour cf + orbit
  orbit Thiele-Innes: A X cos + B X sin + F Y cos + G Y sin, X = cos E - e, Y = sqrt(1-e^2) sin E
  sky offsets of the orbit: dra* = B X + G Y, ddec = A X + F Y
  line-of-sight position z = C X + H Y (C = a sin w sin i, H = a cos w sin i), positive away
  from the observer, so v = dz/dt = K [cos(nu + w) + e cos w].
The colour coefficient has a Gaussian prior of 0.085 (the AGIS pseudocolour prior).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import least_squares, minimize_scalar

YR = 365.25
AU_PER_DAY_KMS = 1.495978707e8 / 86400.0
COLOUR_PRIOR_SIGMA = 0.085


class Epochs:
    """Per-transit along-scan data: t [d from J2017.5], psi [deg], pf, w [mas], s [mas], cf."""

    def __init__(self, t, psi_deg, pf, w, s, cf):
        self.t = np.asarray(t, float)
        self.psi = np.radians(np.asarray(psi_deg, float))
        self.pf = np.asarray(pf, float)
        self.w = np.asarray(w, float)
        self.s = np.asarray(s, float)
        self.cf = np.asarray(cf, float)
        self.sin_psi, self.cos_psi = np.sin(self.psi), np.cos(self.psi)
        self.n = self.t.size

    def take(self, mask):
        return Epochs(self.t[mask], np.degrees(self.psi[mask]), self.pf[mask], self.w[mask], self.s[mask], self.cf[mask])

    def shifted(self, dt_days):
        return Epochs(self.t + dt_days, np.degrees(self.psi), self.pf, self.w, self.s, self.cf)

    def base_design(self):
        tau = self.t / YR
        return np.column_stack([self.sin_psi, self.cos_psi, self.pf, tau * self.sin_psi, tau * self.cos_psi, self.cf])


# ------------------------------------------------------------------ polynomial (single-star, acceleration, jerk)
def poly_fit(ep: Epochs, order: int, jitter: float, harmonics=()):
    """order 1: 5 parameters + colour; 2: + 1/2 g tau^2; 3: + 1/6 j tau^3. harmonics: extra k*psi terms."""
    tau = ep.t / YR
    cols = [ep.base_design()]
    if order >= 2:
        cols.append(np.column_stack([0.5 * tau ** 2 * ep.sin_psi, 0.5 * tau ** 2 * ep.cos_psi]))
    if order >= 3:
        cols.append(np.column_stack([tau ** 3 / 6 * ep.sin_psi, tau ** 3 / 6 * ep.cos_psi]))
    for k in harmonics:
        cols.append(np.column_stack([np.sin(k * ep.psi), np.cos(k * ep.psi)]))
    X = np.hstack(cols)
    sig = np.sqrt(ep.s ** 2 + jitter ** 2)
    prior = np.zeros((1, X.shape[1]))
    prior[0, 5] = 1.0 / COLOUR_PRIOR_SIGMA
    Xw = np.vstack([X / sig[:, None], prior])
    yw = np.concatenate([ep.w / sig, [0.0]])
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    cov = np.linalg.inv(Xw.T @ Xw)
    r = ep.w - X @ beta
    return beta, cov, float(np.sum((r / sig) ** 2)), r


def ml_jitter_poly(ep: Epochs, order: int, harmonics=()):
    def nll(j):
        _, _, chi, _ = poly_fit(ep, order, j, harmonics)
        return 0.5 * chi + 0.5 * np.sum(np.log(ep.s ** 2 + j ** 2))
    return float(minimize_scalar(nll, bounds=(0.0, 3.0), method="bounded").x)


# ------------------------------------------------------------------ Kepler pieces
def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def ti_from_campbell(a, i, w, W):
    cw, sw, cW, sW, ci, si = np.cos(w), np.sin(w), np.cos(W), np.sin(W), np.cos(i), np.sin(i)
    return (a * (cw * cW - sw * sW * ci), a * (cw * sW + sw * cW * ci), a * (-sw * cW - cw * sW * ci),
            a * (-sw * sW + cw * cW * ci), a * sw * si, a * cw * si)


def campbell_from_ti(A, B, F, G):
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    a = math.sqrt(u + math.sqrt(max(u * u - v * v, 0.0)))
    wpW = math.atan2(B - F, A + G)
    wmW = math.atan2(-B - F, A - G)
    return a, math.acos(float(np.clip(v / a ** 2, -1, 1))), 0.5 * (wpW + wmW), 0.5 * (wpW - wmW)


def solve_m2(f, m1):
    """Companion mass from the mass function f = M2^3 / (M1 + M2)^2."""
    f = np.asarray(f, float)
    m2 = np.maximum(f, 1e-6) ** (1 / 3) * (m1 + 1.0) ** (2 / 3)
    for _ in range(200):
        m2 = (f * (m1 + m2) ** 2) ** (1 / 3)
    return m2


class Joint:
    """Astrometry + RV (+ catalogue constraints) model.

    hist: list of (t_days, kind, value, err): kind 'a' / 'd' = position offset [mas] from (ra0, dec0)
    in ra* / dec at time t; 'pa' / 'pd' = long-baseline (systemic) proper motion [mas/yr].
    plx: parallax [mas] used to convert the photocentre orbit to au for the RV prediction.
    """

    def __init__(self, ep: Epochs, ast_jit, t_rv, v_rv, e_rv, rv_jit, plx, hist=()):
        self.ep = ep
        sig = np.sqrt(ep.s ** 2 + ast_jit ** 2)
        rows, y = [ep.base_design() / sig[:, None]], [ep.w / sig]
        self.hist = list(hist)
        if self.hist:
            hr, hy = [], []
            for (th, kind, val, err) in self.hist:
                r = np.zeros(6)
                if kind == "a":
                    r[0], r[3] = 1.0, th / YR
                elif kind == "d":
                    r[1], r[4] = 1.0, th / YR
                elif kind == "pa":
                    r[3] = 1.0
                elif kind == "pd":
                    r[4] = 1.0
                hr.append(r / err)
                hy.append(val / err)
            rows.append(np.array(hr))
            y.append(np.array(hy))
        prior = np.zeros((1, 6))
        prior[0, 5] = 1.0 / COLOUR_PRIOR_SIGMA
        rows.append(prior)
        y.append(np.zeros(1))
        self.Xw = np.vstack(rows)
        self.yw = np.concatenate(y)
        self.Q, _ = np.linalg.qr(self.Xw)
        self.sig_al = sig
        self.th = np.array([h[0] for h in self.hist])
        self.hk = np.array([h[1] for h in self.hist])
        self.herr = np.array([h[3] for h in self.hist])
        self.t_rv = np.asarray(t_rv, float)
        self.v_rv = np.asarray(v_rv, float)
        self.s_rv = np.sqrt(np.asarray(e_rv, float) ** 2 + rv_jit ** 2)
        self.plx = plx
        self.nres = ep.n + len(self.hist) + 1 + self.t_rv.size

    @staticmethod
    def _xy(t, P, e, tp):
        E = kepler_E(np.mod(2 * np.pi * (t - tp) / P, 2 * np.pi), e)
        return np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E), E

    def orbit_vectors(self, P, e, tp, a, i, w, W):
        A, B, F, G, C, H = ti_from_campbell(a, i, w, W)
        X, Y, _ = self._xy(self.ep.t, P, e, tp)
        al = (A * X + F * Y) * self.ep.cos_psi + (B * X + G * Y) * self.ep.sin_psi
        if self.hist:
            Xh, Yh, _ = self._xy(self.th, P, e, tp)
            h = np.where(self.hk == "a", B * Xh + G * Yh, A * Xh + F * Yh)
            h = np.where(np.isin(self.hk, ["pa", "pd"]), 0.0, h)
        else:
            h = np.zeros(0)
        _, _, Er = self._xy(self.t_rv, P, e, tp)
        Edot = (2 * np.pi / P) / (1 - e * np.cos(Er))
        vz = (-C * np.sin(Er) + H * np.sqrt(1 - e * e) * np.cos(Er)) * Edot / self.plx * AU_PER_DAY_KMS
        return al, h, vz

    def residuals(self, P, e, tp, a, i, w, W, s, parts=False):
        al, h, vz = self.orbit_vectors(P, e, tp, a, i, w, W)
        o = np.concatenate([al / self.sig_al, h / self.herr if self.hist else h, np.zeros(1)])
        yw = self.yw - o
        r_ast = yw - self.Q @ (self.Q.T @ yw)
        rr = self.v_rv - s * vz
        wts = 1 / self.s_rv ** 2
        gam = float(np.sum(wts * rr) / np.sum(wts))
        r_rv = (rr - gam) / self.s_rv
        if parts:
            beta = np.linalg.lstsq(self.Xw, yw, rcond=None)[0]
            return r_ast, r_rv, gam, beta
        return np.concatenate([r_ast, r_rv])

    @staticmethod
    def unpack(x, P_fix=None, s_fix=None):
        """x = [ln P (if free), sqrt(e) cos w, sqrt(e) sin w, M0, ln a, cos i, W, s (if free)]; M0 = mean anomaly at t = 0."""
        k = 0
        if P_fix is None:
            P, k = math.exp(x[0]), 1
        else:
            P = P_fix
        sc, ss, M0, lna, ci, W = x[k:k + 6]
        s = s_fix if s_fix is not None else x[k + 6]
        return (P, sc * sc + ss * ss, -M0 / (2 * np.pi) * P, math.exp(lna),
                math.acos(float(np.clip(ci, -1, 1))), math.atan2(ss, sc), W, s)

    def fit(self, x0, P_fix=None, s_fix=None, s_bounds=None):
        def f(x):
            P, e, tp, a, i, w, W, s = self.unpack(x, P_fix, s_fix)
            if e >= 0.95:
                return np.full(self.nres, 1e3)
            return self.residuals(P, e, tp, a, i, w, W, s)
        lo, hi = [-np.inf] * len(x0), [np.inf] * len(x0)
        k = 0 if P_fix is not None else 1
        lo[k + 4], hi[k + 4] = -1.0, 1.0
        if s_fix is None and s_bounds is not None:
            lo[k + 6], hi[k + 6] = s_bounds
            x0 = np.array(x0, float)
            x0[k + 6] = float(np.clip(x0[k + 6], s_bounds[0] + 1e-9, s_bounds[1] - 1e-9))
        r = least_squares(f, x0, bounds=(lo, hi), x_scale="jac", max_nfev=4000)
        return r.x, float(r.fun @ r.fun)


def start_points(J: Joint, P, s_fix=None, n_keep=6, e_list=(0.05, 0.25, 0.45, 0.65, 0.85), n_m0=8):
    """Linear Thiele-Innes fits on an (e, M0) grid at fixed P -> Campbell starts on both (w, W) branches."""
    ep = J.ep
    out = []
    for e in e_list:
        for M0 in np.linspace(0, 2 * np.pi, n_m0, endpoint=False):
            tp = -M0 / (2 * np.pi) * P
            X, Y, _ = J._xy(ep.t, P, e, tp)
            cols = np.column_stack([X * ep.cos_psi, X * ep.sin_psi, Y * ep.cos_psi, Y * ep.sin_psi]) / J.sig_al[:, None]
            if J.hist:
                Xh, Yh, _ = J._xy(J.th, P, e, tp)
                isa = J.hk == "a"
                hc = np.column_stack([np.where(isa, 0, Xh), np.where(isa, Xh, 0), np.where(isa, 0, Yh), np.where(isa, Yh, 0)])
                hc[np.isin(J.hk, ["pa", "pd"])] = 0.0
                cols = np.vstack([cols, hc / J.herr[:, None]])
            cols = np.vstack([cols, np.zeros((1, 4))])
            beta, *_ = np.linalg.lstsq(np.hstack([J.Xw, cols]), J.yw, rcond=None)
            a, i, w, W = campbell_from_ti(*beta[6:10])
            for flip in (0.0, np.pi):
                ww, WW = w + flip, W + flip
                _, _, vz = J.orbit_vectors(P, e, tp, a, i, ww, WW)
                wts = 1 / J.s_rv ** 2
                vzc = vz - np.sum(wts * vz) / np.sum(wts)
                vc = J.v_rv - np.sum(wts * J.v_rv) / np.sum(wts)
                s = float(np.sum(wts * vzc * vc) / max(np.sum(wts * vzc * vzc), 1e-30)) if s_fix is None else s_fix
                chi = float(np.sum(J.residuals(P, e, tp, a, i, ww, WW, s) ** 2))
                x = [math.sqrt(e) * math.cos(ww), math.sqrt(e) * math.sin(ww), M0, math.log(max(a, 1e-3)), math.cos(i), WW]
                if s_fix is None:
                    x.append(s)
                out.append((chi, x))
    out.sort(key=lambda z: z[0])
    return out[:n_keep]


def profile_P(J: Joint, P_grid, s_fix=1.0, s_bounds=None, n_keep=6):
    """Best fit at each fixed period. s_fix=1: dark companion; s_fix=None with s_bounds=(1, 20): K/K_dark >= 1."""
    res = []
    for P in P_grid:
        best = (np.inf, None)
        for _, x0 in start_points(J, P, s_fix=s_fix, n_keep=n_keep):
            if s_fix is None and x0[6] < 0:
                continue                         # the other (w, W) branch carries s > 0
            x, chi = J.fit(np.array(x0, float), P_fix=P, s_fix=s_fix, s_bounds=s_bounds)
            if chi < best[0]:
                best = (chi, x)
        res.append((P, best[0], best[1]))
    return res


def fit_fixed_mass(J: Joint, M2, M1, P_starts, n_keep=3):
    """Dark companion with the mass fixed: the photocentre semi-major axis follows from P (Kepler); P free."""
    f_req = M2 ** 3 / (M1 + M2) ** 2
    best = (np.inf, None)
    lo = [math.log(2 * YR), -np.inf, -np.inf, -np.inf, -1.0, -np.inf]
    hi = [math.log(200 * YR), np.inf, np.inf, np.inf, 1.0, np.inf]

    def f(z):
        P = math.exp(z[0])
        sc, ss, M0, ci, W = z[1:6]
        e = sc * sc + ss * ss
        if e >= 0.95:
            return np.full(J.nres, 1e3)
        a = J.plx * (f_req * (P / YR) ** 2) ** (1 / 3)
        return J.residuals(P, e, -M0 / (2 * np.pi) * P, a, math.acos(float(np.clip(ci, -1, 1))), math.atan2(ss, sc), W, 1.0)

    for P0 in P_starts:
        for _, x0 in start_points(J, P0, s_fix=1.0, n_keep=n_keep):
            z0 = np.array([math.log(P0), x0[0], x0[1], x0[2], x0[4], x0[5]])
            r = least_squares(f, z0, bounds=(lo, hi), x_scale="jac", max_nfev=3000)
            chi = float(r.fun @ r.fun)
            if chi < best[0]:
                best = (chi, math.exp(r.x[0]))
    return best


def ml_rv_jitter(J_maker, x, P):
    """ML RV jitter at a fixed dark orbit x (period P)."""
    def nll(j):
        J = J_maker(j)
        P_, e, tp, a, i, w, W, s = J.unpack(x, P_fix=P, s_fix=1.0)
        _, rr, _, _ = J.residuals(P_, e, tp, a, i, w, W, s, parts=True)
        return 0.5 * np.sum(rr ** 2) + np.sum(np.log(J.s_rv))
    return float(minimize_scalar(nll, bounds=(0.0, 6.0), method="bounded").x)
