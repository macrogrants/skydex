#!/usr/bin/env python
"""Second estimate of the candidate's radius: black-body fit to its eight Roman magnitudes at the distance of M13.

  19_sed_radius.py <out json>
Magnitudes: per-visit coadd catalogues of program 1055 (PSF fluxes; the first pointing where available, the
second otherwise).  Effective wavelengths are nominal filter centres.  Distance 7.1 kpc (distance modulus 14.26),
no reddening correction.  A black body is a poor model of an M dwarf (molecular bands), so this is a consistency
check on the 0.44 solar-radius estimate, not a measurement; a 10 percent error floor per band is used.
Also: position relative to the main-sequence ridge in five colours (stars within 0.25 mag in F146, 6 to 14 arcmin
from the centre), and how far an equal pair (0.75 mag brighter at the same colour) would sit.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, glob
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
COL = os.path.join(ROOT, "work", "m13", "colors")
RA, DEC = 250.322290, 36.600407; CEN = (250.4218, 36.4599)
LAM = dict(f062=0.62, f087=0.87, f106=1.06, f129=1.29, f146=1.46, f158=1.58, f184=1.84, f213=2.13)
pick = dict(f062="v02001001002001", f087="v01001001002001", f106="v02001001003001", f129="v02001001004001", f146="v01001001003001",
            f158="v01001001014001", f184="v02001001006001", f213="v01001001001001")
cat = {}
for f, v in pick.items():
    d = pd.read_parquet(os.path.join(COL, f"{v}_{f}.parquet"), columns=["ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "nn_distance"])
    d["x"] = (d.ra_psf - RA) * np.cos(np.radians(DEC)) * 60; d["y"] = (d.dec_psf - DEC) * 60       # arcmin
    d = d[np.isfinite(d.x) & np.isfinite(d.y) & np.isfinite(d.psf_flux) & (d.psf_flux > 0)].reset_index(drop=True)
    cat[f] = d
star = {}
for f, d in cat.items():
    i = np.hypot(d.x, d.y).idxmin(); assert np.hypot(d.x, d.y)[i] * 60 < 0.15
    star[f] = (float(d.psf_flux[i]), float(d.psf_flux_err[i]))
mag = {f: 31.4 - 2.5 * np.log10(v[0]) for f, v in star.items()}
# black body: f_nu = pi B_nu(T) (R/d)^2
h, c, kB = 6.62607e-27, 2.99792e10, 1.38065e-16; RSUN = 6.957e10; D = 7.1e3 * 3.0857e18
fl = np.array([star[f][0] for f in LAM]) * 1e-32            # nJy -> erg/s/cm2/Hz
er = np.hypot(np.array([star[f][1] for f in LAM]) * 1e-32, 0.10 * fl)
nu = c / (np.array(list(LAM.values())) * 1e-4)
best = None; prof = []
for T in np.arange(2800, 5201, 20):
    B = 2 * h * nu ** 3 / c ** 2 / np.expm1(h * nu / (kB * T)) * np.pi
    s = (fl * B / er ** 2).sum() / (B * B / er ** 2).sum(); chi = (((fl - s * B) / er) ** 2).sum()
    prof.append((T, chi, np.sqrt(s) * D / RSUN))
    if best is None or chi < best[1]: best = (T, chi, np.sqrt(s) * D / RSUN)
prof = np.array(prof); ok = prof[:, 1] < best[1] + 1.0
out = dict(mags_AB={f: round(m, 3) for f, m in mag.items()}, blackbody=dict(T_K=float(best[0]), chi2=float(best[1]), dof=6, R_sun=float(best[2]),
           T_range_1sig=[float(prof[ok, 0].min()), float(prof[ok, 0].max())], R_range_1sig=[float(prof[ok, 2].min()), float(prof[ok, 2].max())]),
           distance_kpc=7.1, note="10 percent error floor per band; black body is a crude model for an M dwarf")
L = 4 * np.pi * (best[2] * RSUN) ** 2 * 5.6704e-5 * best[0] ** 4 / 3.828e33
out["blackbody"]["L_sun"] = float(L)
# ridge test in colours against F146 of the first pointing
from scipy.spatial import cKDTree
a = cat["f146"]; rc = np.hypot((a.ra_psf - CEN[0]) * np.cos(np.radians(CEN[1])), a.dec_psf - CEN[1]) * 60
m146 = 31.4 - 2.5 * np.log10(a.psf_flux.clip(lower=1e-3)); base = a[(rc > 6) & (rc < 14) & (np.abs(m146 - mag["f146"]) < 0.25) & (a.nn_distance > 1.0)]
up = a[(rc > 6) & (rc < 14) & (np.abs(m146 - (mag["f146"] + 0.75)) < 0.25) & (a.nn_distance > 1.0)]      # single stars that would make an equal pair of this brightness
ta = cKDTree(np.c_[base.x, base.y]); tu = cKDTree(np.c_[up.x, up.y]); out["ridge"] = {}
for f in ("f062", "f087", "f106", "f184", "f213"):
    d = cat[f]; t = cKDTree(np.c_[d.x, d.y]); res = {}
    for nm, S, tr in (("single", base, ta), ("pair", up, tu)):
        dd, j = t.query(np.c_[S.x, S.y], distance_upper_bound=0.1 / 60); g = np.isfinite(dd)
        col = (31.4 - 2.5 * np.log10(d.psf_flux.values[j[g]].clip(1e-3))) - (31.4 - 2.5 * np.log10(S.psf_flux.values[g]))
        med = np.median(col); sc = 1.4826 * np.median(np.abs(col - med)); res[nm] = (float(med), float(sc), int(g.sum()))
    cs = mag[f] - mag["f146"]
    out["ridge"][f + "-f146"] = dict(star=round(cs, 3), single_ridge=round(res["single"][0], 3), single_scatter=round(res["single"][1], 3), n_single=res["single"][2],
                                     offset_from_single_sigma=round((cs - res["single"][0]) / res["single"][1], 2),
                                     pair_locus=round(res["pair"][0], 3), offset_from_pair_sigma=round((cs - res["pair"][0]) / res["single"][1], 2))
print(json.dumps(out, indent=1)); json.dump(out, open(sys.argv[1], "w"), indent=1)
