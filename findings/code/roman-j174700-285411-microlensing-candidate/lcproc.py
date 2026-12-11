"""Detrending, noise model, Paczynski templates and the short-event statistics.
Everything that touches a light curve lives here so that the real search, the inverted and
scrambled controls, and the injection-recovery runs use byte-identical code paths."""
import os, sys, json, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

FLUX_KEY = "aper04_flux"   # r = 0.4" aperture; chosen from the scatter-vs-magnitude test (see 03_precision.py)
CUTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cuts.json")))


# ---------------------------------------------------------------- exposure selection / detrending
def good_exposures(z):
    """Exposures usable for photometry: aligned, not trailed."""
    ok = np.isfinite(z["align_rms"]) & (z["nmatch"] > 0.4 * np.nanmedian(z["nmatch"]))
    ok &= np.abs(z["roundness"] - np.nanmedian(z["roundness"])) < CUTS["exp_roundness_max"]
    return ok


def design(x, y, m):
    """Common-mode basis: 2-D cubic polynomial in detector position plus a cubic in magnitude
    and position x magnitude cross terms."""
    u = x / 2044.0 - 1; v = y / 2044.0 - 1; w = np.clip(m - 17.0, -2.5, 2.5)
    cols = [np.ones_like(u), u, v, u * u, u * v, v * v, u ** 3, u * u * v, u * v * v, v ** 3,
            w, w * w, w ** 3, u * w, v * w]
    return np.stack(cols, 1)


def detrend(F, x, y, gexp, calib=None):
    """F: [nstar, nexp] flux (nJy). Returns fractional-flux residual matrix f (nan where invalid),
    reference magnitude, and the per-exposure common-mode coefficients.
    Common mode is fitted per exposure, robustly, to all stars (or `calib` subset)."""
    with np.errstate(all="ignore"):
        mag = -2.5 * np.log10(np.where(F > 0, F, np.nan) * 1e-9 / 3631.0)
    mag[:, ~gexp] = np.nan
    mref = np.nanmedian(mag, 1)
    r = mag - mref[:, None]
    D = design(x, y, mref)
    base = np.isfinite(mref) & (np.isfinite(r).sum(1) >= 0.8 * gexp.sum())
    if calib is not None:
        base &= calib
    out = np.full(r.shape, np.nan, np.float32)
    for j in np.nonzero(gexp)[0]:
        rj = r[:, j]
        s = base & np.isfinite(rj)
        if s.sum() < 500:
            continue
        for it in range(4):
            c, *_ = np.linalg.lstsq(D[s], rj[s], rcond=None)
            res = rj - D @ c
            sig = 1.4826 * np.nanmedian(np.abs(res[s]))
            s = base & np.isfinite(rj) & (np.abs(res) < 3 * sig)
        out[:, j] = res
    # second pass: remove each star's median again (reference changed slightly), go to fractional flux
    out -= np.nanmedian(out, 1)[:, None]
    f = 10 ** (-0.4 * out) - 1
    return f.astype(np.float32), mref


def within_visit_sigma(f, lab):
    """Robust scatter about each visit's own median (not inflated by variations slower than a visit, e.g. by a
    microlensing event itself).  Uncalibrated: scale it to the overall MAD scatter of quiet stars before use."""
    r = np.full(f.shape, np.nan)
    with np.errstate(all="ignore"):
        for k in range(lab.max() + 1):
            c = lab == k
            r[:, c] = f[:, c] - np.nanmedian(f[:, c], 1)[:, None]
        return 1.4826 * np.nanmedian(np.abs(r), 1)


def noise_model(f, gexp):
    """Per-star robust sigma and per-exposure relative noise factor; e_ij = sig_i * s_j."""
    sig = 1.4826 * np.nanmedian(np.abs(f - np.nanmedian(f, 1)[:, None]), 1)
    with np.errstate(all="ignore"):
        s = 1.4826 * np.nanmedian(np.abs(f) / sig[:, None], 0)
    s = np.where(np.isfinite(s) & (s > 0), s, np.nan)
    s /= np.nanmedian(s[gexp])
    s = np.clip(s, 0.7, None)
    return sig.astype(np.float32), s.astype(np.float32)


# ---------------------------------------------------------------- models
def pspl(t, t0, tE, u0):
    u2 = u0 * u0 + ((t - t0) / tE) ** 2
    return (u2 + 2) / np.sqrt(u2 * (u2 + 4))


def fwhm_pspl(tE, u0):
    """Full width at half maximum of the excess A-1 (numerical)."""
    tt = np.linspace(0, 20, 4001)[None, :] * np.atleast_1d(tE)[:, None]
    A = pspl(tt, 0.0, np.atleast_1d(tE)[:, None], np.atleast_1d(u0)[:, None]) - 1
    half = 0.5 * A[:, :1]
    idx = (A > half).sum(1)
    return 2 * tt[np.arange(len(tt)), np.clip(idx, 0, tt.shape[1] - 1)]


def clusters(t, gap=10.0 / 60.0):
    """Group exposures into visits (clusters) separated by more than `gap` hours."""
    lab = np.zeros(len(t), int)
    lab[1:] = np.cumsum(np.diff(t) > gap)
    return lab


def template_bank(t, tgrid):
    """Unit-peak Paczynski excess templates on the observed epochs.
    tgrid: dict(t0=array, tE=array, u0=array) (hours)."""
    T = []; P = []
    for tE in tgrid["tE"]:
        for u0 in tgrid["u0"]:
            pk = pspl(0.0, 0.0, tE, u0) - 1
            for t0 in tgrid["t0"]:
                T.append((pspl(t, t0, tE, u0) - 1) / pk); P.append((t0, tE, u0))
    return np.array(T), np.array(P)


def grid_search(f, e, T):
    """For every star and template: best-fit (baseline, amplitude) by weighted linear least squares.
    Returns per star the max delta-chi2 over templates with POSITIVE amplitude, and its template index.
    f, e: [ns, ne] (nan = missing); T: [nt, ne]."""
    w = np.where(np.isfinite(f) & np.isfinite(e) & (e > 0), 1.0 / e ** 2, 0.0)
    fz = np.where(w > 0, f, 0.0)
    S = w.sum(1); Sf = (w * fz).sum(1)
    St = w @ T.T; Stt = w @ (T.T ** 2); Sft = (w * fz) @ T.T
    den = Stt - St ** 2 / S[:, None]
    num = Sft - St * (Sf / S)[:, None]
    with np.errstate(all="ignore"):
        amp = num / den
        dchi = np.where((den > 0) & (amp > 0), num ** 2 / den, 0.0)
    k = dchi.argmax(1)
    i = np.arange(len(f))
    return dchi[i, k], k, amp[i, k]


def fit_pspl(t, f, e, seed, chi_const=None, dchi_stop=None):
    """Non-linear fit of f = (1+b)*A(t) - 1: unblended Paczynski curve on a flat baseline,
    parametrised by (b, t0, log tE, log u0).  The first start point is the best grid template; two
    more start points (different u0) are tried only if the first fit already reaches delta-chi2 >=
    dchi_stop (speed: hopeless triggers are abandoned after one fit).
    Returns dict with chi2, parameters, model."""
    ok = np.isfinite(f) & np.isfinite(e)
    tt, ff, ee = t[ok], f[ok], e[ok]

    def model(p, tx):
        b, t0, ltE, lu0 = p
        return (1 + b) * pspl(tx, t0, np.exp(ltE), np.exp(lu0)) - 1

    def resid(p):
        return (ff - model(p, tt)) / ee
    best = None
    t0s, tEs, u0s = seed
    for k, u0 in enumerate((u0s, 0.3, 1.0)):
        p0 = [0.0, t0s, np.log(tEs), np.log(u0)]
        try:
            r = least_squares(resid, p0, bounds=([-0.5, tt.min() - 1, np.log(0.005), np.log(1e-3)],
                                                 [0.5, tt.max() + 1, np.log(20.0), np.log(3.0)]))
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
        if k == 0 and dchi_stop is not None and best is not None and chi_const - 2 * best.cost < dchi_stop:
            break
    if best is None:
        return None
    p = best.x
    return dict(chi2=2 * best.cost, b=p[0], t0=p[1], tE=np.exp(p[2]), u0=np.exp(p[3]), n=int(ok.sum()),
                model=model(p, t))


def fit_flare(t, f, e):
    """Flare template: flat baseline, instantaneous rise at t1, exponential decay tau.  Grid over
    (t1, tau) with linear (baseline, amplitude)."""
    ok = np.isfinite(f) & np.isfinite(e)
    tt, ff, ee = t[ok], f[ok], e[ok]
    w = 1 / ee ** 2
    best = (np.inf, None)
    for t1 in np.concatenate([tt - 1e-3, 0.5 * (tt[1:] + tt[:-1])]):
        for tau in (0.03, 0.06, 0.12, 0.25, 0.5, 1.0, 2.0):
            T = np.where(tt >= t1, np.exp(-(tt - t1) / tau), 0.0)
            if T.max() <= 0:
                continue
            A = np.stack([np.ones_like(tt), T], 1)
            c, *_ = np.linalg.lstsq(A * np.sqrt(w)[:, None], ff * np.sqrt(w), rcond=None)
            if c[1] <= 0:
                continue
            chi = np.sum(w * (ff - A @ c) ** 2)
            if chi < best[0]:
                best = (chi, (t1, tau, c[0], c[1]))
    return best


def event_stats(t, lab, f, e, sig, seed, aux=None):
    """All selection statistics for one light curve (see cuts.json for the cut values)."""
    ok = np.isfinite(f) & np.isfinite(e)
    n = int(ok.sum())
    w = np.where(ok, 1 / e ** 2, 0.0)
    fz = np.where(ok, f, 0.0)
    b0 = (w * fz).sum() / w.sum()
    chi_const = float((w * (fz - b0) ** 2).sum())
    fit = fit_pspl(t, f, e, seed, chi_const=chi_const, dchi_stop=0.75 * CUTS["dchi_min"])
    if fit is None:
        return None
    mod = fit["model"]
    exc = mod - fit["b"]                      # model excess above fitted baseline
    peak = (1 + fit["b"]) * (pspl(fit["t0"], fit["t0"], fit["tE"], fit["u0"]) - 1)
    fw = float(fwhm_pspl(fit["tE"], fit["u0"])[0])
    inev = ok & (exc > CUTS["in_event_frac"] * peak)
    if VER >= 2:
        # v2: "baseline" = model excess below 0.5 sigma OR below 10% of the fitted peak excess (v1 used the sigma
        # criterion only, which leaves no baseline points for high signal-to-noise events)
        base = ok & (exc < max(CUTS["baseline_sigma_frac"] * sig, CUTS["baseline_peak_frac"] * peak))
        rb = f - mod                               # baseline statistics on residuals from the fitted model
    else:
        base = ok & (exc < CUTS["baseline_sigma_frac"] * sig)
        rb = f - fit["b"]
    ncl = lab.max() + 1
    cm = np.full(ncl, np.nan); ce = np.full(ncl, np.nan); cin = np.zeros(ncl, bool); cbase = np.zeros(ncl, bool)
    for k in range(ncl):
        s = ok & (lab == k)
        if s.any():
            cm[k] = (w[s] * (f[s] - fit["b"])).sum() / w[s].sum()
            ce[k] = 1 / np.sqrt(w[s].sum())
            cin[k] = inev[s].all()
            cbase[k] = base[s].all()
    kpk = int(np.argmin(np.abs(np.array([t[lab == k].mean() for k in range(ncl)]) - fit["t0"])))
    sigcl = cin & (cm / ce >= CUTS["cluster_sigma"])
    first_in = np.nonzero(cin)[0].min() if cin.any() else -1
    last_in = np.nonzero(cin)[0].max() if cin.any() else -1
    nb_pre = int(cbase[:first_in].sum()) if first_in >= 0 else 0
    nb_post = int(cbase[last_in + 1:].sum()) if last_in >= 0 else 0
    pre = base & (t < fit["t0"]); post = base & (t > fit["t0"])
    if pre.sum() >= 2 and post.sum() >= 2:
        mp = (w[pre] * rb[pre]).sum() / w[pre].sum(); mq = (w[post] * rb[post]).sum() / w[post].sum()
        step = (mq - mp) / np.sqrt(1 / w[pre].sum() + 1 / w[post].sum())
    else:
        step = np.nan
    # the flare comparison is only needed (and only computed) for light curves that pass F1
    chi_fl = fit_flare(t, f, e)[0] if chi_const - float(fit["chi2"]) >= CUTS["dchi_min"] else np.nan
    # sign-symmetric residual check of the points outside the event: baseline chi2/dof
    bchi = float((w[base] * rb[base] ** 2).sum() / max(base.sum() - 1, 1))
    out = dict(n=n, chi_const=chi_const, chi_pspl=float(fit["chi2"]), dchi=chi_const - float(fit["chi2"]),
               rchi=float(fit["chi2"]) / max(n - 4, 1), b=float(fit["b"]), t0=float(fit["t0"]), tE=float(fit["tE"]),
               u0=float(fit["u0"]), peak=float(peak), fwhm=fw, n_in=int(inev.sum()), ncl_in=int(cin.sum()),
               ncl_sig=int(sigcl.sum()), nb_pre=nb_pre, nb_post=nb_post, step=float(step), chi_flare=float(chi_fl),
               base_rchi=bchi, kpk=kpk, peak_snr=float(peak / sig),
               maxpt=float(np.nanmax(np.where(ok, (f - fit["b"]) / e, np.nan))))
    if aux is not None:
        # centroid shift and flag changes inside the event (aux: dx, dy, flags arrays for this star)
        dx, dy, fl = aux
        o = ok & ~inev
        if inev.sum() >= 1 and o.sum() >= 5:
            sx = 1.4826 * np.nanmedian(np.abs(dx[o] - np.nanmedian(dx[o]))) + 1e-3
            sy = 1.4826 * np.nanmedian(np.abs(dy[o] - np.nanmedian(dy[o]))) + 1e-3
            out["cshift"] = float(np.hypot(np.nanmean(dx[inev]) - np.nanmedian(dx[o]), np.nanmean(dy[inev]) - np.nanmedian(dy[o])))
            out["cshift_sig"] = float(np.hypot((np.nanmean(dx[inev]) - np.nanmedian(dx[o])) / sx, (np.nanmean(dy[inev]) - np.nanmedian(dy[o])) / sy) * np.sqrt(inev.sum()))
            modal = np.bincount(fl[o][fl[o] >= 0]).argmax() if (fl[o] >= 0).any() else 0
            out["newflag"] = int(np.any((fl[inev] & ~modal) != 0))
        else:
            out["cshift"] = np.nan; out["cshift_sig"] = np.nan; out["newflag"] = -1
    return out


def passes(s, upto=None):
    """Apply the pre-registered cut sequence; returns list of (cut name, bool)."""
    C = CUTS
    seq = [("F1_dchi", s["dchi"] >= C["dchi_min"]),
           ("F2_rchi", s["rchi"] <= C["rchi_max"]),
           ("F3_fwhm", (s["fwhm"] >= C["fwhm_min_h"]) & (s["fwhm"] <= C["fwhm_max_h"])),
           ("F4_twoclusters", s["ncl_sig"] >= C["ncl_sig_min"]),
           ("F5_baseline", (s["nb_pre"] >= C["nb_min"]) & (s["nb_post"] >= C["nb_min"]) & (abs(s["step"]) <= C["step_max"]) & (s["base_rchi"] <= C["base_rchi_max"])),
           ("F6_notflare", s["chi_pspl"] <= s["chi_flare"]),
           ("F7_amplitude", (s["peak"] >= C["peak_min"]) & (s["peak_snr"] >= C["peak_snr_min"]))]
    return seq
