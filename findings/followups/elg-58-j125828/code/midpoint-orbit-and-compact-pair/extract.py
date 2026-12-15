"""Read public DESI DR1 cframes. Set cache to a directory with local files to reuse."""

from pathlib import Path
import numpy as np, requests, io
from astropy.io import fits

root = Path(__file__).resolve().parent


def frame(night, exp, cam, cache):
    name = f"cframe-{cam}-{exp:08d}.fits.gz"
    url = f"https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/exposures/{night}/{exp:08d}/{name}"
    if cache is not None:
        return fits.open(Path(cache) / name)
    import gzip

    r = requests.get(url, timeout=240)
    r.raise_for_status()
    return fits.open(io.BytesIO(gzip.decompress(r.content)))


def main(cache=None):
    import zipfile, csv, json
    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation
    from astropy.utils import iers

    iers.conf.auto_download = False
    d = SkyCoord(194.617367, 24.043987, unit="deg")
    site = EarthLocation.from_geodetic(-111.6, 31.96, 2100)
    meta = []
    spec = []
    for night, exp, petal in [
        (20210507, 87599, 1),
        (20210510, 87936, 0),
        (20210511, 88034, 0),
        (20210512, 88146, 0),
        (20210529, 90227, 0),
    ]:
        with frame(night, exp, "z" + str(petal), cache) as h:
            m = h["FIBERMAP"].data
            i = np.flatnonzero(m["TARGETID"] == 39628351622613525)[0]
            x = h[0].header
            t = Time(
                x["MJD-OBS"] + x["EXPTIME"] / 172800,
                format="mjd",
                scale="utc",
                location=site,
            )
            meta.append(
                [exp, x["MJD-OBS"], x["EXPTIME"], (t.tdb + t.light_travel_time(d)).mjd]
            )
            w = h["WAVELENGTH"].data
            a = (w > 8020) & (w < 8900)
            spec.extend(
                zip(
                    [exp] * sum(a),
                    w[a],
                    h[0].data[i, a],
                    h["IVAR"].data[i, a] * (h["MASK"].data[i, a] == 0),
                )
            )
    np.savetxt(
        root / "times.csv",
        meta,
        fmt="%.14g",
        delimiter=",",
        header="expid,start_MJD_UTC,seconds,mid_BJD_TDB_minus_2400000.5",
    )
    np.savetxt(
        root / "spectra.csv",
        spec,
        fmt="%.8g",
        delimiter=",",
        header="expid,vacuum_A,flux,ivar",
    )
    if cache is None:
        r = requests.post(
            "https://gea.esac.esa.int/data-server/data",
            data=dict(
                ID="3956885891574234240",
                RETRIEVAL_TYPE="EPOCH_PHOTOMETRY",
                RELEASE="Gaia DR4",
                DATA_STRUCTURE="DATAMODEL_GAIA",
                FORMAT="csv",
                USE_ZIP_ALWAYS="true",
            ),
            timeout=300,
        )
        r.raise_for_status()
        z = zipfile.ZipFile(io.BytesIO(r.content))
        bundle = root.parents[3] / "code" / "elg-58-j125828" / "elg58_bundle.json"
    else:
        z = zipfile.ZipFile(Path(cache) / "58.zip")
        bundle = Path(cache) / "elg58_bundle.json"
    phot = []
    for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
        if r["g_mag"] and float(r["g_flux_over_error"]) > 0:
            phot.append(
                [
                    0,
                    Time(
                        float(r["g_obs_time"]) + 55197, format="mjd", scale="tcb"
                    ).tdb.mjd,
                    float(r["g_mag"]),
                    1.085736 / float(r["g_flux_over_error"]),
                ]
            )
    if not bundle.exists():
        data = requests.get(
            "https://raw.githubusercontent.com/macrogrants/skydex/a691688f/findings/code/elg-58-j125828/elg58_bundle.json",
            timeout=90,
        ).json()
    else:
        data = json.loads(bundle.read_text())
    for j, band in enumerate(["zg", "zr", "zi", "s23", "s49"], 1):
        a = data["ztf_dr23" if j < 4 else "tess_ffi"][band]
        tt = np.array(a["dmjd"]) + 58000
        if j < 4:
            t = Time(
                tt,
                format="mjd",
                scale="utc",
                location=EarthLocation.from_geodetic(-116.86, 33.36, 1700),
            )
            tt = (t.tdb + t.light_travel_time(d)).mjd
        phot.extend(zip([j] * len(tt), tt, a["dmag"], a.get("err", np.ones(len(tt)))))
    np.savetxt(
        root / "phot.csv",
        phot,
        fmt="%.13g",
        delimiter=",",
        header="band G zg zr zi S23 S49 indexed from 0,time,dmag,error_or_unit",
    )


def wdcheck(fetch):
    rows = []
    for atm in ["DA", "DB"]:
        lines = fetch(
            "https://www.astro.umontreal.ca/~bergeron/CoolingModels/Tables/Table_" + atm
        ).splitlines()
        for l in lines:
            if len(l.split()) != 50 or not l.split()[0].endswith("."):
                continue
            T, g, m, *_ = map(float, l.split())
            if not (5000 <= T <= 8000 and g >= 8):
                continue
            u, b = map(float, l.split()[25:27])
            # predicted - observed excess absolute magnitudes, updated to 136.03 pc
            dm = 5 * np.log10(136.03 / 10)
            rows.append(
                [
                    int(atm == "DB"),
                    T,
                    g,
                    m,
                    u - (21.61 - dm - 4.239 * 0.0103),
                    b - (21.25 - dm - 3.303 * 0.0103),
                ]
            )
    np.savetxt(
        root / "blue.csv",
        rows,
        delimiter=",",
        header="He,Teff,logg,M,delta_u,delta_g",
        fmt="%.7g",
    )


if __name__ == "__main__":
    main()
    wdcheck(lambda url: requests.get(url, timeout=90).text)
