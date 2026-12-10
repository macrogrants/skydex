#!/usr/bin/env python
"""diffimg.py tic ra dec sector tc dur_h datadir : TESScut difference image (out-of-transit minus in-transit) and its centroid."""
import sys, os, glob, numpy as np, warnings
warnings.filterwarnings("ignore")
from astroquery.mast import Tesscut
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
tic, ra, dec, sec, tc, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]) / 24, sys.argv[7]
d = os.path.join(out, tic, "tesscut"); os.makedirs(d, exist_ok=True)
ex = glob.glob(os.path.join(d, f"tess-s{sec:04d}-*_astrocut.fits"))
if not ex:
    man = Tesscut.download_cutouts(coordinates=SkyCoord(ra, dec, unit="deg"), size=15, sector=sec, path=d); ex = [str(man["Local Path"][0])]
with fits.open(ex[0]) as h:
    D = h[1].data; w = WCS(h[2].header); t = D["TIME"]; F = D["FLUX"]; q = D["QUALITY"]
    x0, y0 = [float(v) for v in w.all_world2pix(ra, dec, 0)]
ok = (q == 0) & np.isfinite(t)
inn = ok & (np.abs(t - tc) < 0.25 * dur)
oot = ok & (np.abs(t - tc) > 0.75 * dur) & (np.abs(t - tc) < 2.0 * dur)
# split out-of-transit in two halves for a null (control) difference image
pre = oot & (t < tc); post = oot & (t > tc)
def cen(img, x0, y0):
    yi, xi = np.unravel_index(np.nanargmax(img[3:12, 3:12]), (9, 9)); yi += 3; xi += 3
    yy, xx = np.mgrid[yi - 2:yi + 3, xi - 2:xi + 3]; sub = np.clip(img[yi - 2:yi + 3, xi - 2:xi + 3], 0, None)
    return float((sub * xx).sum() / sub.sum()), float((sub * yy).sum() / sub.sum()), float(img[yi, xi])
if inn.sum() < 2 or pre.sum() < 3 or post.sum() < 3: print(tic, sec, "insufficient frames", inn.sum(), pre.sum(), post.sum()); sys.exit()
diff = np.nanmean(F[oot], axis=0) - np.nanmean(F[inn], axis=0)
null = np.nanmean(F[pre], axis=0) - np.nanmean(F[post], axis=0)
mean = np.nanmean(F[oot], axis=0) - np.nanpercentile(np.nanmean(F[oot], axis=0), 10)
noise = 1.4826 * np.nanmedian(np.abs(null - np.nanmedian(null)))
cx, cy, pk = cen(diff, x0, y0); mx, my, mpk = cen(mean, x0, y0)
off = np.hypot(cx - x0, cy - y0)
print(f"TIC {tic} s{sec} tc {tc:.3f}: n_in {inn.sum()} n_oot {oot.sum()} | target pix ({x0:.2f},{y0:.2f}) | diff centroid ({cx:.2f},{cy:.2f}) offset {off:.2f} px = {off*21:.1f} arcsec | diff peak {pk:.1f} e/s = {pk/noise:.1f} x null-image scatter | brightest-star centroid in mean image ({mx:.2f},{my:.2f}) | diff flux in 3x3 at target / at diff peak: {np.nansum(diff[int(round(y0))-1:int(round(y0))+2, int(round(x0))-1:int(round(x0))+2]):.1f} / {np.nansum(diff[int(round(cy))-1:int(round(cy))+2, int(round(cx))-1:int(round(cx))+2]):.1f}")
sra, sdec = [float(v) for v in w.all_pix2world(cx, cy, 0)]
print(f"   diff-centroid sky position RA {sra:.5f} Dec {sdec:.5f}")
with open(os.path.join(out, "diffimg_results.csv"), "a") as fh:
    fh.write(f"{tic},{sec},{tc:.4f},{inn.sum()},{oot.sum()},{x0:.2f},{y0:.2f},{cx:.2f},{cy:.2f},{off:.2f},{off*21:.1f},{pk/noise:.1f},{sra:.5f},{sdec:.5f}\n")
np.save(os.path.join(d, f"diff_s{sec:04d}_{tc:.3f}.npy"), np.array([diff, null, mean]))
