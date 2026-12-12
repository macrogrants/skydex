"""Template SED fitting in flux space (rules B4/B5). Templates and classes come from work/ucd/synth/template_mags.csv (03_synth.py).
Classes: TY (SpeX T0-T9, ATMO 2020 at <= 1300 K), L (SpeX L0-L9), M (SpeX M0-M9, BT-Settl >= 2200 K), redstar, gal, qso.
SpeX spectra start at 0.65 micron and do not cover F062: for M and early-L templates the F062 flux is predicted from the
template's F087 flux with the F062-F087 colour of the BT-Settl model that has the same F087-F106 colour (BT-Settl >= 2200 K,
monotonic part); for L5 and later it is set to zero (models: F062-F087 > 3.5, i.e. under 1% of the F106 flux)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ucdlib import *
_T = None
F062_CMIN = 6.0


def templates():
    global _T
    if _T is not None: return _T
    T = pd.read_csv(W + "/synth/template_mags.csv", low_memory=False)
    cls = np.full(len(T), "", dtype=object)
    sp = T.kind == "spex"
    bad = sp & (T.lit_type.astype(str).str.contains("sd|:|pec|\\+", regex=True) | (T.binary.astype(str) == "Y") | ~(T.snr_j > 20))
    cls[sp & (T.sptn >= 20)] = "TY"; cls[sp & (T.sptn >= 10) & (T.sptn < 20)] = "L"; cls[sp & (T.sptn < 10)] = "M"
    cls[bad & ~T.is_std.fillna(False).astype(bool)] = ""           # peculiar, binary or noisy spectra are not used
    at = T.kind.str.startswith("atmo"); cls[at & (T.teff <= 1300) & (T.teff >= 250)] = "TY"
    cls[(T.kind == "bt-settl-cifist") & (T.teff >= 2200)] = "M"
    cls[T.kind == "reddened_star"] = "redstar"; cls[T.kind == "galaxy"] = "gal"; cls[T.kind == "quasar"] = "qso"
    T["cls"] = cls
    # F062 for SpeX templates
    b = T[(T.kind == "bt-settl-cifist") & (T.teff >= 2200)].copy(); b["x"] = b.f087 - b.f106; b["y"] = b.f062 - b.f087; b = b.sort_values("x")
    x = (T.f087 - T.f106).values
    y = np.interp(x, b.x.values, b.y.values) if len(b) >= 2 else np.full(len(T), 3.0)
    f062 = T.f062.values.copy(); m = sp.values & ~np.isfinite(f062)
    f062[m] = T.f087.values[m] + y[m]; f062[sp.values & (T.sptn.values >= 15)] = np.inf       # zero flux
    T["f062"] = f062
    T = T[T.cls != ""].reset_index(drop=True)
    T["label"] = [("MLT"[int(s // 10)] + "%g" % (s % 10)) if k == "spex" else n for s, k, n in zip(T.sptn.fillna(0), T.kind, T.name)]
    _T = T; return T


def fit(filters, flux, err, floor=0.05, extra_mask=None):
    """flux, err: arrays over `filters` (NaN = not observed). Returns per-class best fit: dict cls -> (chi2, index, scale),
    and the full chi2 array. A fractional error floor (of the flux) is added in quadrature."""
    T = templates()
    flux = np.asarray(flux, float); err = np.asarray(err, float); ok = np.isfinite(flux) & np.isfinite(err) & (err > 0)
    if ok.sum() < 2: return {}, np.full(len(T), np.inf), int(ok.sum())
    fl = flux[ok]; er = np.sqrt(err[ok] ** 2 + (floor * np.clip(fl, 0, None)) ** 2)
    Mg = T[[f for f, o in zip(filters, ok) if o]].values.astype(float)
    with np.errstate(over="ignore", invalid="ignore"):
        Fm = 10 ** (-0.4 * (Mg - np.nanmin(np.where(np.isfinite(Mg), Mg, np.nan), axis=1, keepdims=True)))   # inf mag -> 0 flux
    Fm[np.isinf(Mg) & (Mg > 0)] = 0.0
    good = np.isfinite(Fm).all(axis=1)
    w = 1 / er ** 2
    with np.errstate(invalid="ignore", divide="ignore"):
        a = (Fm * fl * w).sum(1) / (Fm * Fm * w).sum(1); a = np.clip(a, 0, None)
        chi2 = (((fl - a[:, None] * Fm) ** 2) * w).sum(1)
    # amendment 3: the F062 flux of T/Y and late-L templates is not known (SpeX spectra do not reach it; models are unreliable in
    # the far-red optical): any F062 flux from zero up to that of an object with F062-F106 = F062_CMIN is taken as consistent
    fo = [f for f, o in zip(filters, ok) if o]
    if "f062" in fo and "f106" in fo:
        i6 = fo.index("f062"); i1 = fo.index("f106"); red = (T.cls.values == "TY") | ((T.cls.values == "L") & (T.sptn.values >= 15))
        with np.errstate(invalid="ignore"):
            up = a * Fm[:, i1] * 10 ** (-0.4 * F062_CMIN); r_new = fl[i6] - np.clip(fl[i6], 0.0, up); r_old = fl[i6] - a * Fm[:, i6]
            chi2 = np.where(red, chi2 - r_old ** 2 * w[i6] + r_new ** 2 * w[i6], chi2)
    chi2[~good] = np.inf
    if extra_mask is not None: chi2[~extra_mask] = np.inf
    out = {}
    for c in ("TY", "L", "M", "redstar", "gal", "qso"):
        m = (T.cls.values == c) & np.isfinite(chi2)
        if m.any():
            i = int(np.where(m)[0][np.argmin(chi2[m])]); out[c] = (float(chi2[i]), i, float(a[i]))
    return out, chi2, int(ok.sum())


def type_range(chi2, dchi=4.0):
    """range of SpeX types (and ATMO temperatures) in class TY/L/M with chi2 within dchi of the best dwarf template"""
    T = templates(); d = np.isin(T.cls.values, ["TY", "L", "M"]) & np.isfinite(chi2)
    if not d.any(): return None
    cmin = chi2[d].min(); m = d & (chi2 <= cmin + dchi)
    s = T.sptn.values[m & (T.kind.values == "spex")]; t = T.teff.values[m & T.kind.str.startswith("atmo").values]
    ib = int(np.where(d)[0][np.argmin(chi2[d])])
    return dict(best=T.label.values[ib], best_sptn=float(T.sptn.values[ib]) if T.kind.values[ib] == "spex" else np.nan,
                spt_lo=float(s.min()) if len(s) else np.nan, spt_hi=float(s.max()) if len(s) else np.nan,
                teff_lo=float(t.min()) if len(t) else np.nan, teff_hi=float(t.max()) if len(t) else np.nan)
