"""Verify all 112 velocity estimates from public RVS spectra and PHOENIX templates."""

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d as gf
from astropy.io import fits
from pathlib import Path
import requests

C = 299792.458
base = "https://phoenix.astro.physik.uni-goettingen.de/data/HiResFITS/"


def download(name, url, params=None):
    if not Path(name).exists():
        r = requests.get(url, params=params, timeout=120)
        r.raise_for_status()
        Path(name).write_bytes(r.content)


grid = np.arange(-145, 51, 0.5)


def smooth(w, flux, ok, width):
    s = width / np.median(np.diff(w))
    norm = gf(np.where(ok, flux, 0.0), s) / np.maximum(1e-6, gf(ok.astype(float), s))
    return np.divide(flux, norm, out=np.ones_like(flux), where=ok & (norm > 0)) - 1


def match(w, Y, M, F, good, inst, windows):
    # LSF and approximate rotation jointly represented with Gaussian widths.
    selected = (M > w.min() - 140) & (M < w.max() + 140)
    x = M[selected]
    step = 2.5 if inst == "LRS" else 1.0
    m = np.exp(np.arange(np.log(x.min()), np.log(x.max()), step / C))
    z = np.interp(m, x, F[selected])
    r = {"RVS": 11500, "MRS": 7500, "LRS": 1800}[inst]
    R = np.hypot(C / (2.355 * r), 13)
    v = gf(z, R / step)
    width = 18 if inst == "LRS" else 4
    v = smooth(m, v, np.ones_like(v, dtype=bool), width)
    template = np.interp(w[None, :] / (1 + grid[:, None] / C), m, v)
    f = smooth(w, Y, good, width)
    for label, test in windows.items():
        keep = test & good
        if keep.sum() < 30:
            continue
        y = f[keep]
        x = template[:, keep]
        y = y - y.mean()
        x = x - x.mean(axis=1)[:, None]
        R = (x @ y) / np.linalg.norm(x, axis=1) / np.linalg.norm(y)
        n = R.argmax()
        yield label, grid[n], R[n]


def generate():
    download(
        "rvs.dat",
        "https://gea.esac.esa.int/data-server/data",
        dict(
            ID="448509553389134848",
            RELEASE="Gaia DR4",
            RETRIEVAL_TYPE="EPOCH_SPECTRUM_RVS",
            FORMAT="CSV",
            DATA_STRUCTURE="DATAMODEL_GAIA",
        ),
    )
    d = pd.read_csv("rvs.dat").sort_values("obs_time_rv")
    assert (d.source_id == 448509553389134848).all() and len(d) == 28
    w = np.linspace(8460.0, 8700.0, 961)
    mask = (w > 8465.5) & (w < 8693.8) & (abs(w - 8622) > 5)
    for l in [8500.36, 8544.44, 8664.52]:
        mask &= abs(w - l) > 10
    for i, row in enumerate(d.itertuples()):
        y = np.fromstring(row.flux[1:-1], sep=",")
        yield (
            "RVS",
            str(row.transit_id),
            row.obs_time_rv,
            w,
            y,
            np.isfinite(y),
            {"weak": mask},
        )


def verify():
    download("wave", base + "WAVE_PHOENIX-ACES-AGSS-COND-2011.fits")
    W = fits.getdata("wave")
    rows = []
    for name in ["4000-1.00", "4200-1.50", "ph", "4800-2.50"]:
        model = "4500-2.00" if name == "ph" else name
        download(
            name,
            base
            + "PHOENIX-ACES-AGSS-COND-2011/Z-0.0/lte0"
            + model
            + "-0.0.PHOENIX-ACES-AGSS-COND-2011-HiRes.fits",
        )
        F = fits.getdata(name).astype(float)
        for a, k, t, w, y, good, windows in generate():
            for _, v, r in match(w, y, W, F, good, a, windows):
                rows.append([name, int(k), t, v, r])
    ref = pd.read_csv("velocity.csv")
    pd.testing.assert_frame_equal(pd.DataFrame(rows, columns=ref.columns), ref)
    print("Verified", len(rows), "velocities")


if __name__ == "__main__":
    verify()
