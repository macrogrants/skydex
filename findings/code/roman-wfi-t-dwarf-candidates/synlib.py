"""Synthetic photometry helpers: filter loading, AB magnitudes, IGM attenuation, reddening."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ucdlib import *
C_A = 2.99792458e18          # speed of light, Angstrom/s
F = W + "/filters"
ROMAN = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
EXT = ["euclid_vis", "euclid_y", "euclid_j", "euclid_h", "vista_z", "vista_y", "vista_j", "vista_h", "vista_ks", "decam_i", "decam_z", "decam_y",
       "hsc_i", "hsc_z", "hsc_y", "acs_f814w", "twomass_j", "twomass_h", "twomass_ks", "wise_w1", "wise_w2", "irac_1", "irac_2",
       "nircam_f115w", "nircam_f150w", "nircam_f277w", "nircam_f444w"]
_cache = {}


def load_filters():
    """dict name -> (wl_A, response, photon_counter). Roman curves are the project's effective areas (photon counting)."""
    if _cache: return _cache
    meta = pd.read_csv(F + "/svo_meta.csv").set_index("name")
    for f in ROMAN:
        d = pd.read_csv(F + "/roman_%s.csv" % f); m = d.resp > 1e-4 * d.resp.max()
        i0 = max(np.argmax(m.values) - 1, 0); i1 = min(len(d) - np.argmax(m.values[::-1]), len(d) - 1)
        _cache[f] = (d.wl_A.values[i0:i1 + 1], d.resp.values[i0:i1 + 1], True)
    for f in EXT:
        d = pd.read_csv(F + "/%s.csv" % f)
        _cache[f] = (d.wl_A.values, d.resp.values, int(meta.loc[f, "dettype"]) == 1)
    return _cache


def filt_range(f, frac=0.01):
    wl, r, _ = load_filters()[f]; m = r > frac * r.max()
    return wl[m].min(), wl[m].max()


def ab_mag(wl_A, flam, f, need_cover=True):
    """AB magnitude of a spectrum f_lambda (erg/s/cm2/A, any normalisation) through filter f. NaN if the spectrum does not
    cover the part of the filter with response above 1% of peak."""
    fw, fr, pc = load_filters()[f]
    lo, hi = filt_range(f)
    if need_cover and (wl_A[0] > lo or wl_A[-1] < hi): return np.nan
    # integrate on the union grid restricted to the filter
    m = (wl_A >= fw[0]) & (wl_A <= fw[-1])
    g = np.union1d(wl_A[m], fw); g = g[(g >= max(fw[0], wl_A[0])) & (g <= min(fw[-1], wl_A[-1]))]
    if len(g) < 3: return np.nan
    s = np.interp(g, wl_A, flam); r = np.interp(g, fw, fr)
    if pc: num = np.trapezoid(s * r * g, g); den = np.trapezoid(r * C_A / g, g)            # photon counter
    else:  num = np.trapezoid(s * r * g * g / C_A, g) * 1.0; den = np.trapezoid(r, g)       # energy counter: <f_nu> = int f_nu R dlambda / int R dlambda (approx.)
    if not (num > 0 and den > 0): return np.nan
    return -2.5 * np.log10(num / den) - 48.6


def all_mags(wl_A, flam, filters=None):
    o = np.argsort(wl_A); wl_A = np.asarray(wl_A, float)[o]; flam = np.asarray(flam, float)[o]
    ok = np.isfinite(wl_A) & np.isfinite(flam); wl_A = wl_A[ok]; flam = flam[ok]
    return {f: ab_mag(wl_A, flam, f) for f in (filters or ROMAN + EXT)}


def madau_igm(wl_obs_A, z):
    """Mean IGM transmission. Madau (1995) Lyman-series effective optical depths (A_j = 3.6e-3, 1.7e-3, 1.2e-3, 9.3e-4 for
    Ly-alpha..Ly-delta, tau = A_j (lambda_obs/lambda_j)^3.46) and zero transmission below the Lyman limit. For z >= 6 the
    Ly-alpha forest region is set to zero transmission (Gunn-Peterson trough), which makes the dropout colours conservative
    (reddest)."""
    l = np.asarray(wl_obs_A, float); t = np.ones_like(l)
    lines = [(1215.67, 3.6e-3), (1025.72, 1.7e-3), (972.54, 1.2e-3), (949.74, 9.3e-4)]
    tau = np.zeros_like(l)
    for lj, aj in lines:
        m = l < lj * (1 + z); tau[m] += aj * (l[m] / lj) ** 3.46
    t = np.exp(-tau); t[l < 911.75 * (1 + z)] = 0.0
    if z >= 6.0: t[l < 1215.67 * (1 + z)] = 0.0
    return t


def redden(wl_A, flam, av, rv=3.1):
    """Fitzpatrick (1999) law via the 'extinction' package (valid 910 A - 6 micron); beyond 6 micron the 6 micron value is held."""
    import extinction
    w = np.clip(np.asarray(wl_A, float), 910.0, 6.0e4)
    return flam * 10 ** (-0.4 * extinction.fitzpatrick99(w, av, rv))


def planck_flam(wl_A, T):
    x = 1.438776877e8 / (wl_A * T)          # hc/k in Angstrom K
    return 1.0 / (wl_A ** 5 * np.expm1(np.clip(x, 1e-9, 700)))
