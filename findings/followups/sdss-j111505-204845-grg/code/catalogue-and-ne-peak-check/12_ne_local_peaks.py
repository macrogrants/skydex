"""(a) Brightest pixel within 12" of the NE LoTSS peak in FIRST and VLASS 1.2, with offsets to galaxies A and B, and the same
statistic at 3000 random blank positions (control).
(b) Two-point spectral index between the LoTSS-DR3 6" map (144 MHz) and FIRST (1.4 GHz; 5.4" beam) at fixed positions.
A flat-spectrum compact core would pull alpha towards 0 at its position; lobe plasma is expected near -0.7 or steeper.
Beams differ by 10% and FIRST lacks short spacings, so alpha is indicative only."""
import json, csv, warnings, numpy as np
warnings.simplefilter("ignore")
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from astropy.coordinates import SkyCoord
from astropy.stats import sigma_clipped_stats
import astropy.units as u
from common import *
rng = np.random.default_rng(1)
pk = json.load(open("tables/lotss_peaks.json"))["high"]
P = {"host": (HOST_RA, HOST_DEC), "galaxy A": (168.7938003732498, 20.83534368834301), "galaxy B": (168.7921111137939, 20.83472503623826),
     "NE LoTSS peak": (pk["NE"]["ra"], pk["NE"]["dec"]), "SW LoTSS peak": (pk["SW"]["ra"], pk["SW"]["dec"]), "LoTSS NE Gaussian centre (ILTJ111510.54+205004.9)": (168.793926155891, 20.8346966167022)}
C = {k: SkyCoord(v[0]*u.deg, v[1]*u.deg) for k, v in P.items()}
def load(fn):
    h = fits.open(fn)[0]; d = np.squeeze(h.data).astype(float); w = WCS(h.header).celestial
    return d, w, float(np.mean(proj_plane_pixel_scales(w))*3600)
def stat(d, w, sc, c, R=12.0):
    x, y = [float(v) for v in w.world_to_pixel(c)]; ny, nx = d.shape; yy, xx = np.mgrid[:ny, :nx]; r = np.hypot(xx - x, yy - y)*sc
    ann = (r > 25) & (r < 60) & np.isfinite(d)
    if ann.sum() < 50: return None
    _, med, rms = sigma_clipped_stats(d[ann], sigma=3)
    m = (r <= R) & np.isfinite(d)
    if not m.any(): return None
    j = np.argmax(np.where(m, d, -np.inf)); iy, ix = np.unravel_index(j, d.shape)
    return dict(peak=float(d[iy, ix] - med), rms=float(rms), pos=w.pixel_to_world(ix, iy), at=float(d[int(round(y)), int(round(x))] - med))
out = {}
for tag, fn in [("FIRST", "data/radio/first_skyview.fits"), ("VLASS1.2", "data/radio/vlass1.2_legacyviewer.fits")]:
    d, w, sc = load(fn); s = stat(d, w, sc, C["NE LoTSS peak"])
    o = dict(peak_mJy=round(s["peak"]*1e3, 3), rms_mJy=round(s["rms"]*1e3, 3), snr=round(s["peak"]/s["rms"], 2), ra=round(float(s["pos"].ra.deg), 6), dec=round(float(s["pos"].dec.deg), 6))
    for k in ["galaxy A", "galaxy B", "NE LoTSS peak", "LoTSS NE Gaussian centre (ILTJ111510.54+205004.9)"]: o["offset_arcsec_from_" + k] = round(float(s["pos"].separation(C[k]).arcsec), 2)
    sn = []; ny, nx = d.shape; allc = SkyCoord([v[0] for v in P.values()]*u.deg, [v[1] for v in P.values()]*u.deg); tries = 0
    while len(sn) < 3000 and tries < 50000:
        tries += 1; c = w.pixel_to_world(rng.uniform(65/sc, nx - 65/sc), rng.uniform(65/sc, ny - 65/sc))
        if c.separation(allc).arcsec.min() < 40: continue
        q = stat(d, w, sc, c)
        if q: sn.append(q["peak"]/q["rms"])
    sn = np.array(sn); o["control_n"] = len(sn); o["control_p50"] = round(float(np.median(sn)), 2); o["control_p99"] = round(float(np.percentile(sn, 99)), 2); o["control_max"] = round(float(sn.max()), 2)
    o["control_frac_ge_target"] = round(float((sn >= s["peak"]/s["rms"]).mean()), 4)
    out[tag + "_brightest_within_12arcsec_of_NE_peak"] = o
dl, wl, sl = load("data/lotss_dr3_high.fits"); df, wf, sf = load("data/radio/first_skyview.fits"); dv, wv, sv = load("data/radio/vlass1.2_legacyviewer.fits")
rows = []
for k, c in C.items():
    a = stat(dl, wl, sl, c, R=2.0); b = stat(df, wf, sf, c, R=2.0); v = stat(dv, wv, sv, c, R=2.0)
    L, eL, F, eF = a["at"]*1e3, a["rms"]*1e3, b["at"]*1e3, b["rms"]*1e3
    ln = np.log(1400/144)
    al = np.log(F/L)/ln if F > 0 else np.nan; e = np.hypot(eF/F, eL/L)/ln if F > 0 else np.nan
    al_ul = np.log((F + 3*eF)/L)/ln      # 3-sigma upper bound on alpha (flattest allowed)
    pred3 = L*(3000/144)**(-0.8)          # lobe brightness expected at 3 GHz in a 6" beam for alpha=-0.8 (VLASS beam is 2.5", so lower still)
    rows.append(dict(position=k, lotss144_mJy_beam=round(L, 3), lotss_rms=round(eL, 3), first1400_mJy_beam=round(F, 3), first_rms=round(eF, 3), alpha_144_1400=round(float(al), 2), alpha_err=round(float(e), 2),
                     alpha_3sigma_flattest=round(float(al_ul), 2), vlass1p2_3000_mJy_beam=round(v["at"]*1e3, 3), vlass_rms=round(v["rms"]*1e3, 3), lobe_pred_3GHz_6arcsec_alpha_m0p8_mJy=round(float(pred3), 3)))
out["spectral_index"] = rows
json.dump(out, open("tables/ne_local_peaks.json", "w"), indent=1)
print(json.dumps(out, indent=1))
