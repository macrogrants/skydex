import io, requests, zipfile, concurrent.futures as cf
from pathlib import Path


def fetch(k):
    r = requests.post(
        "https://gea.esac.esa.int/data-server/data",
        data=dict(
            ID="3722651565094601600",
            RETRIEVAL_TYPE="EPOCH_" + k,
            RELEASE="Gaia DR4",
            DATA_STRUCTURE="DATAMODEL_GAIA",
            FORMAT="csv",
            USE_ZIP_ALWAYS="true",
        ),
        timeout=360,
    )
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    print(z.namelist(), flush=True)
    Path(k + ".csv").write_bytes(z.read(z.namelist()[0]))


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(3) as p:
        list(p.map(fetch, ["ASTROMETRY", "PARAMETERS_RVS_SINGLE", "SPECTRUM_RVS"]))
