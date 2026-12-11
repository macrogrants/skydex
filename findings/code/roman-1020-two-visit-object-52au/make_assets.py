"""Cutouts and tables for the two-visit object of field r141 (Roman program 1020), from the vetting products.
Inputs : work/movers/r141/pixels_cutouts.npz and pixels_forced.csv (19_r141_pixels.py: 129x129 px L2 cut-outs along each track
         and, in the other visit, at the same sky positions, with the local WCS Jacobian), work/movers/r141/fit_r141_horizons_residuals.csv
Outputs: skydex/movers_r141/v1_track.webp, v1_same_sky_on_v2.webp, v2_track.webp, v2_same_sky_on_v1.webp
         (median over the non-F213 exposures after resampling every cut-out north up, east left; 9.0 arcsec; 512x512; one stretch
         per pair), detections.csv (per-detection astrometry), pixel_photometry.csv (forced photometry of all four sets)
usage (from the project root): python skydex/movers_r141/make_assets.py"""
import numpy as np, pandas as pd
from PIL import Image
from scipy.ndimage import map_coordinates
W = 'work/movers/r141/'; out = 'skydex/movers_r141/'; H = 64; N = 180; FOV = 9.0; sc = FOV / N
F = pd.read_csv(W + 'pixels_forced.csv'); Z = np.load(W + 'pixels_cutouts.npz')
jj, ii = np.mgrid[:N, :N]; dE = -(ii - (N - 1) / 2) * sc; dN = ((N - 1) / 2 - jj) * sc          # row 0 = north, column 0 = east
def stack(setname):
    g = F[(F.set == setname) & (F.filt != 'f213')].sort_values('k'); st = []
    for r in g.itertuples():
        a = Z['%s|%02d|%s' % (setname, r.k, r.filt)].astype(float); a = a - np.nanmedian(a); a = a / (1.4826 * np.nanmedian(np.abs(a)) + 1e-9)
        x = H + r.fx + r.jxE * dE + r.jxN * dN; y = H + r.fy + r.jyE * dE + r.jyN * dN; ok = np.isfinite(a).astype(float)
        v = map_coordinates(np.nan_to_num(a), [y, x], order=1, cval=0.0); w = map_coordinates(ok, [y, x], order=1, cval=0.0); st.append(np.where(w > 0.9, v / np.maximum(w, 1e-6), np.nan))
    return np.nanmedian(np.array(st), axis=0), len(st)
c = slice(N // 2 - 5, N // 2 + 6)
for v, vo, d, do in ((1, 2, '2026-10-24', '2026-11-01'), (2, 1, '2026-11-01', '2026-10-24')):
    tr, nt = stack('v%d_track' % v); rf, nr = stack('v%dpos_on_v%d' % (v, vo)); hi = max(6.0, 0.8 * np.nanmax(tr[c, c]))
    for im, name in ((tr, 'v%d_track' % v), (rf, 'v%d_same_sky_on_v%d' % (v, vo))):
        g = np.nan_to_num(np.clip((im + 1.0) / (hi + 1.0), 0, 1)); Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.BICUBIC).convert('RGB').save(out + name + '.webp', 'WEBP', quality=82, method=6)
    print('visit %d (%s): track median of %d cut-outs, centre peak %.1f; same sky on %s: median of %d cut-outs, centre peak %.1f (noise units of one exposure); stretch -1..%.1f' % (v, d, nt, np.nanmax(tr[c, c]), do, nr, np.nanmax(rf[c, c]), hi))
R = pd.read_csv(W + 'fit_r141_horizons_residuals.csv')
D = pd.DataFrame(dict(visit=R.visit, date=[u[:10] for u in R.utc_mid], exp=R.exp, filt=R.filt, det=R.det, utc_mid=R.utc_mid, mjd_utc=R.mjd_utc.round(9), mjd_tdb=R.mjd_tdb.round(9), ra_deg=R.ra.round(9), dec_deg=R.dec.round(9),
                      err_arcsec=R.sig_ra.round(4), catalogue_ra_err_arcsec=R.cat_ra_err.round(4), catalogue_dec_err_arcsec=R.cat_dec_err.round(4), fit_res_E_arcsec=R.res_E_arcsec.round(4), fit_res_N_arcsec=R.res_N_arcsec.round(4),
                      psf_flux_nJy=R.psf_flux.round(1), psf_flux_err_nJy=R.psf_flux_err.round(1), ab=(31.4 - 2.5 * np.log10(R.psf_flux)).round(2), image_flags=R.image_flags, fwhm_arcsec=R.fwhm.round(3), x_psf=R.x_psf.round(2), y_psf=R.y_psf.round(2),
                      roman_helio_x_au=R.roman_helio_x_au.round(9), roman_helio_y_au=R.roman_helio_y_au.round(9), roman_helio_z_au=R.roman_helio_z_au.round(9)))
D.to_csv(out + 'detections.csv', index=False); F.drop(columns=['fx', 'fy']).round(6).to_csv(out + 'pixel_photometry.csv', index=False); print(len(D), 'detections;', len(F), 'pixel measurements')
