#!/usr/bin/env python
"""Follow-up step 22 (task 6): page assets for the wfi04 46793 event (no entry text).

Writes to the project root/skydex/lmc46793/ :
  direct_baseline.webp, diff_in_event.webp, diff_out_of_event.webp  (512x512, north up, east left; the two
  difference images share one linear stretch; the direct image has its own, both recorded in assets.json),
  lightcurve.csv (UTC, MJD, PSF and aperture flux ratios with errors and flags), plot_series.json
  ([hours since first exposure, flux excess, error] for single exposures and 5-exposure means), assets.json.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys, json, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from fu_pix import *
from scipy import ndimage
from astropy.time import Time
from PIL import Image

name = "c46793"; OUT = os.path.join(os.path.dirname(WORK.rstrip("/")), "..", "skydex", "lmc46793"); OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "skydex", "lmc46793")); os.makedirs(OUT, exist_ok=True)
RES = os.path.join(WORK, "results"); T = RULES["targets"][name]; Sr = Series(name, 1)
c = pd.read_csv(os.path.join(RES, "vet_list_cand.csv")); e = c[(c.det == T["det"]) & (c.date == T["date"]) & (c.sid == T["sid"])].iloc[0]
ti = np.arange(Sr.n, dtype=float); shape = pspl_excess(ti, e.i0, e.tE, e.u0) / (pspl_A(e.u0) - 1); t0 = float(np.interp(e.i0, ti, Sr.t)); fwhm = float(2 * e.hwhm * DT_H)
inev = (np.abs(Sr.t - t0) <= fwhm / 2) & Sr.ok; tout = t0 + 3.0; outev = (np.abs(Sr.t - tout) <= fwhm / 2) & Sr.ok; base = (shape < 0.1) & Sr.ok
# ---- stacks in the (integer-shift aligned) detector frame, in nJy per pixel
D, fx, fy, _ = Sr.difference(base); zp = Sr.zp[:, None, None]
d_in = np.nanmean((D * zp)[inev], axis=0); d_out = np.nanmean((D * zp)[outev], axis=0)
al = np.full((Sr.n, Sr.S, Sr.S), np.nan, "f4")
for i in np.where(base & ~outev)[0]:
    im = np.where((Sr.dq[i] & BADDQ) > 0, np.nan, Sr.norm[i]); im = im - np.nanmedian(im)
    al[i] = Sr.shifted(im, int(np.round(Sr.tx[i])) - Sr.c0, int(np.round(Sr.ty[i])) - Sr.c0) * Sr.zp[i]
direct = np.nanmean(al, axis=0); cx = Sr.c0 + np.nanmean(fx[Sr.ok]); cy = Sr.c0 + np.nanmean(fy[Sr.ok])
# ---- orientation: affine (xi east, eta north in arcsec) -> detector pixels from the reference stars within 40 arcsec
st = pd.read_parquet(os.path.join(SEARCH, f"{Sr.det}_d1_stars.parquet")); cd = np.cos(np.radians(T["dec"]))
st = st.assign(xi=(st.ra - T["ra"]) * cd * 3600, eta=(st.dec - T["dec"]) * 3600); g = st[np.hypot(st.xi, st.eta) < 40]
A = np.c_[np.ones(len(g)), g.xi, g.eta]; px = np.linalg.lstsq(A, g.x.values, rcond=None)[0]; py = np.linalg.lstsq(A, g.y.values, rcond=None)[0]
FOV = 9.0; NPIX = 512; s = FOV / NPIX
jj, ii = np.meshgrid(np.arange(NPIX), np.arange(NPIX)); xi = (NPIX / 2 - 0.5 - jj) * s; eta = (NPIX / 2 - 0.5 - ii) * s      # row 0 = north, column 0 = east
X = cx + px[1] * xi + px[2] * eta; Y = cy + py[1] * xi + py[2] * eta
def resample(im): return ndimage.map_coordinates(np.where(np.isfinite(im), im, 0.0), [Y, X], order=3, mode="constant", cval=0.0)
def save(im, lo, hi, fn):
    u8 = (np.clip((im - lo) / (hi - lo), 0, 1) * 255).astype("u1"); p = os.path.join(OUT, fn)
    for q in (90, 80, 70, 60, 50):
        Image.fromarray(u8, "L").save(p, "WEBP", quality=q)
        if os.path.getsize(p) <= 150000: break
    return dict(file=fn, bytes=os.path.getsize(p), quality=q, stretch_min_nJy_per_pix=float(lo), stretch_max_nJy_per_pix=float(hi))
r_in, r_out, r_dir = resample(d_in), resample(d_out), resample(direct)
sg = 1.4826 * np.nanmedian(np.abs(d_out - np.nanmedian(d_out))); lo, hi = -6 * sg, 20 * sg
meta = dict(target="wfi04 sid 46793", ra=T["ra"], dec=T["dec"], field_of_view_arcsec=FOV, pixels=NPIX, arcsec_per_output_pixel=s, orientation="north up, east left", filter="F146", program=1018,
            detector_pa_note="resampled from the detector frame with a cubic spline; native pixel 0.11 arcsec", event_centre_utc=Time(float(np.interp(e.i0, ti, Sr.mjd)), format="mjd").isot, event_fwhm_h=fwhm,
            images=[dict(save(r_dir, np.nanpercentile(r_dir, 20), np.nanpercentile(r_dir, 99.7), "direct_baseline.webp"), description=f"mean of {int((base & ~outev).sum())} out-of-event exposures (baseline direct image); own linear stretch"),
                    dict(save(r_in, lo, hi, "diff_in_event.webp"), description=f"mean difference image of the {int(inev.sum())} exposures within +-FWHM/2 of the event centre; references: out-of-event exposures at matched dither phase"),
                    dict(save(r_out, lo, hi, "diff_out_of_event.webp"), description=f"mean difference image of {int(outev.sum())} exposures centred 3.0 h after the event (same number, same reference construction, same stretch as the in-event difference)")])
# ---- light curve
L = pd.read_csv(os.path.join(FU, f"lc1018_{name}_d1.csv")); S1 = load_set(Sr.det, 1, names=("psf", "err")); Fp = np.array(S1["psf"][Sr.row], "f8"); Ep = np.array(S1["err"][Sr.row], "f8")
out_m = np.abs(L.t_h - t0) > 1.5 * fwhm; sp = 1.4826 * np.nanmedian(np.abs(L.psf_ratio[out_m] - np.nanmedian(L.psf_ratio[out_m])))
LC = pd.DataFrame(dict(utc=Time(L.mjd.values, format="mjd").isot, mjd=L.mjd.round(6), hours_since_first=L.t_h.round(4), psf_flux_ratio=L.psf_ratio.round(5), psf_err_catalogue=(Ep / Fp).round(5), psf_err_empirical=round(float(sp), 5),
                       aper_flux_ratio=L.ap_ratio.round(5), aper_err_empirical=L.ap_err_ratio.round(5), image_flags=L.image_flags, psf_flags=L.psf_flags, used_by_search=L.ok.astype(int)))
LC.to_csv(os.path.join(OUT, "lightcurve.csv"), index=False)
g = L.ok & np.isfinite(L.psf_ratio); t = L.t_h.values[g]; y = L.psf_ratio.values[g] - 1; nb = 5; m = len(t) // nb * nb
single = [[round(float(a), 4), round(float(b), 5), round(float(sp), 5)] for a, b in zip(t, y)]
mean5 = [[round(float(a), 4), round(float(b), 5), round(float(sp / np.sqrt(nb)), 5)] for a, b in zip(t[:m].reshape(-1, nb).mean(1), y[:m].reshape(-1, nb).mean(1))]
json.dump([dict(label="Single exposures", color="#9ca3af", style="points", points=single), dict(label="5-exposure means", color="#2563eb", style="points", points=mean5)], open(os.path.join(OUT, "plot_series.json"), "w"))
meta["lightcurve"] = dict(file="lightcurve.csv", n=int(len(LC)), psf="catalogue PSF flux / common-mode term / out-of-event median", aperture="pixel-level aperture r = 2 pix (0.22 arcsec) on the cutouts / common-mode / out-of-event median",
                          psf_err_empirical="robust scatter of the out-of-event ratios", plot_series="plot_series.json: [hours since first exposure (2026-11-29T23:23 UTC), flux excess = ratio - 1, error]")
json.dump(meta, open(os.path.join(OUT, "assets.json"), "w"), indent=1)
print(json.dumps(meta, indent=1)[:2500]); print(os.listdir(OUT))
