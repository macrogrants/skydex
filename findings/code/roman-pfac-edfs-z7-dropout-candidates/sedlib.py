"""Synthetic photometry and template library for the Roman dropout search.  Every curve and template is read from files fetched
by 02_fetch_ext.py (see work/highz/ext/manifest.csv); nothing is hard-coded from memory.
  filters  : SVO Filter Profile Service ascii curves (Angstrom, effective area / throughput)
  IGM      : Inoue et al. (2014) as implemented in eazy-py (eazy/igm.py, class Inoue14; transcribed below from the fetched file,
             coefficient tables LAFcoeff.txt and DLAcoeff.txt from the eazy-photoz repository)
  galaxies : EAZY tweak_fsps_QSF_12_v3 (12 FSPS templates with emission lines)
  quasar   : Selsing et al. (2016) composite; below 1000 A rest the template is continued flat in f_lambda at its mean 1000-1040 A
             level (an assumption; at z > 4.5 the IGM removes that part anyway)
  dwarfs   : SpeX Prism Library spectra (0.65-2.56 um) via SPLAT; ATMO 2020 (chemical equilibrium) and BT-Settl CIFIST models via SVO
  reddening: Cardelli, Clayton & Mathis (1989) R_V = 3.1 table milkyway_diffuse_001.fits (STScI reference atlases)
Fluxes are photon-weighted mean f_nu through each filter: <f_nu> = int f_lam lam T dlam / int T c/lam dlam."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, gzip, numpy as np
E = "work/highz/ext"
ROMAN = ["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"]

# ------------------------------------------------------------------ filters
_F = {}
def filt(name):
    """name like 'Roman_WFI.F158' (file stem) or short 'F158' for Roman"""
    if name in ROMAN: name = "Roman_WFI." + name
    if name not in _F:
        w, t = np.loadtxt("%s/filters/%s.dat" % (E, name), unpack=True, comments="#")
        o = np.argsort(w); w, t = w[o], t[o]; t = np.clip(t, 0, None) / t.max()
        k = t > 1e-4 * 1.0; i0, i1 = np.argmax(k), len(k) - np.argmax(k[::-1])
        _F[name] = (w[max(i0 - 1, 0):i1 + 1], t[max(i0 - 1, 0):i1 + 1])
    return _F[name]
def pivot(name):
    w, t = filt(name)
    return np.sqrt(np.trapz(t * w, w) / np.trapz(t / w, w))
def synth(w, fl, name):
    """photon-weighted mean f_nu (arbitrary units, consistent between filters) of f_lambda(w [A]); nan if the spectrum does not cover the filter"""
    fw, ft = filt(name)
    if w[0] > fw[0] + 0.02 * (fw[-1] - fw[0]) or w[-1] < fw[-1] - 0.02 * (fw[-1] - fw[0]):
        # allow missing coverage only where the filter transmits < 2 % of its integral
        inside = (fw >= w[0]) & (fw <= w[-1])
        if np.trapz(ft[inside], fw[inside]) < 0.98 * np.trapz(ft, fw): return np.nan
    # integrate on the finer of the two grids
    lo, hi = max(w[0], fw[0]), min(w[-1], fw[-1])
    ws = w[(w > lo) & (w < hi)]
    grid = np.unique(np.concatenate([fw[(fw >= lo) & (fw <= hi)], ws])) if len(ws) < 20000 else ws
    f = np.interp(grid, w, fl); t = np.interp(grid, fw, ft)
    return np.trapz(f * grid * t, grid) / np.trapz(t * 2.99792458e18 / grid, grid)

# ------------------------------------------------------------------ IGM (Inoue et al. 2014; transcribed from eazy-py eazy/igm.py fetched 2026-12-12)
class Inoue14(object):
    def __init__(self):
        ix, lam, A1, A2, A3 = np.loadtxt(E + "/templates/eazy/LAFcoeff.txt", unpack=True)
        self.lam = lam[:, None]; self.ALAF1 = A1[:, None]; self.ALAF2 = A2[:, None]; self.ALAF3 = A3[:, None]
        ix, lam, D1, D2 = np.loadtxt(E + "/templates/eazy/DLAcoeff.txt", unpack=True)
        self.ADLA1 = D1[:, None]; self.ADLA2 = D2[:, None]
    def tLSLAF(self, zS, lobs):
        z1LAF = 1.2; z2LAF = 4.7; l2 = self.lam
        x0 = lobs < l2 * (1 + zS)
        x1 = x0 & (lobs < l2 * (1 + z1LAF)); x2 = x0 & ((lobs >= l2 * (1 + z1LAF)) & (lobs < l2 * (1 + z2LAF))); x3 = x0 & (lobs >= l2 * (1 + z2LAF))
        v = np.zeros_like(lobs * l2)
        v[x1] += ((self.ALAF1 / l2 ** 1.2) * lobs ** 1.2)[x1]; v[x2] += ((self.ALAF2 / l2 ** 3.7) * lobs ** 3.7)[x2]; v[x3] += ((self.ALAF3 / l2 ** 5.5) * lobs ** 5.5)[x3]
        return v.sum(axis=0)
    def tLSDLA(self, zS, lobs):
        z1DLA = 2.0; l2 = self.lam; v = np.zeros_like(lobs * l2)
        x0 = (lobs < l2 * (1 + zS)) & (lobs < l2 * (1.0 + z1DLA)); x1 = (lobs < l2 * (1 + zS)) & ~(lobs < l2 * (1.0 + z1DLA))
        v[x0] += ((self.ADLA1 / l2 ** 2) * lobs ** 2)[x0]; v[x1] += ((self.ADLA2 / l2 ** 3) * lobs ** 3)[x1]
        return v.sum(axis=0)
    def tLCDLA(self, zS, lobs):
        z1DLA = 2.0; lamL = 911.8; v = np.zeros_like(lobs); x0 = lobs < lamL * (1.0 + zS)
        if zS < z1DLA:
            v[x0] = 0.2113 * (1.0 + zS) ** 2.0 - 0.07661 * (1.0 + zS) ** 2.3 * (lobs[x0] / lamL) ** (-3e-1) - 0.1347 * (lobs[x0] / lamL) ** 2.0
        else:
            x1 = lobs >= lamL * (1.0 + z1DLA)
            v[x0 & x1] = 0.04696 * (1.0 + zS) ** 3.0 - 0.01779 * (1.0 + zS) ** 3.3 * (lobs[x0 & x1] / lamL) ** (-3e-1) - 0.02916 * (lobs[x0 & x1] / lamL) ** 3.0
            v[x0 & ~x1] = (0.6340 + 0.04696 * (1.0 + zS) ** 3.0 - 0.01779 * (1.0 + zS) ** 3.3 * (lobs[x0 & ~x1] / lamL) ** (-3e-1)
                           - 0.1347 * (lobs[x0 & ~x1] / lamL) ** 2.0 - 0.2905 * (lobs[x0 & ~x1] / lamL) ** (-3e-1))
        return v
    def tLCLAF(self, zS, lobs):
        z1LAF = 1.2; z2LAF = 4.7; lamL = 911.8; v = np.zeros_like(lobs); x0 = lobs < lamL * (1.0 + zS)
        if zS < z1LAF:
            v[x0] = 0.3248 * ((lobs[x0] / lamL) ** 1.2 - (1.0 + zS) ** (-9e-1) * (lobs[x0] / lamL) ** 2.1)
        elif zS < z2LAF:
            x1 = lobs >= lamL * (1 + z1LAF)
            v[x0 & x1] = 2.545e-2 * ((1.0 + zS) ** 1.6 * (lobs[x0 & x1] / lamL) ** 2.1 - (lobs[x0 & x1] / lamL) ** 3.7)
            v[x0 & ~x1] = 2.545e-2 * (1.0 + zS) ** 1.6 * (lobs[x0 & ~x1] / lamL) ** 2.1 + 0.3248 * (lobs[x0 & ~x1] / lamL) ** 1.2 - 0.2496 * (lobs[x0 & ~x1] / lamL) ** 2.1
        else:
            x1 = lobs > lamL * (1.0 + z2LAF); x2 = (lobs >= lamL * (1.0 + z1LAF)) & (lobs < lamL * (1.0 + z2LAF)); x3 = lobs < lamL * (1.0 + z1LAF)
            v[x0 & x1] = 5.221e-4 * ((1.0 + zS) ** 3.4 * (lobs[x0 & x1] / lamL) ** 2.1 - (lobs[x0 & x1] / lamL) ** 5.5)
            v[x0 & x2] = 5.221e-4 * (1.0 + zS) ** 3.4 * (lobs[x0 & x2] / lamL) ** 2.1 + 0.2182 * (lobs[x0 & x2] / lamL) ** 2.1 - 2.545e-2 * (lobs[x0 & x2] / lamL) ** 3.7
            v[x0 & x3] = 5.221e-4 * (1.0 + zS) ** 3.4 * (lobs[x0 & x3] / lamL) ** 2.1 + 0.3248 * (lobs[x0 & x3] / lamL) ** 1.2 - 3.140e-2 * (lobs[x0 & x3] / lamL) ** 2.1
        return v
    def full_IGM(self, z, lobs):
        lobs = np.asarray(lobs, float)
        return np.exp(-(self.tLCLAF(z, lobs) + self.tLCDLA(z, lobs) + self.tLSLAF(z, lobs) + self.tLSDLA(z, lobs)))
_igm = None
def igm(z, lobs):
    global _igm
    if _igm is None: _igm = Inoue14()
    return _igm.full_IGM(z, lobs)

# ------------------------------------------------------------------ templates
def eazy_templates():
    out = []
    for i in range(1, 13):
        w, f = np.loadtxt("%s/templates/eazy/tweak_fsps_QSF_12_v3_%03d.dat" % (E, i), unpack=True)
        out.append((w, f))
    return out
def qso_template():
    d = np.loadtxt(E + "/templates/qso/Selsing2015.dat")
    w, f = d[:, 0], d[:, 1]
    lvl = f[(w >= 1000) & (w <= 1040)].mean() if (w < 1040).any() else f[:20].mean()
    wb = np.arange(500.0, w[0], 2.0)
    return np.concatenate([wb, w]), np.concatenate([np.full(len(wb), lvl), f])
def spex_templates():
    import pandas as pd
    from astropy.io import fits
    P = pd.read_csv(E + "/templates/spex/picked.csv"); out = []
    for r in P[P.ok].itertuples():
        with fits.open("%s/templates/spex/%s" % (E, r.file)) as h: a = np.asarray(h[0].data, float)
        w = a[0] * 1e4; f = a[1]; k = np.isfinite(w) & np.isfinite(f) & (w > 0); w, f = w[k], f[k]; o = np.argsort(w)
        out.append(dict(name="SpeX %s (%s)" % (r.spex_type, r.file.split(".")[0]), st=r.st_num, w=w[o], f=f[o], kind="spex"))
    return out
def _svo_model(path, wmin=3000., wmax=60000., R=600.):
    """read an SVO ascii model (Angstrom, f_lambda) and bin it to resolution R (cached as .npy)"""
    c = path[:-4] + "_R%d.npy" % R
    if os.path.exists(c): a = np.load(c); return a[0], a[1]
    d = np.loadtxt(path, comments="#", usecols=(0, 1)); w, f = d[:, 0], d[:, 1]; k = (w >= wmin) & (w <= wmax); w, f = w[k], f[k]
    edges = np.exp(np.arange(np.log(wmin), np.log(wmax), 1.0 / R)); idx = np.digitize(w, edges)
    # trapezoid-weighted bin means
    dw = np.gradient(w); num = np.bincount(idx, f * dw, minlength=len(edges) + 1); den = np.bincount(idx, dw, minlength=len(edges) + 1)
    ok = den > 0; wc = np.bincount(idx, w * dw, minlength=len(edges) + 1)[ok] / den[ok]; fc = num[ok] / den[ok]
    np.save(c, np.array([wc, fc])); return wc, fc
def model_templates(sub):
    import pandas as pd
    P = pd.read_csv("%s/templates/%s/picked.csv" % (E, sub)); out = []
    for r in P[P.ok].itertuples():
        p = "%s/templates/%s/%s" % (E, sub, r.file)
        if not (os.path.exists(p) or os.path.exists(p[:-4] + "_R600.npy")): continue
        w, f = _svo_model(p)
        out.append(dict(name="%s Teff %d logg %.1f" % ({"atmo2020": "ATMO2020", "btsettl": "BT-Settl"}[sub], r.teff, r.logg), teff=r.teff, logg=r.logg, w=w, f=f, kind=sub))
    return out
_ext = None
def ccm_alam_av(w):
    """A(lambda)/A(V) from the STScI CCM89 R_V=3.1 table (x in inverse microns, A/E(B-V)); linear extrapolation is not used: clipped at the table ends"""
    global _ext
    if _ext is None:
        from astropy.io import fits
        with fits.open(E + "/templates/milkyway_diffuse_001.fits") as h:
            x = np.asarray(h[1].data.field(0), float); a = np.asarray(h[1].data.field(1), float)
        o = np.argsort(x); _ext = (x[o], a[o] / 3.1)
    return np.interp(1e4 / np.asarray(w, float), _ext[0], _ext[1])

# ------------------------------------------------------------------ grids
def galaxy_grid(filters, zgrid, with_qso=True):
    """model f_nu [nz, ntemplate, nfilter] for the 12 EAZY templates (+ quasar as template 12), IGM applied; arbitrary per-template scale"""
    T = eazy_templates() + ([qso_template()] if with_qso else [])
    G = np.zeros((len(zgrid), len(T), len(filters)))
    for iz, z in enumerate(zgrid):
        for it, (w, f) in enumerate(T):
            wo = w * (1 + z); k = (wo > 2500) & (wo < 6.5e4)
            if it == 12 and wo[k][-1] < 2.5e4:
                pass
            fo = f[k] * igm(z, wo[k])
            for jf, fn in enumerate(filters):
                G[iz, it, jf] = synth(wo[k], fo, fn)
    return G
def star_grid(filters):
    """list of (name, kind, f_nu[nfilter]) for dwarfs and reddened stars; nan where a template does not cover a filter"""
    out = []
    for t in spex_templates() + model_templates("atmo2020") + model_templates("btsettl"):
        out.append((t["name"], t["kind"], np.array([synth(t["w"], t["f"], fn) for fn in filters])))
    for t in model_templates("btsettl"):
        if t["teff"] not in (2600, 3200, 3800, 5000): continue
        for av in (2, 4, 6, 8, 10):
            f = t["f"] * 10 ** (-0.4 * av * ccm_alam_av(t["w"]))
            out.append(("%s A_V %d" % (t["name"], av), "reddened", np.array([synth(t["w"], f, fn) for fn in filters])))
    return out
