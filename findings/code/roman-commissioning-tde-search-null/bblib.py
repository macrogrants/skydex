"""Blackbody fits to difference fluxes in Roman / Rubin bands (monochromatic at the pivot wavelength; honest about what that can constrain)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np
# pivot wavelengths in micron: Roman WFI filter names encode them (F062 = 0.62 micron, ...); Rubin ugrizy effective wavelengths (nominal)
LAM = {"f062": 0.62, "f087": 0.87, "f106": 1.06, "f129": 1.29, "f146": 1.46, "f158": 1.58, "f184": 1.84, "f213": 2.13,
       "u": 0.368, "g": 0.478, "r": 0.622, "i": 0.753, "z": 0.869, "y": 0.971}
HC_K = 14387.77     # h c / k in micron K
def bb_fnu(lam_um, T):
    """blackbody f_nu shape (arbitrary units) at observed wavelength lam for OBSERVED-frame temperature T"""
    x = HC_K / (np.asarray(lam_um, float) * T); return 1.0 / (lam_um ** 3 * np.expm1(np.clip(x, 1e-6, 700)))
def fit(bands, flux, err, Tgrid=None):
    """chi2-minimum observed-frame blackbody temperature with a free amplitude; returns dict with T_obs, 68% range, chi2, dof, and chi2 as a function of T"""
    lam = np.array([LAM[b] for b in bands]); f = np.asarray(flux, float); e = np.asarray(err, float)
    Tg = np.logspace(np.log10(1500), np.log10(60000), 400) if Tgrid is None else Tgrid; chi = []
    for T in Tg:
        m = bb_fnu(lam, T); A = (f * m / e ** 2).sum() / (m * m / e ** 2).sum(); chi.append((((f - A * m) / e) ** 2).sum())
    chi = np.array(chi); k = int(np.argmin(chi)); ok = Tg[chi <= chi[k] + 1.0]
    return dict(T_obs=float(Tg[k]), T_lo=float(ok.min()), T_hi=float(ok.max()), chi2=float(chi[k]), dof=len(f) - 2, Tgrid=Tg, chi=chi)
def chi2_at(bands, flux, err, T_obs):
    lam = np.array([LAM[b] for b in bands]); f = np.asarray(flux, float); e = np.asarray(err, float); m = bb_fnu(lam, T_obs)
    A = (f * m / e ** 2).sum() / (m * m / e ** 2).sum(); return float((((f - A * m) / e) ** 2).sum())
def colour_ab(T_obs, b1, b2):
    """AB colour (b1 - b2) of a blackbody of observed-frame temperature T_obs"""
    return float(-2.5 * np.log10(bb_fnu(LAM[b1], T_obs) / bb_fnu(LAM[b2], T_obs)))
