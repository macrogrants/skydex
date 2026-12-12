"""Channel B step 2 (rule B0): merge the F158, F062 and F184 visit-coadd catalogues of the NGC 300 field by position,
convert to AB magnitudes, and make the diagnostics from which the star/galaxy rule, the red-giant tip and the red-giant
colour box are fixed. No sky maps are made here.  Output: work/dwarfgal/n300/merged.parquet, b0_diag.png, b0_numbers.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = "work/dwarfgal/n300"; RA0, DE0 = 13.722702, -37.684212      # NGC 300 (NED position)
def tp(ra, dec, ra0=RA0, dec0=DE0):
    a, d, a0, d0 = map(np.radians, (ra, dec, ra0, dec0)); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    return np.degrees(np.cos(d) * np.sin(a - a0) / c) * 3600, np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c) * 3600
def mag(f): return 31.4 - 2.5 * np.log10(np.where(f > 0, f, np.nan))
V = {"f158": "03038001001001", "f184": "03038001002001", "f062": "03038001003001"}
D = {f: pd.read_parquet("%s/cat/v%s.parquet" % (O, v)) for f, v in V.items()}
for f, d in D.items():
    d["x"], d["y"] = tp(d.ra_centroid.values, d.dec_centroid.values); d.dropna(subset=["x", "y"], inplace=True); print(f, len(d), "rows; psf_flux>0:", int((d.psf_flux > 0).sum()))
A = D["f158"].reset_index(drop=True); out = pd.DataFrame(dict(ra=A.ra_centroid, dec=A.dec_centroid, x=A.x, y=A.y, cell=A.cell, exptime=A.cell_exptime))
for c in ("psf_flux", "psf_flux_err", "aper01_flux", "aper02_flux", "aper04_flux", "aper08_flux", "kron_flux", "sharpness", "roundness1", "is_extended", "fluxfrac_radius_50", "fwhm", "semimajor", "ellipticity", "segment_area", "nn_distance", "warning_flags", "image_flags", "psf_flags", "psf_gof"):
    out[c + "_158"] = A[c].values
T = cKDTree(np.c_[A.x, A.y])
for f in ("f062", "f184"):
    B = D[f].reset_index(drop=True); dist, j = cKDTree(np.c_[B.x, B.y]).query(np.c_[A.x, A.y], k=1); out["sep_" + f[1:]] = dist
    # mutual nearest neighbours only
    dist2, i2 = T.query(np.c_[B.x, B.y], k=1); mutual = i2[j] == np.arange(len(A))
    for c in ("psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux", "fluxfrac_radius_50", "is_extended", "sharpness"):
        v = B[c].values[j].astype("f8"); v[~mutual] = np.nan; out[c + "_" + f[1:]] = v
    out.loc[~mutual, "sep_" + f[1:]] = np.nan
out["m158"] = mag(out.psf_flux_158); out["m062"] = mag(out.psf_flux_062); out["m184"] = mag(out.psf_flux_184); out["e158"] = 1.0857 * out.psf_flux_err_158 / out.psf_flux_158
out["r_arcmin"] = np.hypot(out.x, out.y) / 60; out["conc"] = mag(out.aper01_flux_158) - mag(out.aper04_flux_158)
out.to_parquet(O + "/merged.parquet"); M = out; L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); L.append(s)
P("rows F158:", len(M), "matched to F062 within 0.1 arcsec:", int((M.sep_062 < 0.1).sum()), "to F184:", int((M.sep_184 < 0.1).sum()))
P("match separation percentiles F062 (arcsec) 50/90/99:", np.round(np.nanpercentile(M.sep_062, [50, 90, 99]), 3), "F184:", np.round(np.nanpercentile(M.sep_184, [50, 90, 99]), 3))
P("exposure time per cell (s) percentiles 5/50/95:", np.round(np.nanpercentile(M.exptime, [5, 50, 95]), 0))
P("is_extended_158 value counts:", M.is_extended_158.value_counts().to_dict())
for lo, hi in ((19, 20), (20, 21), (21, 22), (22, 23), (23, 24), (24, 25), (25, 26), (26, 27)):
    s = M[(M.m158 > lo) & (M.m158 < hi) & (M.r_arcmin > 12)]
    if len(s) < 20: continue
    P("F158 %d-%d outer: n=%d  conc 16/50/84 = %s  ffr50 16/50/84 = %s  sharp 16/50/84 = %s  fwhm 50 = %.2f  frac is_extended = %.3f  frac matched F062 = %.3f" % (lo, hi, len(s), np.round(np.nanpercentile(s.conc, [16, 50, 84]), 3), np.round(np.nanpercentile(s.fluxfrac_radius_50_158, [16, 50, 84]), 3),
      np.round(np.nanpercentile(s.sharpness_158, [16, 50, 84]), 3), np.nanmedian(s.fwhm_158), np.mean(s.is_extended_158 == True), np.mean(s.sep_062 < 0.1)))
fig, ax = plt.subplots(2, 3, figsize=(21, 13)); o = M[M.r_arcmin > 12]
ax[0, 0].hexbin(o.m158, o.conc, extent=(17, 28, -0.5, 3.5), gridsize=220, bins="log", cmap="magma"); ax[0, 0].set_xlabel("F158 psf AB"); ax[0, 0].set_ylabel("m(0.1 arcsec) - m(0.4 arcsec)")
ax[0, 1].hexbin(o.m158, o.fluxfrac_radius_50_158, extent=(17, 28, 0, 12), gridsize=220, bins="log", cmap="magma"); ax[0, 1].set_xlabel("F158"); ax[0, 1].set_ylabel("fluxfrac_radius_50 (pix)")
ax[0, 2].hexbin(o.m158, o.sharpness_158, extent=(17, 28, 0, 1.5), gridsize=220, bins="log", cmap="magma"); ax[0, 2].set_xlabel("F158"); ax[0, 2].set_ylabel("sharpness")
m = o[o.sep_062 < 0.1]
ax[1, 0].hexbin(m.m062 - m.m158, m.m158, extent=(-1.5, 4, 17, 28), gridsize=260, bins="log", cmap="magma"); ax[1, 0].invert_yaxis(); ax[1, 0].set_xlabel("F062 - F158 (AB)"); ax[1, 0].set_ylabel("F158"); ax[1, 0].set_title("r > 12 arcmin, all matched")
m2 = M[(M.sep_184 < 0.1) & (M.r_arcmin > 12)]
ax[1, 1].hexbin(m2.m158 - m2.m184, m2.m158, extent=(-1.5, 1.5, 17, 28), gridsize=260, bins="log", cmap="magma"); ax[1, 1].invert_yaxis(); ax[1, 1].set_xlabel("F158 - F184 (AB)")
h, e = np.histogram(o.m158.dropna(), bins=np.arange(17, 28.01, 0.1)); ax[1, 2].step(e[:-1], h, where="post"); ax[1, 2].set_yscale("log"); ax[1, 2].set_xlabel("F158 (r > 12 arcmin)")
plt.tight_layout(); plt.savefig(O + "/b0_diag.png", dpi=55)
open(O + "/b0_numbers.txt", "w").write("\n".join(L) + "\n")
