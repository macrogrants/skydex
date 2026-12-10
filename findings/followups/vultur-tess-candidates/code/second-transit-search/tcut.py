#!/usr/bin/env python
"""tcut.py tic ra dec sector outdir : TESScut 15x15 cutout -> 3x3 simple-aperture light curve FITS
(columns TIME, FLUX, QUALITY, plus centroid) written as tesscut_s%04d_<tic>_lc.fits; the cutout is kept for difference imaging."""
import sys, os, glob, numpy as np, warnings
warnings.filterwarnings("ignore")
from astroquery.mast import Tesscut
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
tic, ra, dec, sec, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
d = os.path.join(out, tic, "tesscut"); os.makedirs(d, exist_ok=True)
ex = glob.glob(os.path.join(d, f"tess-s{sec:04d}-*_astrocut.fits"))
if not ex:
    man = Tesscut.download_cutouts(coordinates=SkyCoord(ra, dec, unit="deg"), size=15, sector=sec, path=d)
    ex = [str(man["Local Path"][0])]
with fits.open(ex[0]) as h:
    D = h[1].data; w = WCS(h[2].header)
    t = D["TIME"]; F = D["FLUX"]; q = D["QUALITY"]
    x, y = w.all_world2pix(ra, dec, 0); xi, yi = int(round(float(x))), int(round(float(y)))
ny, nx = F.shape[1:]
flat = F.reshape(len(F), -1)
med = np.nanmedian(flat, axis=0); bgpix = med <= np.nanpercentile(med, 25)
bkg = np.nanmedian(flat[:, bgpix], axis=1)
Fb = F - bkg[:, None, None]
ap = Fb[:, yi - 1:yi + 2, xi - 1:xi + 2]
flux = np.nansum(ap, axis=(1, 2))
yy, xx = np.mgrid[yi - 1:yi + 2, xi - 1:xi + 2]
cx = np.nansum(ap * xx, axis=(1, 2)) / flux; cy = np.nansum(ap * yy, axis=(1, 2)) / flux
bad = (q != 0) | ~np.isfinite(flux) | (flux <= 0)
cols = [fits.Column("TIME", "D", array=t), fits.Column("FLUX", "D", array=flux), fits.Column("QUALITY", "J", array=bad.astype(int)),
        fits.Column("BKG", "D", array=bkg), fits.Column("CX", "D", array=cx), fits.Column("CY", "D", array=cy)]
ph = fits.PrimaryHDU(); ph.header["SECTOR"] = sec; ph.header["TICID"] = tic; ph.header["XPIX"] = xi; ph.header["YPIX"] = yi
fits.HDUList([ph, fits.BinTableHDU.from_columns(cols)]).writeto(os.path.join(d, f"tesscut_s{sec:04d}_{tic}_lc.fits"), overwrite=True)
print(tic, sec, "ok", len(t), "cadences; target pixel", xi, yi, "frac bad", round(bad.mean(), 3))
