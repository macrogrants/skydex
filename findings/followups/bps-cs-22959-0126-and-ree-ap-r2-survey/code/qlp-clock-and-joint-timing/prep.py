from astropy.io import fits
from scipy.ndimage import median_filter
from fit import *

out = []
for j, s in enumerate([66, 67, 93, 94, 101, 103, 104]):
    d = fits.getdata("q%d.fits" % s)
    d = d[d["QUALITY"] == 0]
    t = d["TIME"]
    a = np.load("phot.npy")
    r = a[a[:, 3] == j, 0]
    i = np.searchsorted(r, t).clip(1, len(r) - 1)
    print(
        s,
        len(t),
        np.percentile(
            np.minimum(abs(t - r[i]), abs(t - r[i - 1])) * 86400, [1, 50, 99]
        ),
    )
    cols = [t, t, t, t * 0 + j]
    for k in ["DET_FLUX", "SAP_FLUX", "DET_FLUX_SML", "DET_FLUX_LAG"]:
        y = d[k].astype(float)
        z = y - median_filter(y, 81)
        e = median_filter(abs(z), 301) * 1.4826
        cols.extend([z, e])
    out.append(np.array(cols).T)
np.save("qlp", np.vstack(out))
