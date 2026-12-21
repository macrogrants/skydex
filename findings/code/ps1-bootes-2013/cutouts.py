"""Render the four 16-arcsec display fields directly from PS1 DR2 numerical warps.
Usage: python3 cutouts.py DIRECTORY [--fetch]
Dependencies: numpy, scipy, astropy, Pillow (WebP support).
--fetch reads only the four public MAST FITS cutouts identified in images.csv.
Outputs go to DIRECTORY. No overlay or synthetic signal is added to any field.
"""
import argparse
import csv
from pathlib import Path
import urllib.request
import warnings
from io import BytesIO
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from astropy.time import Time
from scipy.ndimage import map_coordinates
from PIL import Image

CENTER = (219.180287, 30.426240)
WIDTH = 16.0
SIDE = 512

def render(path, row):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        arr, h = fits.getdata(path, header=True)
        native = WCS(h).celestial
    assert h['FPA.FILTER'][0] == row['band'] == 'i'
    assert h['EXPTIME'] == 45 and h["TIMESYS"].strip().upper() == "TAI"
    t = Time(h['MJD-OBS'] + 22.5 / 86400, format='mjd', scale='tai').utc
    assert abs(t.mjd - float(row["mjd_utc"])) * 86400 < 0.1
    # The output tangent plane increases north upward and east to the left.
    out = WCS(naxis=2)
    out.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    out.wcs.crval = CENTER
    out.wcs.crpix = [(SIDE+1)/2, (SIDE+1)/2]
    out.wcs.cdelt = [-WIDTH/(3600*SIDE),-WIDTH/(3600*SIDE)]
    yy, xx = np.indices((SIDE, SIDE))
    x, y = native.all_world2pix(*out.all_pix2world(xx, yy, 0), 0)
    # Same calibration and linear display interval for every exposure.
    # Each scale is detector units per nanomaggy from the stellar calibration.
    cx, cy = native.all_world2pix(*CENTER, 0)
    iy, ix = np.indices(arr.shape)
    r = np.hypot(ix-cx, iy-cy)
    sky = np.nanmedian(arr[(r > 36) & (r < 60)])
    values = map_coordinates((arr.astype(float)-sky)/float(row["counts_per_nmgy"]),
                             [y,x],order=1,mode="constant",cval=np.nan)
    if not np.isfinite(values).all():
        raise ValueError("Missing pixel in displayed footprint")
    # Upsampled display only. Native pixel pitch is 0.25 arcsec.
    raster = np.rint(255 * np.clip((values+0.065)/0.535, 0, 1)).astype('uint8')
    result = BytesIO()
    Image.fromarray(raster).save(result,format='WEBP',quality=89,method=6)
    return result.getvalue()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    with Path(__file__).with_name("images.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if not row["display_file"]:
                continue
            name = row["warp"]
            if Path(name).name != name:
                raise ValueError(name)
            dest = args.directory / name
            if not dest.exists() and args.fetch:
                url = row["fits_url"]
                if not url.startswith("https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?"):
                    raise ValueError(url)
                with urllib.request.urlopen(url, timeout=60) as h:
                    raw = h.read()
                if not raw.startswith(b"SIMPLE"):
                    raise ValueError("No FITS data returned for " + name)
                dest.write_bytes(raw)
            if not dest.is_file():
                raise FileNotFoundError(str(dest) + " is missing. Supply the FITS file or use --fetch.")
            target = args.directory / Path(row["display_file"]).name
            data = render(dest,row)
            target.write_bytes(data)
            print(name, target.name, len(data))

if __name__ == "__main__":
    main()
