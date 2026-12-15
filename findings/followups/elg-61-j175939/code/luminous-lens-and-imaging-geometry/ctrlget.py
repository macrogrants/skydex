from data61 import *
import requests, zipfile, io

ids = [
    r["source_id"]
    for r in rows("source")
    if r["ruwe"]
    and float(r["ruwe"]) < 1.3
    and 17.1 < float(r["phot_g_mean_mag"]) < 18.7
    and r["source_id"] != str(B["source_id"])
]
print(len(ids), flush=True)
r = requests.post(
    "https://gea.esac.esa.int/data-server/data",
    data=dict(
        ID=",".join(ids),
        RETRIEVAL_TYPE="EPOCH_ASTROMETRY",
        RELEASE="Gaia DR4",
        DATA_STRUCTURE="DATAMODEL_GAIA",
        FORMAT="csv",
        USE_ZIP_ALWAYS="true",
    ),
    timeout=450,
)
z = zipfile.ZipFile(io.BytesIO(r.content))
print(z.namelist(), flush=True)
with open("controls.csv", "wb") as out:
    for j, f in enumerate(z.namelist()):
        b = z.read(f)
        out.write(b if j == 0 else b.split(b"\n", 1)[1])

from data61 import compact_controls

compact_controls()
