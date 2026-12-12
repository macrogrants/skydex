"""Euclid DR1 deep-survey photometry of point sources on the Roman flux scale, and its real noise.
The MER template-fit fluxes are missing for some NIR-only detections and their catalogued errors are far too small for faint
sources, so the joint SED fit uses the 2-FWHM aperture fluxes instead. This script measures, on stars of the program-1062
field, (a) the offset between the Euclid aperture (and template-fit) magnitudes and the magnitudes predicted from the Roman
photometry of the same star through the synthetic colours of M dwarfs (SpeX library; colour relation against F087-F106), and
(b) the scatter of the corrected Euclid flux about the prediction for faint stars, to be used as the flux error.
Source: IRSA TAP, table euclid_dr1_mer_catalogue_deep_survey, one cone of 0.25 deg at the field centre.
usage: 33_euclid_scale.py
Output: work/ucd/ext/euclid_dr1_deep_aper_patch.csv, work/ucd/synth/euclid_dr1_aper_scale.csv, euclid_dr1_aper_noise.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
from scipy.spatial import cKDTree
P = W + "/ext/euclid_dr1_deep_aper_patch.csv"; RA0, DEC0 = 58.885, -49.244
B = ["y", "j", "h"]; RB = {"y": "f106", "j": "f129", "h": "f158"}
if not os.path.exists(P):
    cols = "object_id, ra, dec, vis_det, point_like_prob, spurious_flag, det_quality_flag, " + ", ".join("flux_%s_2fwhm_aper, fluxerr_%s_2fwhm_aper, flux_%s_templfit, fluxerr_%s_templfit" % (b, b, b, b) for b in B)
    q = "SELECT %s FROM euclid_dr1_mer_catalogue_deep_survey WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.4f, %.4f, 0.25)) = 1 AND flux_h_2fwhm_aper > 0.1" % (cols, RA0, DEC0)
    d = tap_sync(IRSA, q, ctx="euclid_dr1_aper_patch", timeout=900, tries=2); d.to_csv(P, index=False)
E = pd.read_csv(P); print("Euclid DR1 deep rows:", len(E))
M = pd.read_parquet(W + "/edfs1062/master.parquet", columns=["ra", "dec", "n", "nexp", "nn", "f_f087", "e_f087", "f_f106", "e_f106", "f_f129", "e_f129", "f_f158", "e_f158", "ext_f129"])
M = M[(np.abs(M.dec - DEC0) < 0.26) & (M.n == M.nexp) & (M.nexp >= 6) & (M.f_f129 / M.e_f129 > 30) & (M.f_f087 / M.e_f087 > 10) & (M.ext_f129 < 0.5) & (M.nn > 2.0)].reset_index(drop=True)
ex, ey = tan_project(E.ra.values, E.dec.values, RA0, DEC0); mx, my = tan_project(M.ra.values, M.dec.values, RA0, DEC0)
dd, ii = cKDTree(np.c_[ex, ey]).query(np.c_[mx, my]); ok = dd < 0.4; M = M[ok].reset_index(drop=True); Q = E.iloc[ii[ok]].reset_index(drop=True)
print("isolated Roman point sources matched within 0.4 arcsec:", len(M))
# synthetic colour relations of M dwarfs: Euclid band minus the nearest Roman band against F087-F106
T = pd.read_csv(W + "/synth/template_mags.csv", low_memory=False); T = T[(T.kind == "spex") & (T.sptn < 10) & T.binary.isna()]
c_t = (T.f087 - T.f106).values; c_s = -2.5 * np.log10(M.f_f087 / M.f_f106).values
edges = np.array([0.2, 0.35, 0.5, 0.65, 0.8, 1.0, 1.2]); mid = 0.5 * (edges[1:] + edges[:-1]); scale = []; noise = []
inr = (c_s > edges[0]) & (c_s < edges[-1])
for b in B:
    rel = np.array([np.nanmedian((T["euclid_" + b] - T[RB[b]]).values[(c_t >= lo) & (c_t < hi)]) for lo, hi in zip(edges[:-1], edges[1:])])
    pred = abmag(M["f_" + RB[b]].values) + np.interp(c_s, mid, rel)                    # predicted Euclid AB magnitude of each star
    pflux = 10 ** (-0.4 * (pred - 23.9))                                               # microJy
    for kind in ("2fwhm_aper", "templfit"):
        f = Q["flux_%s_%s" % (b, kind)].values; e = Q["fluxerr_%s_%s" % (b, kind)].values
        with np.errstate(all="ignore"): dm = (23.9 - 2.5 * np.log10(f)) - pred
        br = inr & (pred > 19.5) & (pred < 22.0) & np.isfinite(dm)
        off = float(np.median(dm[br])); scale.append(dict(band=b, kind=kind, offset_mag=round(off, 4), scatter_mag=round(mad_sigma(dm[br]), 4), n=int(br.sum())))
        corr = 10 ** (0.4 * off)
        for lo, hi in ((22, 23), (23, 24), (24, 25), (25, 26)):
            s = inr & (pred >= lo) & (pred < hi) & np.isfinite(f)
            if s.sum() < 8: continue
            r = f[s] * corr - pflux[s]
            noise.append(dict(band=b, kind=kind, m_lo=lo, m_hi=hi, n=int(s.sum()), median_resid_uJy=round(float(np.median(r)), 4), sigma_resid_uJy=round(mad_sigma(r), 4), median_cat_err_uJy=round(float(np.median(e[s]) * corr), 4),
                              sigma_over_cat_err=round(mad_sigma(r) / (np.median(e[s]) * corr), 2), frac_missing=round(float(1 - np.isfinite(Q["flux_%s_%s" % (b, kind)].values[inr & (pred >= lo) & (pred < hi)]).mean()), 3)))
S = pd.DataFrame(scale); N = pd.DataFrame(noise); S.to_csv(W + "/synth/euclid_dr1_aper_scale.csv", index=False); N.to_csv(W + "/synth/euclid_dr1_aper_noise.csv", index=False)
print(S.to_string()); print(N.to_string())
