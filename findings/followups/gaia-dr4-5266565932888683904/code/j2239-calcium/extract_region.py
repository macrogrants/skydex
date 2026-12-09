"""Write the Ca II H and K region (3880-4020 A, vacuum) of the public SDSS-V BOSS spectra to a CSV, normalised
to a straight-line continuum fitted outside the lines. Usage: python extract_region.py OUT.csv SPEC.fits [...]"""
import sys, csv
import numpy as np
from astropy.io import fits

SIDE = ((3895, 3922), (3948, 3958), (3985, 4010))
rows = []
for path in sys.argv[2:]:
    with fits.open(path) as h:
        t = h[1].data
        mjd = int(h[2].data["MJD"][0])
        lam = 10 ** np.asarray(t["LOGLAM"], float)
        f, iv = np.asarray(t["FLUX"], float), np.asarray(t["IVAR"], float)
        iv = np.where(np.asarray(t["AND_MASK"]) == 0, iv, 0.0)
    side = np.zeros(lam.size, bool)
    for a, b in SIDE:
        side |= (lam > a) & (lam < b)
    side &= iv > 0
    cont = np.polyval(np.polyfit(lam[side], f[side], 1, w=np.sqrt(iv[side])), lam)
    m = (lam > 3880) & (lam < 4020) & (iv > 0)
    for l, x, e in zip(lam[m], f[m] / cont[m], 1 / np.sqrt(iv[m]) / cont[m]):
        rows.append((mjd, round(float(l), 2), round(float(x), 3), round(float(e), 3)))
with open(sys.argv[1], "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["mjd", "vacuum_wavelength_A", "flux_over_continuum", "error"])
    w.writerows(rows)
print(len(rows), "rows")
