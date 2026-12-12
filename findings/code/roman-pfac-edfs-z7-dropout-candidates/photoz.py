"""Template-fitting photometric redshifts for dropout candidates, with stellar/dwarf alternatives fitted alongside.
  galaxies : non-negative combination of the 12 EAZY tweak_fsps_QSF_12_v3 templates at each redshift (as EAZY does), Inoue+14 IGM
  quasar   : Selsing+16 composite, single amplitude, at each redshift
  stars    : every SpeX / ATMO 2020 / BT-Settl / reddened-star template, single amplitude; filters a template does not cover are
             left out of that template's chi-square (noted in n_used)
  errors   : measured flux errors with a fractional model/systematic floor added in quadrature (SYS, default 0.08 of the model-independent
             flux, applied to detections)
  p(z)     : exp(-chi2/2) with a flat prior in redshift on the grid 0.01 .. 12 (no luminosity prior; stated wherever P(z>6) is quoted)
Grids are cached in work/highz/photoz_grid_<hash>.npz."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, hashlib, numpy as np
from scipy.optimize import nnls
sys.path.insert(0, "code/highz")
import sedlib as S
ZG = np.round(np.concatenate([np.arange(0.01, 6.0, 0.03), np.arange(6.0, 12.001, 0.05)]), 3)
SYS = 0.08

def grids(filters):
    h = hashlib.md5(("|".join(filters) + "v2").encode()).hexdigest()[:10]; p = "work/highz/photoz_grid_%s.npz" % h
    if os.path.exists(p):
        d = np.load(p, allow_pickle=True); return d["G"], list(d["names"]), list(d["kinds"]), d["SF"]
    G = S.galaxy_grid(filters, ZG); st = S.star_grid(filters)
    names = [s[0] for s in st]; kinds = [s[1] for s in st]; SF = np.array([s[2] for s in st])
    np.savez(p, G=G, names=np.array(names, dtype=object), kinds=np.array(kinds, dtype=object), SF=SF); return G, names, kinds, SF

def fit(filters, flux, err, sys=SYS):
    """flux, err in any linear unit (nJy); nan for missing bands.  Returns a dict of results."""
    flux = np.asarray(flux, float); err = np.asarray(err, float); ok = np.isfinite(flux) & np.isfinite(err) & (err > 0)
    G, names, kinds, SF = grids(list(filters))
    e = np.sqrt(err ** 2 + (sys * np.clip(flux, 0, None)) ** 2)
    f, e = flux[ok], e[ok]; nb = int(ok.sum())
    chi = np.zeros(len(ZG)); chiq = np.zeros(len(ZG)); coef = np.zeros((len(ZG), 12))
    for iz in range(len(ZG)):
        A = (G[iz, :12][:, ok] / e).T
        # scale columns for conditioning
        sc = np.sqrt((A ** 2).sum(axis=0)); sc[sc == 0] = 1.0
        c, rn = nnls(A / sc, f / e); chi[iz] = rn ** 2; coef[iz] = c / sc
        q = G[iz, 12][ok] / e; a = max(0.0, (q * f / e).sum() / max((q * q).sum(), 1e-300)); chiq[iz] = ((f / e - a * q) ** 2).sum()
    # stars
    cs = np.full(len(names), np.inf); nu = np.zeros(len(names), int); amp = np.zeros(len(names))
    for i in range(len(names)):
        k = ok & np.isfinite(SF[i])
        if k.sum() < 2 or not (SF[i][k] > 0).any(): continue
        ee = np.sqrt(err[k] ** 2 + (sys * np.clip(flux[k], 0, None)) ** 2); q = SF[i][k] / ee
        a = max(0.0, (q * flux[k] / ee).sum() / (q * q).sum()); cs[i] = ((flux[k] / ee - a * q) ** 2).sum() + 0.0; nu[i] = k.sum(); amp[i] = a
    # stars fitted on fewer bands are compared on chi2 plus the chi2 that the dropped bands contribute to the best galaxy fit is NOT added:
    # this favours the stellar alternative (conservative for a high-redshift claim)
    p = np.exp(-0.5 * (chi - chi.min())); w = np.gradient(ZG); p = p * w; p /= p.sum()
    hi = ZG >= 6.0; lo = ZG < 5.0
    izb = int(np.argmin(chi)); izh = int(np.argmin(np.where(hi, chi, np.inf))); izl = int(np.argmin(np.where(lo, chi, np.inf)))
    cdf = np.cumsum(p); ist = int(np.argmin(cs)); iq = int(np.nanargmin(chiq))          # the composite does not cover every band at low redshift (nan there)
    def band(c):
        return [round(float(ZG[np.searchsorted(cdf, q)]), 2) for q in (0.16, 0.84)] if True else None
    return dict(nband=nb, z_best=float(ZG[izb]), chi2_best=float(chi[izb]), z_hi=float(ZG[izh]), chi2_hi=float(chi[izh]), z_lo=float(ZG[izl]), chi2_lo=float(chi[izl]),
                p_z_gt6=float(p[hi].sum()), p_z_gt6p5=float(p[ZG >= 6.5].sum()), z16=band(cdf)[0], z84=band(cdf)[1],
                z_qso=float(ZG[iq]), chi2_qso=float(chiq[iq]), chi2_qso_hi=float(np.nanmin(chiq[hi])), star_best=names[ist], star_kind=kinds[ist], chi2_star=float(cs[ist]),
                star_nband=int(nu[ist]), chi2_dwarf=float(min([cs[i] for i in range(len(names)) if kinds[i] in ("spex", "atmo2020")] or [np.inf])),
                dwarf_best=names[int(np.argmin([cs[i] if kinds[i] in ("spex", "atmo2020") else np.inf for i in range(len(names))]))],
                zgrid=ZG, chi2_z=chi, chi2_qso_z=chiq, pz=p / w,
                model_hi=(coef[izh][:, None] * G[izh, :12]).sum(axis=0), model_lo=(coef[izl][:, None] * G[izl, :12]).sum(axis=0), model_star=amp[ist] * SF[ist])
