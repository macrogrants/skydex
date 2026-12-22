"""Optional online refresh. Run in a separate working directory. The default analysis needs no downloads."""

import requests, zipfile, io, gzip
from compact import compact, sectors
from pathlib import Path
import numpy as np

sid = "5418810982964885632"


def get(name, url):
    p = Path(name)
    if not p.exists():
        r = requests.get(url, timeout=180)
        r.raise_for_status()
        p.write_bytes(r.content)
    return p


def gaia():
    for k in (
        "SPECTRUM_RVS",
        "PHOTOMETRY",
        "PARAMETERS_RVS_SINGLE",
        "all_source_rvs",
        "ap_xp",
    ):
        p = Path(k + ".csv")
        if p.exists():
            continue
        if k.isupper():
            r = requests.post(
                "https://gea.esac.esa.int/data-server/data",
                data=dict(
                    ID=sid,
                    RETRIEVAL_TYPE="EPOCH_" + k,
                    RELEASE="Gaia DR4",
                    DATA_STRUCTURE="DATAMODEL_GAIA",
                    FORMAT="csv",
                    USE_ZIP_ALWAYS="true",
                ),
                timeout=300,
            )
            r.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                p.write_bytes(z.read(z.namelist()[0]))
        else:
            r = requests.post(
                "https://gea.esac.esa.int/tap-server/tap/sync",
                data=dict(
                    REQUEST="doQuery",
                    LANG="ADQL",
                    FORMAT="csv",
                    QUERY=f"select * from gaiadr4.{k} where source_id={sid}",
                ),
                timeout=120,
            )
            r.raise_for_status()
            p.write_bytes(r.content)


def bosz():
    # Equivalent to Albireo's BOSZ normalization and iterative air to vacuum conversion.
    base = "https://archive.stsci.edu/hlsps/bosz/bosz2024/"
    name = "bosz2024_wave_r20000.txt"
    w = np.loadtxt(get(name, base + "wavelength_grids/" + name))
    keep = (w > 8420) & (w < 8740)
    air = w[keep]
    x = air.copy()
    for _ in range(3):
        s = (1e4 / x) ** 2
        x = air * (1 + 1e-8 * (8342.13 + 2406030 / (130 - s) + 15997 / (38.9 - s)))
    for t, g in [
        (4000, 2.0),
        (4500, 2.0),
        (5000, 2.0),
        (5500, 2.5),
        (6500, 3.0),
        (16000, 4.0),
    ]:
        model = "ms" if t < 10000 else "ap"
        name = f"bosz2024_{model}_t{t}_g+{g:.1f}_m+0.00_a+0.00_c+0.00_v2_r20000_resam.txt.gz"
        path = get(name, base + "r20000/m+0.00/" + name)
        with gzip.open(path, "rt") as f:
            a, b = np.loadtxt(f)[keep].T
        np.savetxt(str(t) + ".csv", np.c_[x / 10, a / b], delimiter=",")


def tess():
    tic = f"{45918514:016d}"
    for s in sectors:
        url = (
            f"https://archive.stsci.edu/hlsps/qlp/s{s:04d}/"
            + "/".join(tic[i : i + 4] for i in range(0, 16, 4))
            + f"/hlsp_qlp_tess_ffi_s{s:04d}-{tic}_tess_v01_llc.fits"
        )
        get(f"q{s}.fits", url)


if __name__ == "__main__":
    gaia()
    bosz()
    tess()
    compact(Path("."))
