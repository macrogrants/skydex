"""Shape tests for individual events: physical (blend fraction <= 1) point-source point-lens
model, Gaussian bump, exponential-decay flare and finite-source (uniform disc) point-lens
model, all on a flat baseline.  Used in vetting only (07_vet.py), never in the selection."""
import numpy as np
from scipy.optimize import least_squares
from lcsearch import pspl_A, pspl_excess, hwhm_over_tE


def fs_magnification(u, rho, nr=24, nphi=48):
    """Uniform-disc finite-source magnification by direct polar integration over the source."""
    u = np.atleast_1d(np.abs(u)).astype(float)
    r = (np.arange(nr) + 0.5) / nr * rho
    ph = (np.arange(nphi) + 0.5) / nphi * 2 * np.pi
    R, PH = np.meshgrid(r, ph, indexing="ij")
    x = u[:, None, None] + R[None] * np.cos(PH[None]); y = R[None] * np.sin(PH[None])
    d = np.sqrt(x * x + y * y)
    A = pspl_A(d)
    w = R / R.sum()
    return (A * w[None]).sum(axis=(1, 2))


def _fit(resfun, starts, bounds):
    best = None
    for p0 in starts:
        try:
            r = least_squares(resfun, p0, bounds=bounds, max_nfev=300)
        except Exception:
            continue
        c = float((r.fun ** 2).sum())
        if best is None or c < best[0]: best = (c, r.x)
    return best


def _lin(y, s, amax=None):
    """best a>=0 (optionally a<=amax) and b for y = b + a*s."""
    n = len(y); Ss = s.sum(); Sss = (s * s).sum(); Sy = y.sum(); Ssy = (s * y).sum()
    det = n * Sss - Ss * Ss
    if abs(det) < 1e-12: return 0.0, Sy / n
    a = (n * Ssy - Ss * Sy) / det
    a = max(a, 0.0)
    if amax is not None: a = min(a, amax)
    b = (Sy - a * Ss) / n
    return a, b


def shape_tests(z, sigma, i0, tE, u0, a, return_models=False):
    """z: light curve in sigma units (NaN invalid); sigma: fractional single-point scatter;
    (i0, tE, u0, a): the search fit (exposure-index units).  Returns dict of chi2 values."""
    g = np.isfinite(z); t = np.arange(len(z), dtype=float)[g]; y = z[g].astype(float)
    out = {"n_pts": int(g.sum())}
    tf = np.arange(len(z), dtype=float); M = {}
    span = t.max() - t.min()
    hw = hwhm_over_tE(u0) * tE
    lo = [t.min() - 0.1 * span, np.log(0.3)]; hi = [t.max() + 0.1 * span, np.log(4 * span + 10)]
    # unconstrained-blend PSPL, as in the search (u0 <= 3; implied blend fraction may exceed 1)
    def r1(p):
        s = pspl_excess(t, p[0], np.exp(p[1]), p[2] + 1e-4) / (pspl_A(p[2] + 1e-4) - 1); a_, b_ = _lin(y, s); return y - b_ - a_ * s
    f1 = _fit(r1, [[i0, np.log(tE), min(u0, 2.9)], [i0, np.log(hw / hwhm_over_tE(0.3)), 0.3]], (lo + [0.0], hi + [3.0]))
    out["chi2_pspl_free"] = f1[0]; out["u0_free"] = float(f1[1][2])
    # physical PSPL: blend fraction fs = a*sigma/(A(u0)-1) <= 1
    def r2(p):
        u = p[2] + 1e-4; s = pspl_excess(t, p[0], np.exp(p[1]), u) / (pspl_A(u) - 1)
        a_, b_ = _lin(y, s, amax=(pspl_A(u) - 1) / sigma); return y - b_ - a_ * s
    starts = [[i0, np.log(hw / hwhm_over_tE(uu)), uu] for uu in (0.1, 0.5, 1.0, 1.5)]
    f2 = _fit(r2, starts, (lo + [0.0], hi + [3.0]))
    out["chi2_pspl_phys"] = f2[0]; out["u0_phys"] = float(f2[1][2]); out["tE_phys_exp"] = float(np.exp(f2[1][1])); out["i0_phys"] = float(f2[1][0])
    u = f2[1][2] + 1e-4; s = pspl_excess(t, f2[1][0], np.exp(f2[1][1]), u) / (pspl_A(u) - 1); a2, b2 = _lin(y, s, amax=(pspl_A(u) - 1) / sigma)
    out["fs_phys"] = float(a2 * sigma / (pspl_A(u) - 1)); out["peak_excess_phys"] = float(a2 * sigma)
    M["pspl_phys"] = b2 + a2 * pspl_excess(tf, f2[1][0], np.exp(f2[1][1]), u) / (pspl_A(u) - 1)
    # Gaussian bump
    def r3(p):
        s = np.exp(-0.5 * ((t - p[0]) / np.exp(p[1])) ** 2); a_, b_ = _lin(y, s); return y - b_ - a_ * s
    f3 = _fit(r3, [[i0, np.log(max(hw / 1.177, 0.5))]], ([lo[0], np.log(0.3)], [hi[0], np.log(4 * span + 10)]))
    out["chi2_gauss"] = f3[0]; out["gauss_sigma_exp"] = float(np.exp(f3[1][1]))
    a3, b3 = _lin(y, np.exp(-0.5 * ((t - f3[1][0]) / np.exp(f3[1][1])) ** 2)); M["gauss"] = b3 + a3 * np.exp(-0.5 * ((tf - f3[1][0]) / np.exp(f3[1][1])) ** 2)
    # flare: instantaneous rise at p0, exponential decay
    def r4(p):
        s = np.where(t >= p[0], np.exp(-(t - p[0]) / np.exp(p[1])), 0.0); a_, b_ = _lin(y, s); return y - b_ - a_ * s
    f4 = _fit(r4, [[i0 - hw, np.log(max(hw, 1.0))], [i0 - 0.5 * hw, np.log(max(2 * hw, 1.0))]], ([lo[0], np.log(0.3)], [hi[0], np.log(4 * span + 10)]))
    out["chi2_flare"] = f4[0] if f4 else np.nan
    if f4:
        fl = lambda x: np.where(x >= f4[1][0], np.exp(-(x - f4[1][0]) / np.exp(f4[1][1])), 0.0)
        a4, b4 = _lin(y, fl(t)); M["flare"] = b4 + a4 * fl(tf); out["flare_tau_exp"] = float(np.exp(f4[1][1]))
    # finite-source uniform-disc point lens, fs <= 1, parameters (i0, ln tE, u0, ln rho)
    def r5(p):
        uu = np.sqrt(p[2] ** 2 + ((t - p[0]) / np.exp(p[1])) ** 2); rho = np.exp(p[3])
        A = fs_magnification(uu, rho) - 1; A0 = fs_magnification(np.array([p[2]]), rho)[0] - 1
        if A0 <= 0: return y - y.mean()
        s = A / A0; a_, b_ = _lin(y, s, amax=A0 / sigma); return y - b_ - a_ * s
    pk = max(a * sigma, 1e-3)
    rho0 = 2.0 / np.sqrt(max((1 + pk) ** 2 - 1, 1e-4))          # A_max = sqrt(1 + 4/rho^2) for u0 = 0
    starts = [[i0, np.log(max(hw / max(rho0, 0.3), 0.5)), 0.3 * rho0, np.log(rho0)], [i0, np.log(max(hw, 0.5)), 0.5, np.log(0.5)]]
    f5 = _fit(r5, starts, (lo + [0.0, np.log(1e-2)], hi + [30.0, np.log(50.0)]))
    if f5:
        out["chi2_fs"] = f5[0]; out["fs_u0"] = float(f5[1][2]); out["fs_rho"] = float(np.exp(f5[1][3])); out["fs_tE_exp"] = float(np.exp(f5[1][1]))
        p = f5[1]; rho = np.exp(p[3]); A0 = fs_magnification(np.array([p[2]]), rho)[0] - 1
        sfs = lambda x: (fs_magnification(np.sqrt(p[2] ** 2 + ((x - p[0]) / np.exp(p[1])) ** 2), rho) - 1) / A0
        a5, b5 = _lin(y, sfs(t), amax=A0 / sigma); M["finite_source"] = b5 + a5 * sfs(tf)
        out["fs_blend_fs"] = float(a5 * sigma / A0); out["fs_i0"] = float(p[0])
    out["chi2_const"] = float(((y - y.mean()) ** 2).sum())
    if return_models: out["_models"] = M
    return out
