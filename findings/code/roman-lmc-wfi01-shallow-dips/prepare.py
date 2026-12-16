import csv
from pathlib import Path

import asdf
import numpy as np
import pyarrow.parquet as pq
from astropy.io import fits
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

root = Path("../roman_lmc_car1661_wfi01_l2")
with open("epochs.csv") as stream:
    manifest = list(csv.DictReader(stream))
names = [m["name"] for m in manifest]
assert len(names) == len(set(names)) == 579
assert all((root / m["name"]).is_file() for m in manifest)
cat = Path(names[0].replace("cal.asdf", "cat.parquet"))
table = pq.read_table(cat)


def col(k):
    return table[k].to_numpy()


xy = np.array([col("x_psf"), col("y_psf")], float).T
cent = np.array([col("x_centroid_win"), col("y_centroid_win")], float).T
use = ~np.isfinite(xy).all(1) | (np.linalg.norm(xy - cent, axis=1) > 1)
xy[use] = cent[use]
dist, inds = cKDTree(xy).query(xy, k=2)
flux = col("psf_flux")
align = np.flatnonzero(
    (dist[:, 1] > 6) & (flux > 50000) & (flux < 380000) & (col("psf_flags") == 0) & ~use
)
print(cat, len(table), use.sum(), len(align), np.nanpercentile(dist[:, 1], [1, 10, 50]))
with asdf.open(root / names[0], ignore_unrecognized_tag=True) as f:
    w = f["roman"]["meta"]["wcs"]
    ra, dec = w(*xy.T)
    grid = np.mgrid[20:4070:13j, 20:4070:13j].reshape(2, -1)
    np.savez("ref.npz", grid=grid, world=w(*grid), align=align, names=names)
np.savez(
    "stars.npz",
    x=xy[:, 0],
    y=xy[:, 1],
    label=col("label"),
    ra=ra,
    dec=dec,
    centroid_fallback=use,
    nn_distance=dist[:, 1],
    nn_label=col("label")[inds[:, 1]],
    catalog_psf_flux=flux,
    psf_flags=col("psf_flags"),
    is_extended=col("is_extended"),
)
psf, header = fits.getdata("STDPSF_RST_B146_WFI01_5x5_101x101.fits", header=True)
assert psf.shape == (25, 101, 101) and header["IPSFX02"] == header["JPSFY02"] == 1022
# Cubic ePSF tabulated on a dense grid of pixel phases. Four native samples per pixel.
g = np.mgrid[-4:4:257j, -4:4:257j] * 4 + 50
np.save("lut.npy", np.stack([map_coordinates(p, g, order=3) for p in psf]))
