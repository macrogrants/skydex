"""Optional public archive rebuild. Run in a scratch folder containing copies of these scripts.
Requires requests and astropy in addition to the offline requirements. Files are cached locally.
"""

from pathlib import Path
import csv, io, zipfile, gzip
import requests
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.time import Time
from scipy.ndimage import gaussian_filter1d

sid = 1328877935244212608


def get(path, url):
    p = Path(path)
    if not p.exists():
        r = requests.get(url, timeout=200)
        r.raise_for_status()
        p.write_bytes(r.content)
    return p


def gaia():
    for k in [
        "ASTROMETRY",
        "SPECTRUM_RVS",
        "PARAMETERS_RVS_SINGLE",
        "nss_two_body_orbit",
        "gaia_source",
        "nss_masses",
    ]:
        p = Path(k + ".csv")
        if p.exists():
            continue
        if k.isupper():
            r = requests.post(
                "https://gea.esac.esa.int/data-server/data",
                data=dict(
                    ID=str(sid),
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
            q = f"select * from gaiadr4.{k} where source_id={sid}"
            r = requests.post(
                "https://gea.esac.esa.int/tap-server/tap/sync",
                data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
                timeout=180,
            )
            r.raise_for_status()
            p.write_bytes(r.content)

    def arr(s):
        return np.fromstring(s.strip("()"), sep=",")

    keep = []
    with open("SPECTRUM_RVS.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["is_contaminated"] == "false":
                keep.append(
                    np.r_[
                        float(r["obs_time_rv"]),
                        np.nanmedian(arr(r["flux_error"])),
                        arr(r["flux"]),
                    ]
                )
    np.savetxt(
        "rvs_flux.csv",
        keep,
        delimiter=",",
        fmt=["%.10f", "%.8g"] + ["%.6g"] * 961,
        header="TCB day,median flux error,961 normalized fluxes at 846:0.025:870 nm",
    )


def spectra():
    for obs in [344116200, 566816214]:
        file = get(
            str(obs) + ".fits.gz",
            f"https://www.lamost.org/dr11/v2.0/spectrum/fits/{obs}",
        )
        with fits.open(file) as hd:
            d = hd[1].data[0]
            h = hd[0].header
            assert h["VACUUM"] and h["HELIO"]
            x = np.array([d[k] for k in ["WAVELENGTH", "FLUX", "IVAR"]]).T
            np.savetxt(
                str(obs) + ".csv",
                x,
                delimiter=",",
                fmt="%.9g",
                header=f"{Time(h['DATE-OBS']).mjd} MJD UTC, heliocentric vacuum Angstrom, flux, inverse variance",
            )


def templates():
    # NumPy equivalent of Albireo BOSZ 2024 normalization and iterative Edlen air-to-vacuum conversion
    base = "https://archive.stsci.edu/hlsps/bosz/bosz2024/"
    name = "bosz2024_wave_r20000.txt"
    w = np.loadtxt(get(name, base + "wavelength_grids/" + name))
    keep = (w > 4000) & (w < 9100)
    air = w[keep]
    x = air.copy()
    for _ in range(3):
        s = (1e4 / x) ** 2
        x = air * (1 + 1e-8 * (8342.13 + 2406030 / (130 - s) + 15997 / (38.9 - s)))
    lrs = [x[::5]]
    rv = [x / 10]
    for t, m in [
        (4250, 0.0),
        (4250, -0.75),
        (4000, -1.0),
        (4000, -0.75),
        (4500, -0.5),
        (4750, -0.5),
    ]:
        name = f"bosz2024_mp_t{t}_g+4.5_m{m:+.2f}_a+0.00_c+0.00_v2_r20000_resam.txt.gz"
        path = get(name, base + f"r20000/m{m:+.2f}/" + name)
        with gzip.open(path, "rt") as f:
            a, b = np.loadtxt(f)[keep].T
        for R, store in [(1800, lrs), (11500, rv)]:
            f = gaussian_filter1d(
                a / b,
                np.sqrt(R**-2 - 20000.0**-2)
                / (2.35482 * np.median(np.diff(np.log(x)))),
            )
            if R == 1800:
                store.append(f[::5])
            elif (t, m) in [(4250, 0.0), (4000, -1.0)]:
                store.append(f)
    np.savetxt(
        "lowres.csv",
        np.array(lrs).T,
        fmt=["%.6f"] + ["%.5f"] * 6,
        delimiter=",",
        header="vacuum Angstrom,BOSZ R1800 4250/0,4250/-0.75,4000/-1,4000/-0.75,4500/-0.5,4750/-0.5",
    )
    np.savetxt(
        "highres.csv",
        np.array(rv).T[(x > 8430) & (x < 8730)],
        fmt="%.10f",
        delimiter=",",
        header="vacuum nm,BOSZ R11500 4250/0,4000/-1",
    )


def photometry():
    z = []
    for b in "gri":
        u = (
            "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+243.92239+34.157904+0.00055&BAD_CATFLAGS_MASK=32768&FORMAT=CSV&BANDNAME="
            + b
        )
        z.append(pd.read_csv(get("ztf" + b + ".csv", u)))
    a = pd.concat(z)
    a["d"] = a.mag - a.groupby("oid").mag.transform("median")
    a = a[a.catflags == 0].drop_duplicates(["expid", "filtercode"])
    a[["mjd", "d", "magerr", "filtercode", "airmass"]].to_csv(
        "phot.csv", index=False, float_format="%.10g"
    )
    p = get(
        "mam.txt",
        "https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt",
    )
    data = []
    for line in p.read_text(encoding="latin1").splitlines():
        cols = line.split()
        if (
            len(cols) < 32
            or not cols[0].startswith(("F", "G", "K", "M"))
            or not cols[0].endswith("V")
        ):
            continue
        try:
            data.append([float(cols[j]) for j in [30, 13, 22, 11]])
        except ValueError:
            pass
    np.savetxt(
        "sequence.csv",
        sorted(data),
        fmt="%.6g",
        delimiter=",",
        header="Pecaut & Mamajek 2022.04.16 dwarf sequence subset: mass,M_G,M_Ks,BP-RP",
    )


if __name__ == "__main__":
    gaia()
    spectra()
    templates()
    photometry()
