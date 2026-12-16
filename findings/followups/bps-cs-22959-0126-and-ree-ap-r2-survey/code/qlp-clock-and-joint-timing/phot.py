import zipfile, io, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.interpolate import CubicSpline
from scipy.ndimage import median_filter

ra, dec = 284.705745, -64.762096
a, b = np.radians([ra, dec])
n = np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])
import sys

mean = "--mean" in sys.argv
out = []
for j, s in enumerate([66, 67, 93, 94, 101, 103, 104]):
    with zipfile.ZipFile(str(s) + ".zip") as z:
        h = fits.open(io.BytesIO(z.read(z.namelist()[0])))
    d = h[1].data
    x, y = WCS(h[2].header).all_world2pix(ra, dec, 0)
    d = d[(d["QUALITY"] == 0) & np.isfinite(d["TIME"])]
    raw = d["TIME"]
    t = raw - d["TIMECORR"].astype(float)
    i = min(j // 2, 2)
    rows = (
        open(f"eph{i}.txt")
        .read()
        .split("$$SOE")[1]
        .split("$$EOE")[0]
        .strip()
        .splitlines()
    )
    u = np.array([[r.split(",")[k] for k in [0, 2, 3, 4]] for r in rows], float)
    assert t.min() > u[0, 0] - 2457000 and t.max() < u[-1, 0] - 2457000
    bt = t + CubicSpline(u[:, 0] - 2457000, u[:, 1:] @ n)(t) / 299792.458 / 86400
    r = np.hypot(*[q - v for q, v in zip(np.indices((7, 7)), [y, x])])
    f = d["FLUX"].astype(float)
    print(s, len(t), np.percentile((bt - raw) * 86400, [0, 50, 100]))
    cols = [bt, raw, t, np.full(len(t), j)]
    sky = np.nanmedian(f[:, r > 2.7], axis=1)
    if mean:
        med = np.nanmedian(f, axis=0)
        sky = np.nanmean(f[:, (r > 2.5) & (med < np.nanpercentile(med, 50))], axis=1)
    for w in [np.exp(-r * r / 1.6) * (r < 2.1), r < 1.55, r < 1, r < 2.1]:
        flux = np.nansum(f * w, axis=(1, 2)) - sky * w.sum()
        z = flux - median_filter(flux, 81)
        noise = median_filter(abs(z), 301) * 1.4826
        cols.extend([z, noise])
    out.append(np.array(cols).T)
np.save("mean" if mean else "phot", np.vstack(out))
