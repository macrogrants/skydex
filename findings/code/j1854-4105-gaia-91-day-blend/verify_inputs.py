"""Optional independent reduction of local public archive files (see README)."""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from astropy.utils import iers
from scipy.ndimage import gaussian_filter1d
from search import visits
from analyze import HERE

iers.conf.auto_download = False


def verify(d, name, key):
    expected = pd.read_csv(HERE / (name + ".csv"))
    d = d[expected.columns].sort_values(key).reset_index(drop=True)
    pd.testing.assert_frame_equal(
        d,
        expected.sort_values(key).reset_index(drop=True),
        rtol=1e-11,
        atol=1e-7,
        check_dtype=False,
    )
    print(name, len(d), "rows verified")


def gaia(root):
    src = "2103701133642569728"
    raw = root / "epoch.csv"
    data = []
    for subset in ["train", "test"]:
        data.append(visits(raw, src, subset).assign(test=subset == "test"))
    d = pd.concat(data, ignore_index=True)
    d["transit_id"] = d.transit_id.astype("int64")
    print(len(pd.read_csv(raw)), "input transits")
    verify(d, "transits", ["transit_id"])
    g = pd.read_csv(root / "environment.csv")
    assert (g.parent_source_id == int(src)).all() and (g.ref_epoch == 2017.5).all()
    verify(g, "components", ["source_id"])
    return g.sort_values("phot_g_mean_mag").iloc[0]


def ps1(root, p):
    d = pd.read_csv(root / "ps1.csv")
    assert d.detectID.is_unique and (d.objID == 157302836876805683).all()
    d["night"] = np.floor(d.obsTime).astype(int)
    d["band"] = d.filterID.map(dict(enumerate("grizy", 1)))
    a, b = np.radians([p.ra, p.dec])
    t = d.obsTime.to_numpy()
    x, y, z = get_body_barycentric(
        "earth", Time(t, format="mjd", scale="utc")
    ).xyz.to_value("AU")
    pl = np.c_[
        x * np.sin(a) - y * np.cos(a),
        (x * np.cos(a) + y * np.sin(a)) * np.sin(b) - z * np.cos(b),
    ]
    xy = np.c_[(d.ra - p.ra) * np.cos(b), d.dec - p.dec] * 3.6e6
    xy -= np.outer((t - 57936.375) / 365.25, [p.pmra, p.pmdec]) + pl * p.parallax
    d[["east", "north"]] = xy
    lat = np.radians(20.708)
    ha = np.radians(
        (280.46061837 + 360.98564736629 * (t - 51544.5) - 156.257 - p.ra) % 360
    )
    cz = np.sin(b) * np.sin(lat) + np.cos(b) * np.cos(lat) * np.cos(ha)
    d["hE"] = np.cos(lat) * np.sin(ha) / cz
    d["hN"] = (np.cos(b) * np.sin(lat) - np.sin(b) * np.cos(lat) * np.cos(ha)) / cz
    width = np.sqrt(d.psfMajorFWHM * d.psfMinorFWHM)
    d["good"] = (
        (d.psfFluxErr > 0)
        & (d.psfFlux / d.psfFluxErr > 20)
        & (width > 0.5)
        & (width < 2.5)
        & (d.raErr > 0)
        & (d.raErr < 0.05)
        & (d.decErr > 0)
        & (d.decErr < 0.05)
        & (np.linalg.norm(xy, axis=1) < 450)
        & (cz > 0.4)
    )
    verify(d, "colour", ["detectID"])


def lamost(root):
    data, hdr = fits.getdata(root / "lamost.fits", header=True)
    assert hdr["OBSID"] == 576414148 and hdr["VACUUM"] and hdr["HELIO"]
    print(hdr["SUBCLASS"], [hdr["SNR" + i] for i in "GRIZ"])
    f, iv, x, a, b = data.astype(float)
    ok = (iv > 0) & (a == 0) & (b == 0) & np.isfinite(f + iv)
    for l, r in [
        (6290, 6312),
        (6356, 6376),
        (7240, 7270),
        (7320, 7345),
        (7910, 7928),
        (7984, 8008),
        (8388, 8410),
        (8455, 8477),
        (8500, 8517),
        (8653, 8677),
    ]:
        ok &= ~((x >= l) & (x < r))
    rows = []
    for j, label in zip([10, 11, 12, 13, 14, 20], ["K", "M1", "M3", "M5", "M8", "WD"]):
        s, h = fits.getdata(root / f"spDR2-{j:03}.fit", header=True)
        assert h["VACUUM"]
        wave = 10 ** (h["COEFF0"] + h["COEFF1"] * np.arange(s.shape[1])) / (1 + h["Z"])
        model = np.interp(x, wave, gaussian_filter1d(s[0].astype(float), 0.85))
        for lo, hi in [
            (6100, 6510),
            (6600, 6850),
            (6950, 7170),
            (7360, 7580),
            (7730, 8080),
            (8360, 8770),
        ]:
            use = ok & (x >= lo) & (x < hi)
            w = iv[use] ** 0.5
            u = (2 * x[use] - lo - hi) / (hi - lo)
            basis = np.c_[np.ones(len(w)), u, u**2] * w[:, None]
            Y = np.c_[f[use], model[use]] * w[:, None]
            resid, template = (Y - basis @ np.linalg.lstsq(basis, Y, rcond=None)[0]).T
            signed = (resid @ template) / np.linalg.norm(template)
            rows.append([lo, hi, len(w), label, signed])
    verify(
        pd.DataFrame(rows, columns=["lo", "hi", "n", "template", "signed"]),
        "spectrum",
        ["lo", "template"],
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    p = gaia(root)
    ps1(root, p)
    lamost(root)
