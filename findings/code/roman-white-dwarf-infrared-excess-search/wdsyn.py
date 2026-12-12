"""Synthetic photometry: photon-weighted mean flux density through a filter curve (Spanish Virtual Observatory curves), in AB.
<f_nu> = int f_lam T lam dlam / int T (c/lam) dlam   (T = photon-counting response)."""
import os
for _k in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]: os.environ[_k] = "1"
import re, numpy as np
C_A = 2.99792458e18; H = 6.62607015e-27; KB = 1.380649e-16; C = 2.99792458e10
FDIR = "work/wd/svo/filters"
SVO = {"F062": "Roman_WFI.F062", "F087": "Roman_WFI.F087", "F106": "Roman_WFI.F106", "F129": "Roman_WFI.F129", "F146": "Roman_WFI.F146", "F158": "Roman_WFI.F158", "F184": "Roman_WFI.F184", "F213": "Roman_WFI.F213",
       "G": "GAIA_GAIA3.G", "BP": "GAIA_GAIA3.Gbp", "RP": "GAIA_GAIA3.Grp", "J2": "2MASS_2MASS.J", "H2": "2MASS_2MASS.H", "K2": "2MASS_2MASS.Ks",
       "YV": "Paranal_VISTA.Y", "JV": "Paranal_VISTA.J", "HV": "Paranal_VISTA.H", "KV": "Paranal_VISTA.Ks", "gP": "PAN-STARRS_PS1.g", "rP": "PAN-STARRS_PS1.r", "iP": "PAN-STARRS_PS1.i", "zP": "PAN-STARRS_PS1.z", "yP": "PAN-STARRS_PS1.y",
       "W1": "WISE_WISE.W1", "W2": "WISE_WISE.W2", "YU": "UKIRT_UKIDSS.Y", "JU": "UKIRT_UKIDSS.J", "HU": "UKIRT_UKIDSS.H", "KU": "UKIRT_UKIDSS.K"}
ENERGY = {"J2", "H2", "K2", "W1", "W2"}     # curves published as relative spectral response already multiplied by lambda (2MASS, WISE): treat as photon response too (SVO convention DetectorType recorded below)
_cache = {}

def load_filter(name):
    if name in _cache: return _cache[name]
    t = open("%s/%s.xml" % (FDIR, SVO[name])).read()
    rows = np.array(re.findall(r"<TR>\s*<TD>([-+0-9.eE]+)</TD>\s*<TD>([-+0-9.eE]+)</TD>\s*</TR>", t), float)
    def par(k):
        m = re.search(r'<PARAM name="%s"[^>]*value="([^"]*)"' % k, t); return m.group(1) if m else None
    meta = dict(zp_vega_jy=float(par("ZeroPoint") or "nan"), zp_type=par("ZeroPointType"), det=par("DetectorType"), weff=float(par("WavelengthEff") or "nan"), wpivot=float(par("WavelengthPivot") or "nan"), wmean=float(par("WavelengthMean") or "nan"))
    _cache[name] = (rows[:, 0], rows[:, 1], meta); return _cache[name]

def synth_fnu(lam, flam, name):
    """mean f_nu (erg/s/cm2/Hz) of spectrum (lam [A], flam [erg/s/cm2/A]); detector type from the SVO record (0 energy counter, 1 photon counter)"""
    w, T, meta = load_filter(name); f = np.interp(w, lam, flam, left=np.nan, right=np.nan)
    if np.isnan(f).any(): return np.nan
    if meta["det"] == "0":   # energy counter: <f_nu> = int f_lam T dlam / int T c/lam^2 dlam
        return np.trapezoid(f * T, w) / np.trapezoid(T * C_A / w ** 2, w)
    return np.trapezoid(f * T * w, w) / np.trapezoid(T * C_A / w, w)

def abmag_from_fnu(fnu): return -2.5 * np.log10(fnu) - 48.6
def vega_to_ab(name): return -2.5 * np.log10(load_filter(name)[2]["zp_vega_jy"] / 3631.0)
def planck_flam(lam, T):
    x = H * C / (lam * 1e-8 * KB * T); return 2 * H * C ** 2 / (lam * 1e-8) ** 5 / np.expm1(np.clip(x, 1e-8, 700)) * 1e-8
