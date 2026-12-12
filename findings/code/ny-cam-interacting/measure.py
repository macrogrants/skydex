"""Enclosed flux densities for D5 and D6. Apply the full spectral calibration separately."""

import numpy as np
from astropy import log
from astropy.io import fits
from astropy.wcs import WCS

log.setLevel("ERROR")

objects = [
    ("target", 51.96762754, 56.23844067),
    ("a", 52.3448693, 55.9051541),
    ("b", 52.6542752, 56.078624),
]
H = 4.05226


def measure(path, ra, dec):
    with fits.open(path) as f:
        h = f["IMAGE"].header
        w = WCS(h, f)
        x, y = w.all_world2pix([[ra, dec]], 0)[0]
        # The spectral table uses actual detector pixels, without reapplying sky SIP.
        lam, width = WCS(h, f, key="W").wcs_pix2world([[x, y]], 0)[0]
        xc, yc = x + 1 - h["CRPIX1A"], y + 1 - h["CRPIX2A"]
        image = f["IMAGE"].data.astype(float)
        flags = f["FLAGS"].data.astype(int) & ~((1 << 21) | (1 << 12))
        Y, X = np.indices(image.shape)
        r = np.hypot(X - x, Y - y)
        box = np.maximum(abs(X - round(x)), abs(Y - round(y)))
        good = (flags == 0) & np.isfinite(image)
        bg = good & (r >= 6) & (r <= 11)
        sky = np.median(image[bg]) if bg.sum() > 20 else np.nan
        # Estimate local solid angle from finite differences of the astrometric WCS.
        p = w.all_pix2world([[x - 0.5, y], [x + 0.5, y], [x, y - 0.5], [x, y + 0.5]], 0)
        area = (
            abs(np.linalg.det(np.deg2rad([p[1] - p[0], p[3] - p[2]])))
            * np.cos(np.deg2rad(dec))
            * 1e9
        )

        def sm(k):
            use = box <= k
            if (good & use).sum() != (2 * k + 1) ** 2:
                return np.nan
            return ((image[use] - sky) * area).sum()

        # Formal uncertainty only. Treat sky pixels as Gaussian and independent.
        variance = f["VARIANCE"].data.astype(float)

        def error(k):
            if not np.isfinite(sm(k)):
                return np.nan
            use = box <= k
            skyvar = np.pi / 2 * np.median(variance[bg]) / bg.sum()
            return area * np.sqrt(variance[use].sum() + use.sum() ** 2 * skyvar)

        return [
            h["MJD-OBS"],
            lam,
            width,
            xc,
            yc,
            sky,
            sm(1),
            sm(2),
            sm(3),
            sm(4),
            int(np.bitwise_or.reduce(flags[box <= 1], initial=0)),
            error(1),
            error(2),
        ]
