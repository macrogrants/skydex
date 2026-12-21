from concurrent.futures import ThreadPoolExecutor
import requests, zipfile, io, pathlib


def fetch(k):
    if k == "source":
        q = "select source_id,ra,dec,parallax,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,tentative_parallax_bias from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',272.545288,-26.857825,0.006))"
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
            ID="4064569754002986240",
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
    list(pool.map(fetch, ["ASTROMETRY", "PHOTOMETRY", "source"]))
