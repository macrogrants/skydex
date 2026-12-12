"""Make a 120-arcsec north-up east-left display from the first H-alpha image."""

import sys

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

RADEC = [51.96762754, 56.23844067]
from PIL import Image
from scipy.ndimage import map_coordinates


def render(source, output):
    display = WCS(naxis=2)
    display.wcs.crpix = [256.5, 256.5]
    display.wcs.crval = RADEC
    display.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    display.wcs.cdelt = [-120 / 512 / 3600] * 2
    Y, X = np.indices((512, 512))
    sky = display.all_pix2world(X, Y, 0)
    with fits.open(source) as f:
        x, y = WCS(f[1].header).all_world2pix(*sky, 0)
        a = map_coordinates(
            f[1].data.astype(float), [y, x], order=1, mode="constant", cval=np.nan
        )
    if not np.all(np.isfinite(a)):
        raise ValueError("Incomplete coverage")
    bg = np.median(a)
    noise = 1.4826 * np.median(abs(a - bg))
    c = np.arcsinh((a - bg) / (4 * noise))
    pixels = np.clip(28 + 226 * c / np.arcsinh((a.max() - bg) / (4 * noise)), 0, 255)
    Image.fromarray(pixels.astype("uint8")).convert("RGB").save(
        output, quality=82, method=6
    )


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
