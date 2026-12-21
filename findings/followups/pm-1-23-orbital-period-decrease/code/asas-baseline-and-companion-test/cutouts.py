"""Download 13 pixel square cutouts from MAST."""

from pathlib import Path
from time import sleep

from astropy.coordinates import SkyCoord
from astroquery.mast import Tesscut

pos = SkyCoord(103.555981, -10.760630, unit="deg")
for sec in [6, 7, 33, 87, 110]:
    fn = Path(f"pm_s{sec}.fits")
    if fn.exists():
        continue
    for i in range(3):
        try:
            x = Tesscut.get_cutouts(coordinates=pos, size=13, sector=sec)
            x[0].writeto(fn, overwrite=True)
            print(sec, len(x[0][1].data), flush=True)
            break
        except Exception:
            if i == 2:
                raise
            sleep(2**i)
