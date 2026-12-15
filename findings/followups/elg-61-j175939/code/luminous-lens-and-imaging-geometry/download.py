from concurrent.futures import ThreadPoolExecutor
import requests, zipfile, io, pathlib


def fetch(k):
    if k == "ogle":
        r = requests.get(
            "https://www.astrouw.edu.pl/ogle/ogle4/ews/2016/blg-0016/phot.dat",
            timeout=100,
        )
        print(k, r.status_code, len(r.content), r.text[:50], flush=True)
        if r.ok:
            open(k + ".dat", "wb").write(r.content)
        return
    if k == "source":
        q = "select source_id,ra,dec,parallax,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,tentative_parallax_bias from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',269.912118,-29.409989,0.006))"
        r = requests.post(
            "https://gea.esac.esa.int/tap-server/tap/sync",
            data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
            timeout=160,
        )
        print(k, r.status_code, r.text[:90], flush=True)
        if r.ok:
            open("source.csv", "wb").write(r.content)
        return
    r = requests.post(
        "https://gea.esac.esa.int/data-server/data",
        data=dict(
            ID="4062279819226739072",
            RETRIEVAL_TYPE="EPOCH_" + k,
            RELEASE="Gaia DR4",
            DATA_STRUCTURE="DATAMODEL_GAIA",
            FORMAT="csv",
            USE_ZIP_ALWAYS="true",
        ),
        timeout=460,
    )
    z = zipfile.ZipFile(io.BytesIO(r.content))
    print(z.namelist(), flush=True)
    open(k + ".csv", "wb").write(z.read(z.namelist()[0]))


with ThreadPoolExecutor(4) as pool:
    list(pool.map(fetch, ["ogle", "ASTROMETRY", "PHOTOMETRY", "source"]))

from data61 import compact_ogle

compact_ogle()
