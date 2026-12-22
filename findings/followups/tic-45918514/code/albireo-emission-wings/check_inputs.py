"""Optional input check. Run in a scratch folder with astropy installed.
Use a cached Gaia SPECTRUM_RVS.csv and cached BOSZ files if present.
The main run.py needs neither network access nor this step.
"""

import io
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen, urlretrieve
from zipfile import ZipFile
import numpy as np
import pandas as pd
from astropy.time import Time
from albireo.library import _bosz_url, _BOSZ_FIXED, _read_bosz_shard
from albireo.grids import air_to_vacuum

src = Path(__file__).resolve().parent
sid = "5418810982964885632"


def archive():
    raw = Path("SPECTRUM_RVS.csv")
    if not raw.exists():
        payload = urlencode(
            dict(
                ID=sid,
                RETRIEVAL_TYPE="EPOCH_SPECTRUM_RVS",
                RELEASE="Gaia DR4",
                DATA_STRUCTURE="DATAMODEL_GAIA",
                FORMAT="csv",
                USE_ZIP_ALWAYS="true",
            )
        ).encode()
        with (
            urlopen(
                "https://gea.esac.esa.int/data-server/data", data=payload, timeout=300
            ) as r,
            ZipFile(io.BytesIO(r.read())) as z,
        ):
            raw.write_bytes(z.read(z.namelist()[0]))
    a = pd.read_csv(raw).sort_values("obs_time_rv")
    assert (
        len(a) == 64
        and (a.source_id.astype(str) == sid).all()
        and not a.is_contaminated.any()
    )
    t = (
        Time(a.obs_time_rv.to_numpy() + 2455197.5, format="jd", scale="tcb").tdb.jd
        - 2457000
    )

    def unpack(column):
        return np.array([np.fromstring(x.strip("()"), sep=",") for x in column])

    y, e = unpack(a.flux) - 1, unpack(a.flux_error)
    valid = np.isfinite(y + e) & (e > 0) & (e < 0.3)
    flux = np.where(valid, np.rint(y * 1e6), -9999999)
    cached = np.loadtxt(src / "rvs.csv", delimiter=",")
    np.testing.assert_allclose(t, cached[:, 0], atol=1e-8, rtol=0)
    np.testing.assert_allclose(np.nanmedian(e, axis=1), cached[:, 2], atol=1e-10)
    np.testing.assert_array_equal(flux, cached[:, 3:])
    prior = src.parent / "cool-star-orbit-and-emission-blending" / "rv.csv"
    if prior.exists():
        np.testing.assert_allclose(
            cached[:, :2], np.loadtxt(prior, delimiter=",")[:, :2], atol=1.0e-7, rtol=0
        )
    print("Gaia input check passed")


def fetch(url):
    p = Path(url.split("/")[-1])
    if not p.exists():
        urlretrieve(url, p)
    return p


def bosz():
    w = np.loadtxt(
        fetch(
            "https://archive.stsci.edu/hlsps/bosz/bosz2024/wavelength_grids/bosz2024_wave_r20000.txt"
        )
    )
    use = (w > 8420) & (w < 8740)
    for temp in [4000, 4500, 5000, 10000, 16000]:
        url = _bosz_url(temp, 2.0 if temp < 10000 else 4.0, 0.0, **_BOSZ_FIXED)
        f, _ = _read_bosz_shard(fetch(url), use)
        np.testing.assert_allclose(
            np.c_[np.asarray(air_to_vacuum(w[use])) / 10, f],
            np.loadtxt(src / f"{temp}.csv", delimiter=","),
            atol=1.0e-8,
        )
    print("BOSZ input check passed")


if __name__ == "__main__":
    archive()
    bosz()
