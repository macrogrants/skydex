"""Test the published eclipse clock using public TESS images and two TIC positions."""

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.wcs import WCS
from astroquery.mast import Tesscut

# TIC v8.2 J2000 positions in degrees, in the order 233210692 and 233210695.
stars = SkyCoord([266.8068667297, 266.85493925613], [67.59212424322, 67.59585750261], unit="deg")
period, epoch = 8.092938, 1713.58796  # days, BTJD


def check(sector):
    images = Tesscut.get_cutouts(coordinates=stars[0], size=15, sector=sector)
    if len(images) != 1:
        raise ValueError(f"Expected one cutout for sector {sector}")
    with images[0] as hdus:
        rows = hdus[1].data
        sky = WCS(hdus[2].header)
        good = (rows["QUALITY"] == 0) & np.isfinite(rows["TIME"])
        t = rows["TIME"][good]
        pixels = rows["FLUX"][good].astype(float)
    if not len(t):
        raise ValueError("No unflagged data")
    # Remove uniform background changes using the border of each frame.
    y, x = np.indices(pixels.shape[1:])
    edge = (abs(x - 7) == 7) | (abs(y - 7) == 7)
    pixels -= np.nanmedian(pixels[:, edge], axis=1)[:, None, None]
    sx, sy = sky.world_to_pixel(stars)
    aperture = np.hypot(x - sx[0], y - sy[0]) <= 1.5
    for phase in (0, 0.25, 0.5, 0.75):
        hours = 24 * abs((t - epoch - period * phase + period / 2) % period - period / 2)
        inside = hours < 2
        outside = (hours > 5) & (hours < 9)
        if min(inside.sum(), outside.sum()) < 10:
            raise ValueError(f"Insufficient sampling in sector {sector} at {phase}")
        reference = np.nanmedian(pixels[outside], axis=0)
        difference = reference - np.nanmedian(pixels[inside], axis=0)
        depth = difference[aperture].sum() / reference[aperture].sum()
        if not np.isfinite(depth):
            raise ValueError("Invalid aperture measurement")
        print(f"S{sector} phase {phase:.2f} loss {100 * depth:.2f}%  N={inside.sum()}")
        if phase in (0, 0.5):
            # Locate the largest flux decrease anywhere in the inner 13 x 13 pixels.
            j, i = np.unravel_index(np.nanargmax(np.where(edge, np.nan, difference)), x.shape)
            peak = sky.pixel_to_world(i, j)
            offsets = stars.separation(peak).arcsec
            print("  peak pixel distance to TIC 233210692 / 233210695 (arcsec)", offsets.round(1))


if __name__ == "__main__":
    for sector in (84, 85, 86):
        check(sector)
