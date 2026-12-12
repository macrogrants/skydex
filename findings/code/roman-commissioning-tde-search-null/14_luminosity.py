"""Luminosity of the flux change of selected candidates at the redshift of the host (or of the nearest galaxy, as noted).
Input: work/tde/host_redshifts.csv (id, field, oid, z, z_err, z_type, z_source, note; every z copied from a saved catalogue answer in
work/tde/<field>/ext/), work/tde/<field>/classification.csv (aperture-corrected flux change per filter and its error).
Output: work/tde/luminosity.csv.  Flat LCDM, H0 = 70 km/s/Mpc, Omega_m = 0.3 (same as 09_expected.py).
  nuLnu = 4 pi D_L^2 nu_obs F_nu at rest wavelength lambda_obs / (1 + z);  M_AB = m_AB - 5 log10(D_L / 10 pc) + 2.5 log10(1 + z)
  blackbody: observed-frame temperature from the two-filter colour (bblib), T_rest = T_obs (1 + z), L_bb = 4 pi D_L^2 x bolometric flux of the
  blackbody normalised to the blue-filter change.  With two filters the temperature is weakly constrained when the source is hot; L_bb is then a
  lower limit in practice and is given with the value at the 68% ends of the colour."""
import os, sys
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd, tdelib as L, bblib as B
from astropy.cosmology import FlatLambdaCDM
import astropy.units as u
cosmo = FlatLambdaCDM(H0=70, Om0=0.3); SIG = 5.670374e-5; C_UM = 2.99792458e14   # micron/s
def t_from_colour(col, b1, b2):
    Tg = np.logspace(np.log10(1500), np.log10(200000), 600); c = np.array([B.colour_ab(T, b1, b2) for T in Tg]); return float(np.interp(col, c[::-1], Tg[::-1])) if c.min() < col < c.max() else (np.inf if col <= c.min() else np.nan)
def lbol(F_nJy, lam, T_obs, dl_cm):
    """bolometric luminosity of a blackbody of observed temperature T_obs whose observed F_nu at lam (micron) is F_nJy"""
    if not np.isfinite(T_obs): return np.nan
    nu = C_UM / lam; x = 6.62607e-27 * nu / (1.380649e-16 * T_obs); bnu = 2 * 6.62607e-27 * nu ** 3 / 2.99792458e10 ** 2 / np.expm1(x)   # erg/s/cm2/Hz/sr
    return float(4 * np.pi * dl_cm ** 2 * F_nJy * 1e-32 * SIG * T_obs ** 4 / (np.pi * bnu))      # observed bolometric flux = F_nu * sigma T^4 / (pi B_nu)
Z = pd.read_csv(L.WORK + "/host_redshifts.csv"); rows = []
for r in Z.itertuples():
    C = pd.read_csv(L.field_dir(r.field) + "/classification.csv").set_index("oid").loc[r.oid]; fb, fr = L.FIELDS[r.field]["filts"]; dl = cosmo.luminosity_distance(r.z).to(u.cm).value
    d = dict(id=r.id, z=r.z, z_err=r.z_err, z_type=r.z_type, z_source=r.z_source, note=r.note, D_L_Mpc=dl / 3.0857e24, kpc_per_arcsec=float(cosmo.kpc_proper_per_arcmin(r.z).value / 60))
    for fl in (fb, fr):
        F = abs(C["D_" + fl]); e = C["eD_" + fl]; lam = B.LAM[fl]; d["dF_%s_nJy" % fl] = F; d["e_dF_%s_nJy" % fl] = e; d["rest_um_" + fl] = lam / (1 + r.z)
        d["nuLnu_%s_erg_s" % fl] = 4 * np.pi * dl ** 2 * (C_UM / lam) * F * 1e-32; d["M_AB_" + fl] = 31.4 - 2.5 * np.log10(F) - 5 * np.log10(dl / 3.0857e19) + 2.5 * np.log10(1 + r.z) if F > 0 else np.nan
    col = C["colour"]; ce = C["colour_err"]; d["colour_kind"] = "one pair of dates"
    if not np.isfinite(col) and np.isfinite(C.get("colour_approx_shifted", np.nan)):   # pfac1084: filters 5-7 days apart (change [10]); the redder of the two versions
        col = C["colour_approx_shifted"]; ce = C["colour_approx_shifted_err"]; d["colour_kind"] = "approximate, filters 5-7 days apart, shifted to a common end date"; d["colour_raw"] = C["colour_approx_raw"]; d["colour_raw_err"] = C["colour_approx_raw_err"]
        F = abs(C["D_approx_red"]); lam = B.LAM[fr]; d["dF_%s_nJy" % fr] = F; d["nuLnu_%s_erg_s" % fr] = 4 * np.pi * dl ** 2 * (C_UM / lam) * F * 1e-32; d["M_AB_" + fr] = 31.4 - 2.5 * np.log10(F) - 5 * np.log10(dl / 3.0857e19) + 2.5 * np.log10(1 + r.z)
    d["colour"] = col; d["colour_err"] = ce
    # colour of F_nu ~ nu^(1/3) (the bluest a steady accretion disc gets in the optical): how many sigma bluer is the change?
    d["colour_nu_one_third"] = -(2.5 / 3) * np.log10(B.LAM[fr] / B.LAM[fb]); d["sigma_bluer_than_nu_one_third"] = (d["colour_nu_one_third"] - col) / ce if np.isfinite(ce) and ce > 0 else np.nan
    for tag, c_ in (("", col), ("_red_end", col + ce), ("_blue_end", col - ce)):
        T = t_from_colour(c_, fb, fr); d["T_obs_K" + tag] = T; d["T_rest_K" + tag] = T * (1 + r.z); d["L_bb_erg_s" + tag] = lbol(abs(C["D_" + fb]), B.LAM[fb], T, dl)
    rows.append(d)
R = pd.DataFrame(rows); R.to_csv(L.WORK + "/luminosity.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda v: "%.4g" % v); print(R.drop(columns=["z_source", "note"]).T.to_string())
