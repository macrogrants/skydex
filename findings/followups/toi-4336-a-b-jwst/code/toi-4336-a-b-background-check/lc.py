"""Spectroscopic light curves from JWST time-series 1-D spectra, and transit fits.

Fixed by PREREG.md (A1). Inputs: per-integration spectra (time, wave, flux, err).
"""
import glob
import os

import numpy as np
from astropy.io import fits
import batman
import emcee
from scipy.optimize import minimize

P_DEFAULT = 16.3364


# ---------------------------------------------------------------- loading
def load_x1dints(pattern):
    """Read x1dints segments (old: one EXTRACT1D ext per integration; new: one table, vector cols).
    Returns t [BJD_TDB], wave [nw], flux [nint, nw], err [nint, nw]."""
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(pattern)
    T, F, E, W = [], [], [], None
    for fn in files:
        with fits.open(fn) as h:
            it = h["INT_TIMES"].data
            ints = it["int_mid_BJD_TDB"]
            nums = it["integration_number"]
            exts = [x for x in h if x.name == "EXTRACT1D"]
            if len(exts) == 1 and exts[0].data["FLUX"].ndim == 2:
                d = exts[0].data
                f, e, w = d["FLUX"], d["FLUX_ERROR"], d["WAVELENGTH"]
            else:
                f = np.array([x.data["FLUX"] for x in exts])
                e = np.array([x.data["FLUX_ERROR"] for x in exts])
                w = np.array([x.data["WAVELENGTH"] for x in exts])
            n0 = h[0].header.get("INTSTART", 1)
            # map each spectrum row to its integration time
            idx = np.arange(f.shape[0]) + n0
            tmap = dict(zip(nums, ints))
            tt = np.array([tmap.get(i, np.nan) for i in idx])
            T.append(tt); F.append(f); E.append(e)
            W = np.nanmedian(w, axis=0) if W is None else W
    t = np.concatenate(T); f = np.concatenate(F).astype(float); e = np.concatenate(E).astype(float)
    o = np.argsort(t)
    return t[o], W, f[o], e[o]


def clean(t, w, f, e, settle_min=20.0, clip=5.0):
    """Drop settling integrations, mask bad columns, replace 5-sigma temporal outliers per column."""
    keep = t > t.min() + settle_min / 1440.0
    t, f, e = t[keep], f[keep].copy(), e[keep].copy()
    good = np.isfinite(w) & (np.mean(np.isfinite(f), axis=0) > 0.95) & (np.nanmedian(f, axis=0) > 0)
    for j in np.where(good)[0]:
        c = f[:, j]
        fin = np.isfinite(c)
        if fin.sum() < 0.95 * len(c):
            good[j] = False; continue
        # running median in time (window 21)
        med = _runmed(np.where(fin, c, np.nanmedian(c)), 21)
        r = c - med
        s = 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r)))
        bad = ~fin | (np.abs(r) > clip * s)
        c[bad] = med[bad]
        f[:, j] = c
    return t, w, f, e, good


def _runmed(x, k):
    from scipy.ndimage import median_filter
    return median_filter(x, size=k, mode="nearest")


def band(t, w, f, e, good, wmin, wmax):
    """Summed band light curve over good columns in [wmin, wmax] (list of ranges allowed)."""
    rng = wmin if isinstance(wmin, (list, tuple)) else [(wmin, wmax)]
    m = good & np.zeros_like(good)
    for a, b in rng:
        m |= good & (w >= a) & (w < b)
    if m.sum() < 3:
        return None
    fl = np.nansum(f[:, m], axis=1)
    er = np.sqrt(np.nansum(np.where(np.isfinite(e[:, m]), e[:, m], 0) ** 2, axis=1))
    return fl, er, int(m.sum())


# ---------------------------------------------------------------- model
class Transit:
    def __init__(self, t, P=P_DEFAULT):
        self.t = t
        self.P = P
        self.tref = np.median(t)
        self.p = batman.TransitParams()
        self.p.t0, self.p.per, self.p.rp, self.p.a, self.p.inc = self.tref, P, 0.06, 50.0, 89.9
        self.p.ecc, self.p.w, self.p.limb_dark, self.p.u = 0.0, 90.0, "quadratic", [0.1, 0.1]
        self.m = batman.TransitModel(self.p, t, nthreads=1)

    def flux(self, t0, k, ars, b, q1, q2):
        q1, q2 = np.clip(q1, 0, 1), np.clip(q2, 0, 1)
        sq = np.sqrt(q1)
        self.p.t0, self.p.rp, self.p.a = t0, k, ars
        cosi = np.clip(b / ars, 0, 1)
        self.p.inc = np.degrees(np.arccos(cosi))
        self.p.u = [2 * sq * q2, sq * (1 - 2 * q2)]
        return self.m.light_curve(self.p)


def baseline(t, coeffs):
    x = t - np.median(t)
    return np.polyval(coeffs[::-1], x)  # c0 + c1 x + c2 x^2


class Fit:
    """Free params: geometry (if free_geom) + k, q1, q2, poly(order) + log jitter."""

    def __init__(self, t, y, yerr, order=1, geom=None, prior=None, P=P_DEFAULT):
        self.t, self.y, self.yerr = t, y, yerr
        self.order = order
        self.tm = Transit(t, P)
        self.geom = geom  # (t0, ars, b) fixed, or None
        self.prior = prior or {}

    def unpack(self, th):
        i = 0
        if self.geom is None:
            t0, ars, b = th[0], th[1], th[2]; i = 3
        else:
            t0, ars, b = self.geom
        k, q1, q2 = th[i:i + 3]; i += 3
        c = th[i:i + self.order + 1]; i += self.order + 1
        lnj = th[i]
        return t0, ars, b, k, q1, q2, c, lnj

    def model(self, th):
        t0, ars, b, k, q1, q2, c, _ = self.unpack(th)
        return self.tm.flux(t0, k, ars, b, q1, q2) * baseline(self.t, c)

    def lnprob(self, th):
        t0, ars, b, k, q1, q2, c, lnj = self.unpack(th)
        if not (0 < q1 < 1 and 0 < q2 < 1 and 0 < k < 0.3 and -20 < lnj < -2):
            return -np.inf
        if self.geom is None:
            lo, hi = self.prior.get("ars", (20, 120))
            if not (lo < ars < hi and 0 <= b < 1):
                return -np.inf
            t0lo, t0hi = self.prior["t0"]
            if not (t0lo < t0 < t0hi):
                return -np.inf
        m = self.model(th)
        s2 = self.yerr ** 2 + np.exp(2 * lnj)
        return -0.5 * np.sum((self.y - m) ** 2 / s2 + np.log(s2))

    def start(self, t0=None, ars=50, b=0.3, k=0.065):
        th = []
        if self.geom is None:
            th += [t0, ars, b]
        th += [k, 0.3, 0.3, 1.0] + [0.0] * self.order + [np.log(np.std(self.y) * 0.5 + 1e-7)]
        return np.array(th, float)

    def optimize(self, th0):
        nll = lambda th: -self.lnprob(th) if np.isfinite(self.lnprob(th)) else 1e25
        r = minimize(nll, th0, method="Nelder-Mead", options=dict(maxiter=40000, maxfev=40000, xatol=1e-8, fatol=1e-4))
        r = minimize(nll, r.x, method="Powell", options=dict(maxiter=40000, xtol=1e-8, ftol=1e-8))
        return r.x, -r.fun

    def mcmc(self, th0, nsteps=3000, nburn=1000, seed=1):
        nd = len(th0)
        nw = max(32, 2 * nd + 2)
        rng = np.random.default_rng(seed)
        scale = np.abs(th0) * 1e-4 + 1e-6
        p0 = th0 + scale * rng.standard_normal((nw, nd))
        for i in range(nw):  # keep inside prior
            while not np.isfinite(self.lnprob(p0[i])):
                p0[i] = th0 + scale * rng.standard_normal(nd)
        s = emcee.EnsembleSampler(nw, nd, self.lnprob)
        s.run_mcmc(p0, nsteps, progress=False)
        return s.get_chain(discard=nburn, flat=True)

    def bic(self, th):
        n = len(self.y)
        return len(th) * np.log(n) - 2 * self.lnprob(th)


def beta_factor(t, resid, min_bin=5.0, max_bin=60.0):
    """Red-noise beta (Winn+2008): median over bin sizes of measured/expected binned RMS, floor 1."""
    dt = np.median(np.diff(t)) * 1440.0
    s1 = np.std(resid)
    betas = []
    for mins in np.arange(min_bin, max_bin + 1e-9, 5.0):
        nb = int(round(mins / dt))
        if nb < 2:
            continue
        M = len(resid) // nb
        if M < 5:
            continue
        r = resid[: M * nb].reshape(M, nb).mean(axis=1)
        exp = s1 / np.sqrt(nb) * np.sqrt(M / (M - 1.0))
        betas.append(np.std(r) / exp)
    return max(1.0, float(np.median(betas))) if betas else 1.0
