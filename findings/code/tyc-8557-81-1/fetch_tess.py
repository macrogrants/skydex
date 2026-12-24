"""TESS FFI light curves from MAST TESScut: simple aperture photometry for each sector.
Usage: python3 fetch_tess.py RA DEC OUTDIR [max_sectors]
Writes OUTDIR/tess_<sector>.csv (time BTJD, flux, bkg) and prints per-sector LS peak."""
import sys, io, os, zipfile, urllib.request, json, numpy as np
from astropy.io import fits
import nifty_ls
ra, dec, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
maxs = int(sys.argv[4]) if len(sys.argv) > 4 else 6
os.makedirs(out, exist_ok=True)
from astroquery.mast import Tesscut
from astropy.coordinates import SkyCoord
C = SkyCoord(ra, dec, unit="deg")
sectors = sorted({int(x) for x in Tesscut.get_sectors(coordinates=C)["sector"]})
print("sectors:", sectors)
for s in sectors[-maxs:]:
    try:
        h = Tesscut.get_cutouts(coordinates=C, size=11, sector=s)[0]
        d = h[1].data; t = np.asarray(d["TIME"], dtype="float64"); f = np.asarray(d["FLUX"], dtype="float64"); q = np.asarray(d["QUALITY"])
        cy, cx = 5, 5
        ap = np.zeros(f.shape[1:], bool); ap[cy-1:cy+2, cx-1:cx+2] = True
        bkpix = []
        for img in f:
            bkpix.append(np.nanmedian(img[~ap][img[~ap] < np.nanpercentile(img[~ap], 40)]))
        bk = np.array(bkpix)
        flux = np.nansum(f[:, ap], axis=1) - ap.sum() * bk
        ok = (q == 0) & np.isfinite(t) & np.isfinite(flux) & (flux > 0)
        t, flux, bk = t[ok], flux[ok], bk[ok]
        np.savetxt(f"{out}/tess_{s}.csv", np.c_[t, flux, bk], delimiter=",", header="btjd,flux,bkg", comments="")
        mag = -2.5 * np.log10(flux / np.median(flux))
        span = t.max() - t.min()
        fmin, fmax = 2 / span, 24.0; nf = int((fmax - fmin) * span * 10)
        p = nifty_ls.lombscargle(t, mag, np.full_like(mag, 1e-3), fmin=fmin, fmax=fmax, Nf=nf).power
        fr = fmin + np.arange(nf) * (fmax - fmin) / nf; i = np.argmax(p)
        # same for background, to flag scattered-light periods
        pb = nifty_ls.lombscargle(t, bk, np.ones_like(bk), fmin=fmin, fmax=fmax, Nf=nf).power
        print(f"sector {s}: n={len(t)} span={span:.1f}d P={1/fr[i]:.5f}d power={p[i]:.3f} "
              f"rms={np.std(mag)*1e3:.1f}mmag p2p_amp={np.ptp(np.percentile(mag,[2,98]))*1e3:.1f}mmag bkg_power_at_P={pb[i]:.3f}")
    except Exception as e:
        print(f"sector {s}: ERROR {e!r}"[:200])
