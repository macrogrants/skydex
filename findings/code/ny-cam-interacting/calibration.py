import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests
from astropy.io import fits
from scipy.ndimage import map_coordinates

url = "https://irsa.ipac.caltech.edu/ibe/data/spherex/dr1/spectral_wcs/cal-swcs-v5-2026-191/{0}/spectral_wcs_D{0}_spx_cal-swcs-v5-2026-191.fits"


def fetch(d):
    p = Path(f"cal{d}.fits")
    if not p.exists():
        r = requests.get(url.format(d), timeout=120)
        r.raise_for_status()
        assert r.content.startswith(b"SIMPLE")
        p.write_bytes(r.content)
    print(d, hashlib.sha256(p.read_bytes()).hexdigest())
    with fits.open(p) as f:
        f.info()
        print(f["CWAVE"].data[1200, 500], f["CBAND"].data[1200, 500])


def values(d, x, y):
    with fits.open(f"cal{d}.fits") as f:
        return np.array(
            [
                map_coordinates(
                    f[k].data.astype(float),
                    [y, x],
                    order=1,
                    mode="constant",
                    cval=np.nan,
                )
                for k in ("CWAVE", "CBAND")
            ]
        )


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch, [5, 6]))
