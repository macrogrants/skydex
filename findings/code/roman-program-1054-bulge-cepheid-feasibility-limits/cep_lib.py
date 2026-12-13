"""Shared library for muse_bulgerrl. Thread env must be set by caller before
numpy import; set again here defensively before importing numpy."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BAD_PFLAG = (1 << 1) | (1 << 12)
FMIN, FMAX = 0.952, 5.556  # 1/d, P = 1.05..0.18 d


def prep(F, Fap):
    """Detrending copied from muse_eclipse 02_bulge.prep (occulters)."""
    n, ne = F.shape
    with np.errstate(all="ignore"):
        med = np.nanmedian(F, axis=1)
    nval = np.isfinite(F).sum(1)
    usable = (nval >= 0.6 * ne) & np.isfinite(med) & (med > 0)
    with np.errstate(all="ignore"):
        r = (F / med[:, None] - 1).astype("f4")
    r[~usable] = np.nan
    with np.errstate(all="ignore"):
        cm = np.nanmedian(r, axis=0)
    r = (r - cm[None, :]).astype("f4")
    rmed = np.nanmedian(r, axis=1, keepdims=True)
    r = r - rmed
    with np.errstate(all="ignore"):
        sig = 1.4826 * np.nanmedian(np.abs(r), axis=1)
    meda = np.nanmedian(Fap, axis=1)
    with np.errstate(all="ignore"):
        ra = (Fap / meda[:, None] - 1).astype("f4") - cm[None, :]
    ra[~usable] = np.nan
    ramed = np.nanmedian(ra, axis=1, keepdims=True)
    ra = ra - ramed
    with np.errstate(all="ignore"):
        siga = 1.4826 * np.nanmedian(np.abs(ra), axis=1)
    return dict(r=r, rap=ra, med=med, meda=meda, sig=sig, siga=siga,
                usable=usable, cm=cm)


def load_unit(path, drop_first_of_visit=False):
    d = np.load(path)
    exp = np.array([str(e) for e in d["exp"]])
    mjd = np.asarray(d["mjd"], "f8")
    keep = np.ones(len(exp), bool)
    if drop_first_of_visit:
        keep = np.array([not e.endswith("_0001") for e in exp])
    cols = np.nonzero(keep)[0]
    F = np.array(d["psf_flux"][:, cols], dtype="f4")
    pff = np.asarray(d["psf_flags"])[:, cols]
    imf = np.asarray(d["image_flags"])[:, cols]
    bad = ~np.isfinite(F) | (F <= 0) | ((pff & BAD_PFLAG) != 0) | ((imf & 1) != 0)
    F[bad] = np.nan
    Fap = np.array(d["aper02_flux"][:, cols], dtype="f4")
    badap = ~np.isfinite(Fap) | (Fap <= 0) | ((imf & 1) != 0)
    Fap[badap] = np.nan
    P = prep(F, Fap)
    mm = mjd[cols]
    vid = np.zeros(len(mm), int)
    if len(mm) > 1:
        vid[1:] = np.cumsum(np.diff(mm) > 0.01)
    rw = P["r"].astype("f8").copy()
    for v in np.unique(vid):
        sel = vid == v
        if sel.sum() >= 2:
            rw[:, sel] -= np.nanmedian(rw[:, sel], axis=1, keepdims=True)
        else:
            rw[:, sel] = np.nan
    with np.errstate(all="ignore"):
        sig_w = 1.4826 * np.nanmedian(np.abs(rw), axis=1)
    sig_w[~np.isfinite(sig_w) | (sig_w <= 0)] = np.nan
    mag = 31.4 - 2.5 * np.log10(np.where(P["med"] > 0, P["med"], np.nan))
    return dict(exp=exp[cols], mjd=mjd[cols], r=P["r"], rap=P["rap"],
                sig=P["sig"], siga=P["siga"], sig_w=sig_w, med=P["med"], mag=mag,
                ra=np.asarray(d["ra"], "f8"), dec=np.asarray(d["dec"], "f8"),
                x=np.asarray(d["x"], "f8"), y=np.asarray(d["y"], "f8"),
                dx=np.asarray(d["dx"], "f4"), dy=np.asarray(d["dy"], "f4"),
                nn=np.asarray(d["nn_distance"], "f4"), usable=P["usable"])


def freq_grid(t):
    tb = float(t.max() - t.min())
    df = 1.0 / (8.0 * tb)
    return np.arange(FMIN, FMAX + 0.5 * df, df), tb


def screen_batch(Y, DY, MASK, t, seg, freqs, chunk=1500):
    """Weighted single-sinusoid + per-segment offset screen, batched over stars.
    Y fractional residuals (NaN invalid), DY per-point sigma, MASK bool.
    Returns best_freq, best_dchi (vs segment-offset model), sine semi-amp
    (fractional), chi0. Common t/seg for all stars in the batch (per field)."""
    n = Y.shape[0]
    t0 = t.min()
    tt = t - t0
    seg0 = (seg == 0).astype("f8")
    seg1 = (seg == 1).astype("f8")
    Y0 = np.where(MASK & np.isfinite(Y), Y, 0.0)
    W = np.where(MASK & np.isfinite(Y) & np.isfinite(DY) & (DY > 0), 1.0 / np.where(DY > 0, DY, 1.0) ** 2, 0.0)
    best_f = np.zeros(n); best_d = np.full(n, -np.inf); best_a = np.zeros(n)
    chi0 = np.zeros(n)
    for s in range(0, n, chunk):
        e = min(n, s + chunk)
        Wc = W[s:e]; WY = Wc * Y0[s:e]
        swy2 = (WY * Y0[s:e]).sum(1)
        # segment-only chi0
        c0 = np.zeros(e - s); 
        for sg in (seg0, seg1):
            ws = Wc @ sg; bs = WY @ sg
            c0 += bs * bs / np.where(ws > 0, ws, np.inf)
        chi0[s:e] = swy2 - c0
        bf = np.zeros(e - s); bd = np.full(e - s, -np.inf); ba = np.zeros(e - s)
        Gsame = {}
        # precompute segment-segment and segment sums (freq independent)
        g00 = Wc @ seg0; g11 = Wc @ seg1
        g01 = np.zeros(e - s)  # seg0*seg1 = 0
        b0 = WY @ seg0; b1 = WY @ seg1
        for f in freqs:
            ph = 2 * np.pi * f * tt
            c = np.cos(ph); sn = np.sin(ph)
            g02 = Wc @ (seg0 * c); g03 = Wc @ (seg0 * sn)
            g12 = Wc @ (seg1 * c); g13 = Wc @ (seg1 * sn)
            g22 = Wc @ (c * c); g33 = Wc @ (sn * sn); g23 = Wc @ (c * sn)
            b2 = WY @ c; b3 = WY @ sn
            m = e - s
            G = np.empty((m, 4, 4))
            G[:, 0, 0] = g00; G[:, 0, 1] = 0; G[:, 0, 2] = g02; G[:, 0, 3] = g03
            G[:, 1, 0] = 0; G[:, 1, 1] = g11; G[:, 1, 2] = g12; G[:, 1, 3] = g13
            G[:, 2, 0] = g02; G[:, 2, 1] = g12; G[:, 2, 2] = g22; G[:, 2, 3] = g23
            G[:, 3, 0] = g03; G[:, 3, 1] = g13; G[:, 3, 2] = g23; G[:, 3, 3] = g33
            G[:, [0, 1, 2, 3], [0, 1, 2, 3]] += 1e-10
            b = np.c_[b0, b1, b2, b3]
            try:
                x = np.linalg.solve(G, b[:, :, None])[:, :, 0]
            except np.linalg.LinAlgError:
                continue
            dchi = (x * b).sum(1) - c0
            upd = dchi > bd
            bd[upd] = dchi[upd]; bf[upd] = f
            ba[upd] = np.hypot(x[upd, 2], x[upd, 3])
        best_f[s:e] = bf; best_d[s:e] = bd; best_a[s:e] = ba
    return best_f, best_d, best_a, chi0


def design(t, seg, f, nharm=2):
    tt = t - t.min()
    cols = [(seg == 0).astype("f8"), (seg == 1).astype("f8")]
    for k in range(1, nharm + 1):
        ph = 2 * np.pi * k * f * tt
        cols.append(np.cos(ph)); cols.append(np.sin(ph))
    return np.column_stack(cols)


def fit_at(y, dy, mask, t, seg, f, nharm=2):
    m = mask & np.isfinite(y) & np.isfinite(dy) & (dy > 0)
    X = design(t[m], seg[m], f, nharm)
    w = 1.0 / dy[m]
    Xw = X * w[:, None]; yw = y[m] * w
    coef, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    model_m = X @ coef
    chi2 = float(np.sum(((y[m] - model_m) * w) ** 2))
    X0 = design(t[m], seg[m], f, 0)
    c0, *_ = np.linalg.lstsq(X0 * w[:, None], yw, rcond=None)
    chi0 = float(np.sum((yw - (X0 * w[:, None]) @ c0) ** 2))
    return coef, chi2, chi0, int(m.sum())


def amp_mag_of(coef, nharm=2):
    ph = np.linspace(0, 2 * np.pi, 721)
    frac = np.zeros_like(ph)
    for k in range(1, nharm + 1):
        frac += coef[2 * k] * np.cos(k * ph) + coef[2 * k + 1] * np.sin(k * ph)
        # coef index: 0,1 seg offsets; 2,3 harm1; 4,5 harm2 (for nharm=2)
    lo = 1.0 + frac.min(); hi = 1.0 + frac.max()
    if lo <= 0.05:
        return np.nan
    return float(2.5 * np.log10(hi / lo))


def harm_periodogram(y, dy, mask, t, seg, freqs):
    """Per-star 2-harmonic periodogram; returns dchi array over freqs."""
    tt = t - t.min()
    m = mask & np.isfinite(y) & np.isfinite(dy) & (dy > 0)
    ym = y[m]; wm = 1.0 / dy[m]; tm = tt[m]; sgm = seg[m]
    X0 = np.c_[(sgm == 0).astype("f8"), (sgm == 1).astype("f8")]
    c0, *_ = np.linalg.lstsq(X0 * wm[:, None], ym * wm, rcond=None)
    chi0 = float(np.sum((ym * wm - (X0 * wm[:, None]) @ c0) ** 2))
    out = np.empty(len(freqs))
    for i, f in enumerate(freqs):
        ph = 2 * np.pi * f * tm
        X = np.c_[X0, np.cos(ph), np.sin(ph), np.cos(2 * ph), np.sin(2 * ph)]
        coef, *_ = np.linalg.lstsq(X * wm[:, None], ym * wm, rcond=None)
        chi2 = float(np.sum((ym * wm - (X * wm[:, None]) @ coef) ** 2))
        out[i] = chi0 - chi2
    return out, chi0


def template_mag_curve(phase, typ, amp_mag):
    """RR template in mag (peak-to-peak amp_mag), phase in cycles."""
    if typ == "RRab":
        s = (0.50 * np.cos(2 * np.pi * phase)
             + 0.18 * np.cos(4 * np.pi * phase + 0.9)
             + 0.07 * np.cos(6 * np.pi * phase + 1.7))
    else:
        s = (0.50 * np.cos(2 * np.pi * phase)
             + 0.05 * np.cos(4 * np.pi * phase + 0.6))
    s = s - 0.5 * (s.max() + s.min())
    ptp = s.max() - s.min()
    return amp_mag * s / ptp


def inject_series(r, rap, mask, t, seg, period, amp_mag, typ, phase0):
    """Multiply detrended fractional series by an RR flux template."""
    ph = ((t - t.min()) / period + phase0) % 1.0
    grid = np.linspace(0, 1, 2001, endpoint=False)
    mg = template_mag_curve(grid, typ, amp_mag)
    mc = np.interp(ph, grid, mg)
    factor = 10 ** (-0.4 * mc)
    out = {}
    for key, series in (("r", r), ("rap", rap)):
        v = (1.0 + np.where(np.isfinite(series), series, 0.0)) * factor - 1.0
        v = v.copy()
        if key == "rap":
            pass
        # subtract per-segment median over valid points
        for sg in (0, 1):
            mm = mask & (seg == sg) & np.isfinite(series)
            if mm.any():
                v[seg == sg] -= np.median(v[mm])
        v[~mask] = np.nan
        out[key] = v
    return out["r"], out["rap"]


def sigma_within_visit(vals, t, mask):
    vid = np.zeros(len(t), int)
    if len(t) > 1:
        vid[1:] = np.cumsum(np.diff(t) > 0.01)
    resid = np.where(mask & np.isfinite(vals), vals, np.nan).astype("f8").copy()
    for v in np.unique(vid):
        sel = vid == v
        if sel.sum() >= 2 and np.isfinite(resid[:, sel]).any():
            resid[:, sel] -= np.nanmedian(resid[:, sel], axis=1, keepdims=True)
        else:
            resid[:, sel] = np.nan
    with np.errstate(all="ignore"):
        s = 1.4826 * np.nanmedian(np.abs(resid), axis=1)
    bad = ~np.isfinite(s) | (s <= 0)
    if bad.any():
        with np.errstate(all="ignore"):
            s2 = 1.4826 * np.nanmedian(np.abs(vals - np.nanmedian(np.where(mask, vals, np.nan), axis=1, keepdims=True)), axis=1)
        s = np.where(bad, s2, s)
    return s


def harm_metrics(y, dy, mask, yap, t, seg, freqs):
    """Full Stage-H metrics for one star. dy = psf sigma per point."""
    tb = float(t.max() - t.min())
    darr, chi0 = harm_periodogram(y, dy, mask, t, seg, freqs)
    ib = int(np.argmax(darr)); fbest = float(freqs[ib]); dbest = float(darr[ib])
    far = np.abs(freqs - fbest) >= 2.5 / tb
    alias_margin = float(dbest - darr[far].max()) if far.any() else np.nan
    coef, chi2, chi0b, nv = fit_at(y, dy, mask, t, seg, fbest)
    amp = amp_mag_of(coef)
    # phase occupancy
    m = mask & np.isfinite(y)
    tt = t - t.min()
    phase = (tt * fbest) % 1.0
    bins = np.floor(phase[m] * 8).astype(int) % 8
    nbins = int(len(np.unique(bins)))
    segbins = []
    for sg in (0, 1):
        mm = m & (seg == sg)
        segbins.append(int(len(np.unique(np.floor(phase[mm] * 8).astype(int) % 8))) if mm.any() else 0)
    # aperture fit at fbest
    sig_ap = float(sigma_within_visit(yap[None, :], t, mask[None, :])[0])
    dyap = np.full(len(t), sig_ap if np.isfinite(sig_ap) and sig_ap > 0 else np.nan)
    try:
        coefap, chi2ap, chi0ap, _ = fit_at(yap, dyap, mask, t, seg, fbest)
        amp_ap = amp_mag_of(coefap); dchi_ap = float(chi0ap - chi2ap)
    except Exception:
        amp_ap = np.nan; dchi_ap = np.nan
    # C5b leave-one-out at fbest (remove point with largest dchi contribution)
    loo_ratio = np.nan
    try:
        mm = mask & np.isfinite(y) & np.isfinite(dy) & (dy > 0)
        X = design(t[mm], seg[mm], fbest)
        ym = y[mm]; wm = 1.0 / dy[mm]
        X0 = design(t[mm], seg[mm], fbest, 0)
        c0, *_ = np.linalg.lstsq(X0 * wm[:, None], ym * wm, rcond=None)
        r0 = ym - X0 @ c0; r1 = ym - X @ coef
        contrib = (r0 * wm) ** 2 - (r1 * wm) ** 2
        k = int(np.argmax(contrib))
        keep = np.ones(len(ym), bool); keep[k] = False
        ck, *_ = np.linalg.lstsq(X[keep] * wm[keep, None], ym[keep] * wm[keep], rcond=None)
        chi2k = float(np.sum(((ym[keep] - X[keep] @ ck) * wm[keep]) ** 2))
        c0k, *_ = np.linalg.lstsq(X0[keep] * wm[keep, None], ym[keep] * wm[keep], rcond=None)
        chi0k = float(np.sum(((ym[keep] - X0[keep] @ c0k) * wm[keep]) ** 2))
        loo_ratio = float((chi0k - chi2k) / dbest) if dbest > 0 else np.nan
    except Exception:
        pass
    return dict(f_best=fbest, period_best=1.0 / fbest, dchi_harm=dbest, chi0_harm=float(chi0),
                chi2_harm=float(chi2), amp_mag=float(amp) if amp == amp else np.nan,
                alias_margin=alias_margin, nbins=nbins, nbins_n1=segbins[0], nbins_n2=segbins[1],
                amp_ap=float(amp_ap) if amp_ap == amp_ap else np.nan, dchi_ap=dchi_ap,
                loo_ratio=loo_ratio, nv_harm=int(nv),
                coef_str=";".join(f"{c:.6g}" for c in coef))


# ---- muse_bulgeceph additions (Cepheid templates, trend stats) ----
def cep_template_mag_curve(phase, amp_mag):
    """Classical/T2 Cepheid-like sawtooth in mag, peak-to-peak amp_mag.
    Harmonics 0.50/0.22/0.08 with phases giving faster rise than fall."""
    s = (0.50 * np.cos(2 * np.pi * phase)
         + 0.22 * np.cos(4 * np.pi * phase + 0.9)
         + 0.08 * np.cos(6 * np.pi * phase + 1.7))
    s = s - 0.5 * (s.max() + s.min())
    ptp = s.max() - s.min()
    return amp_mag * s / ptp


def inject_cep_series(r, rap, mask, t, seg, period, amp_mag, phase0):
    ph = ((t - t.min()) / period + phase0) % 1.0
    grid = np.linspace(0, 1, 2001, endpoint=False)
    mg = cep_template_mag_curve(grid, amp_mag)
    mc = np.interp(ph, grid, mg)
    factor = 10 ** (-0.4 * mc)
    out = []
    for series in (r, rap):
        v = (1.0 + np.where(np.isfinite(series), series, 0.0)) * factor - 1.0
        v = v.copy()
        for sg in (0, 1):
            mm = mask & (seg == sg) & np.isfinite(series)
            if mm.any():
                v[seg == sg] -= np.median(v[mm])
        v[~mask] = np.nan
        out.append(v)
    return out[0], out[1]


def trend_stats(y, dy, mask, t, seg):
    """Cross-night median offset + within-night linear slopes (frac units).
    dy: per-star per-point sigma array (joined DY, constant-ish)."""
    res = dict(dm_frac=np.nan, z_dm=np.nan, dm_mag=np.nan,
               slope1=np.nan, z_slope1=np.nan, slope2=np.nan, z_slope2=np.nan,
               nv1=0, nv2=0)
    med = {}
    sigp = np.nanmedian(dy[mask & np.isfinite(dy) & (dy > 0)]) if (mask & np.isfinite(dy)).any() else np.nan
    for sg in (0, 1):
        m = mask & (seg == sg) & np.isfinite(y)
        res[f"nv{sg+1}"] = int(m.sum())
        if m.sum() >= 1:
            med[sg] = float(np.median(y[m]))
        if m.sum() >= 3 and np.isfinite(sigp) and sigp > 0:
            tt = t[m] - np.median(t[m]); yy = y[m]
            sxx = float((tt * tt).sum())
            if sxx > 0:
                b = float((tt * (yy - yy.mean())).sum() / sxx)
                sb = float(sigp / np.sqrt(sxx))
                res[f"slope{sg+1}"] = b
                res[f"z_slope{sg+1}"] = b / sb if sb > 0 else np.nan
    if 0 in med and 1 in med and np.isfinite(sigp) and sigp > 0:
        dm = med[1] - med[0]
        sdm = float(sigp * np.sqrt(1.0 / max(res["nv1"], 1) + 1.0 / max(res["nv2"], 1)) * 1.2533)
        res["dm_frac"] = float(dm)
        res["z_dm"] = float(dm / sdm) if sdm > 0 else np.nan
        hi = 1.0 + med[1]; lo = 1.0 + med[0]
        res["dm_mag"] = float(-2.5 * np.log10(hi / lo)) if lo > 0.05 and hi > 0.05 else np.nan
    return res
