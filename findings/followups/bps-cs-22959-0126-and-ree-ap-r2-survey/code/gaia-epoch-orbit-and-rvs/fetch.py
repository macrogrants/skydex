from pathlib import Path
import csv, io, zipfile
import numpy as np
import requests

sid = "6438147116190958720"
def fetch(kind):
    p = dict(ID=sid, RETRIEVAL_TYPE=kind, RELEASE="Gaia DR4",
             DATA_STRUCTURE="DATAMODEL_GAIA", FORMAT="csv", USE_ZIP_ALWAYS="true")
    r = requests.post("https://gea.esac.esa.int/data-server/data", data=p, timeout=900)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        data = z.read(z.namelist()[0])
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    assert rows and all(row["source_id"] == sid for row in rows)
    return data, rows

data, ast = fetch("EPOCH_ASTROMETRY")
assert len(ast) == 166
Path("EPOCH_ASTROMETRY.csv").write_bytes(data)
_, rows = fetch("EPOCH_SPECTRUM_RVS")
rows.sort(key=lambda r: float(r["obs_time_rv"]))
assert len(rows) == 90
def pixels(key):
    values = np.array([[float(x.strip() or "nan") for x in r[key][1:-1].split(",")] for r in rows])
    assert values.shape == (90, 961)
    return values
np.savez("rvs.npz", wave=8460 + 0.25*np.arange(961),
         flux=pixels("flux"), flux_error=pixels("flux_error"),
         obs_time_rv=[float(r["obs_time_rv"]) for r in rows],
         deblended_ccds=[int(r["deblended_ccds"]) for r in rows])
