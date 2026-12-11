"""RV model pieces: Kepler solver, Keplerian RV, linear (offsets + trend) solve, periodogram, FAP, full fits."""
import numpy as np
from scipy.optimize import least_squares, minimize_scalar


def kepler_E(M, e, n=30):
    E = M + e * np.sin(M)
    for _ in range(n):
        f = E - e * np.sin(E) - M
        E = E - f / (1 - e * np.cos(E))
        if np.max(np.abs(f)) < 1e-12:
            break
    return E


def keplerian(t, P, K, sqecos, sqesin, phi0):
    """RV of one planet. phi0 = mean anomaly at t=0 (t is relative to a reference epoch).
    Parametrised by sqrt(e)cos w, sqrt(e)sin w."""
    e = sqecos ** 2 + sqesin ** 2
    e = min(e, 0.95)
    w = np.arctan2(sqesin, sqecos)
    M = 2 * np.pi * t / P + phi0
    E = kepler_E(np.mod(M, 2 * np.pi), e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return K * (np.cos(nu + w) + e * np.cos(w))


class Data:
    """Concatenated nightly-binned RVs of one star. inst: integer index per point."""

    def __init__(self, t, rv, err, inst, names, ind=None):
        o = np.argsort(t)
        self.t, self.rv, self.err, self.inst = t[o], rv[o], err[o], inst[o]
        self.names = list(names)
        self.ni = len(self.names)
        self.t0 = np.round(np.median(self.t))
        self.tt = self.t - self.t0
        self.T = self.t.max() - self.t.min()
        self.ind = {k: v[o] for k, v in (ind or {}).items()}
        self.jit = np.array([np.median(self.err[self.inst == i]) * 0.5 for i in range(self.ni)])

    def var(self, jit=None):
        j = self.jit if jit is None else jit
        return self.err ** 2 + j[self.inst] ** 2

    def lin_design(self, trend=True):
        X = np.zeros((len(self.t), self.ni + (1 if trend else 0)))
        X[np.arange(len(self.t)), self.inst] = 1.0
        if trend:
            X[:, -1] = self.tt / 365.25
        return X


def wls(X, y, w):
    A = X * w[:, None]
    beta, *_ = np.linalg.lstsq(A.T @ X, A.T @ y, rcond=None)
    return beta


def periodogram(d, resid, freqs, trend=True, chunk=2000):
    """Delta chi2 of adding a sinusoid (with offsets/trend re-fitted) at each frequency. Returns dchi2 array."""
    w = 1.0 / d.var()
    X0 = d.lin_design(trend)
    # project out the linear model under weights: r0 = resid - X0 beta0
    WX = X0 * w[:, None]
    G = WX.T @ X0
    Ginv = np.linalg.pinv(G)
    def proj(Y):  # Y (n, m) -> Y - X0 (X0'WX0)^-1 X0'W Y
        return Y - X0 @ (Ginv @ (WX.T @ Y))
    r0 = proj(resid[:, None])[:, 0]
    chi0 = np.sum(w * r0 ** 2)
    out = np.empty(len(freqs))
    t = d.tt
    for s in range(0, len(freqs), chunk):
        f = freqs[s:s + chunk]
        ph = 2 * np.pi * np.outer(t, f)
        C, S = proj(np.cos(ph)), proj(np.sin(ph))
        cc = np.sum(w[:, None] * C * C, 0)
        ss = np.sum(w[:, None] * S * S, 0)
        cs = np.sum(w[:, None] * C * S, 0)
        yc = np.sum(w[:, None] * C * r0[:, None], 0)
        ys = np.sum(w[:, None] * S * r0[:, None], 0)
        det = cc * ss - cs ** 2
        det = np.where(det <= 0, np.inf, det)
        out[s:s + chunk] = (ss * yc ** 2 - 2 * cs * yc * ys + cc * ys ** 2) / det
    return out, chi0


def baluev_fap(z, fmin, fmax, t, N):
    """Baluev (2008) upper-bound FAP for the chi2-normalised periodogram, z = dchi2/2 (known noise)."""
    W = (fmax - fmin) * np.sqrt(4 * np.pi * np.var(t))
    single = np.exp(-z)
    tau = W * np.sqrt(z) * np.exp(-z)
    return np.clip(single + tau, 0, 1) if np.ndim(z) else float(min(1.0, single + tau))


def baluev_fap_std(Z, fmax, t, w, dH):
    """Baluev (2008) FAP for the 'standard'-normalised periodogram Z = dchi2/chi2_0 (noise scale free, so a signal
    absorbed into a too-large jitter still shows up), with dH linear parameters in the null model and dK = dH + 2.
    Follows astropy's tau_davies/fap_single, generalised to dH offsets/trend; w are the statistical weights."""
    from scipy.special import gammaln
    N = len(t)
    NH, NK = N - dH, N - dH - 2
    if NK <= 2:
        return 1.0
    tm = np.sum(w * t) / np.sum(w)
    Dt = np.sum(w * (t - tm) ** 2) / np.sum(w)
    W = fmax * np.sqrt(4 * np.pi * Dt)
    Z = np.clip(Z, 0, 1 - 1e-15)
    gam = np.sqrt(2 / NH) * np.exp(gammaln(NH / 2) - gammaln((NH - 1) / 2))
    fap_s = (1 - Z) ** (0.5 * NK)
    tau = gam * W * (1 - Z) ** (0.5 * (NK - 1)) * np.sqrt(0.5 * NH * Z)
    return float(-np.expm1(-tau) + fap_s * np.exp(-tau))


def freq_grid(d, pmin=1.1, pmax_factor=3.0, oversample=5):
    fmin = 1.0 / (pmax_factor * d.T)
    fmax = 1.0 / pmin
    df = 1.0 / (oversample * d.T)
    return np.arange(fmin, fmax, df)


# ---------- full model ----------

def model_rv(d, planets, beta, trend=True):
    m = d.lin_design(trend) @ beta
    for p in planets:
        m = m + keplerian(d.tt, *p)
    return m


def nll(d, resid, jit):
    v = d.err ** 2 + jit[d.inst] ** 2
    return 0.5 * np.sum(resid ** 2 / v + np.log(2 * np.pi * v))


def fit_jitter(d, resid):
    jit = d.jit.copy()
    for i in range(d.ni):
        m = d.inst == i
        r, e = resid[m], d.err[m]
        f = lambda lj: 0.5 * np.sum(r ** 2 / (e ** 2 + np.exp(2 * lj)) + np.log(e ** 2 + np.exp(2 * lj)))
        res = minimize_scalar(f, bounds=(np.log(1e-3), np.log(max(50 * np.std(r), 1.0))), method="bounded")
        jit[i] = np.exp(res.x)
    return jit


def fit_full(d, planets, trend=True, n_outer=3, fix_period=False):
    """ML fit of all planets (Keplerians) + offsets + trend + jitters. planets: list of [P,K,sqecos,sqesin,phi0]."""
    planets = [list(p) for p in planets]
    jit = d.jit.copy()
    X = d.lin_design(trend)
    for _ in range(n_outer):
        w = 1.0 / (d.err ** 2 + jit[d.inst] ** 2)
        sw = np.sqrt(w)
        if planets:
            p0 = np.concatenate([np.array(p, float) for p in planets])
            n = len(planets)

            def unpack(x):
                ps = x.reshape(n, 5)
                return ps

            def res(x):
                ps = unpack(x)
                kep = np.zeros_like(d.rv)
                for q in ps:
                    kep += keplerian(d.tt, *q)
                y = d.rv - kep
                beta = wls(X, y, w)
                r = (y - X @ beta) * sw
                # soft penalty on e < 0.9
                e = ps[:, 2] ** 2 + ps[:, 3] ** 2
                pen = np.where(e > 0.9, (e - 0.9) * 1e3, 0.0)
                return np.concatenate([r, pen])

            lo = []; hi = []
            for p in planets:
                if fix_period:
                    lo += [p[0] * (1 - 1e-9), -np.inf, -0.95, -0.95, -np.inf]
                    hi += [p[0] * (1 + 1e-9), np.inf, 0.95, 0.95, np.inf]
                else:
                    lo += [p[0] * 0.9, -np.inf, -0.95, -0.95, -np.inf]
                    hi += [p[0] * 1.1, np.inf, 0.95, 0.95, np.inf]
            p0 = np.clip(p0, np.array(lo) + 1e-12, np.array(hi) - 1e-12)
            sol = least_squares(res, p0, bounds=(lo, hi), x_scale="jac", max_nfev=400)
            planets = [list(q) for q in unpack(sol.x)]
        kep = sum((keplerian(d.tt, *q) for q in planets), np.zeros_like(d.rv))
        beta = wls(X, d.rv - kep, w)
        resid = d.rv - kep - X @ beta
        jit = fit_jitter(d, resid)
    # make K positive
    for q in planets:
        if q[1] < 0:
            q[1] = -q[1]; q[4] += np.pi
    kep = sum((keplerian(d.tt, *q) for q in planets), np.zeros_like(d.rv))
    beta = wls(X, d.rv - kep, 1.0 / (d.err ** 2 + jit[d.inst] ** 2))
    resid = d.rv - kep - X @ beta
    return dict(planets=planets, beta=beta, jit=jit, resid=resid, nll=nll(d, resid, jit))


def k_uncertainty(d, P, jit, resid_other):
    """Approximate 1-sigma on K for a circular orbit at fixed P from the linear LS covariance."""
    w = 1.0 / (d.err ** 2 + jit[d.inst] ** 2)
    X = np.column_stack([d.lin_design(True), np.cos(2 * np.pi * d.tt / P), np.sin(2 * np.pi * d.tt / P)])
    cov = np.linalg.pinv((X * w[:, None]).T @ X)
    beta = cov @ ((X * w[:, None]).T @ resid_other)
    a, b = beta[-2], beta[-1]
    K = np.hypot(a, b)
    J = np.array([a, b]) / max(K, 1e-12)
    sK = float(np.sqrt(J @ cov[-2:, -2:] @ J))
    return float(K), sK


def msini_earth(P_d, K, e, Mstar):
    """Minimum mass in Earth masses (small-planet limit iterated)."""
    G = 6.674e-11; Msun = 1.989e30; Mearth = 5.972e24
    P = P_d * 86400
    m = 0.0
    for _ in range(5):
        m = K * np.sqrt(1 - e ** 2) * (P / (2 * np.pi * G)) ** (1 / 3) * (Mstar * Msun + m) ** (2 / 3)
    return m / Mearth
