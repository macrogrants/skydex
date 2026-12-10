"""Independent-data cross-check of the two marginal NE features (stands in for a split-half test, since only one VLASS
epoch could be fetched): is the FIRST peak present in VLASS 1.2 and LoTSS, and is the VLASS 1.2 peak present in FIRST?
Values are single-pixel, local-background-subtracted, with local rms."""
import json, warnings, numpy as np
warnings.simplefilter("ignore")
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from astropy.coordinates import SkyCoord
from astropy.stats import sigma_clipped_stats
import astropy.units as u
pk = json.load(open("tables/ne_local_peaks.json"))
P = {"FIRST peak": (pk["FIRST_brightest_within_12arcsec_of_NE_peak"]["ra"], pk["FIRST_brightest_within_12arcsec_of_NE_peak"]["dec"]),
     "VLASS1.2 peak": (pk["VLASS1.2_brightest_within_12arcsec_of_NE_peak"]["ra"], pk["VLASS1.2_brightest_within_12arcsec_of_NE_peak"]["dec"])}
out = {"separation_of_the_two_peaks_arcsec": round(float(SkyCoord(*[v*u.deg for v in P["FIRST peak"]]).separation(SkyCoord(*[v*u.deg for v in P["VLASS1.2 peak"]])).arcsec), 2)}
for tag, fn in [("FIRST", "data/radio/first_skyview.fits"), ("VLASS1.2", "data/radio/vlass1.2_legacyviewer.fits"), ("LoTSS-DR3 6arcsec", "data/lotss_dr3_high.fits")]:
    h = fits.open(fn)[0]; d = np.squeeze(h.data).astype(float); w = WCS(h.header).celestial; sc = float(np.mean(proj_plane_pixel_scales(w))*3600)
    ny, nx = d.shape; yy, xx = np.mgrid[:ny, :nx]
    for k, (ra, dec) in P.items():
        x, y = [float(v) for v in w.world_to_pixel(SkyCoord(ra*u.deg, dec*u.deg))]; r = np.hypot(xx - x, yy - y)*sc
        _, med, rms = sigma_clipped_stats(d[(r > 25) & (r < 60) & np.isfinite(d)], sigma=3)
        v = d[int(round(y)), int(round(x))] - med
        out[f"{tag} at {k}"] = dict(mJy_beam=round(float(v*1e3), 3), rms_mJy=round(float(rms*1e3), 3), snr=round(float(v/rms), 2))
json.dump(out, open("tables/ne_cross_check.json", "w"), indent=1); print(json.dumps(out, indent=1))
