"""Summarize validity flags, checking that visits are matched by source and transit."""

from pathlib import Path
from time import sleep

import numpy as np
import pandas as pd
import requests
from astropy.table import Table
from specinfo import read


def fetch(n, sid, kind):
    fname = Path(n + "_" + kind + ".xml")
    if fname.exists():
        return
    query = dict(
        RELEASE="Gaia DR4",
        RETRIEVAL_TYPE="EPOCH_" + kind,
        ID="Gaia DR4 " + str(sid),
        DATA_STRUCTURE="DATAMODEL_GAIA",
        FORMAT="votable",
    )
    for i in range(3):
        try:
            r = requests.get(
                "https://gea.esac.esa.int/data-server/data", params=query, timeout=150
            )
            r.raise_for_status()
            from io import BytesIO

            vals = Table.read(BytesIO(r.content), format="votable")
            assert len(vals) > 0 and np.all(vals["source_id"] == sid)
            fname.write_bytes(r.content)
            return
        except Exception:
            if i == 2:
                raise
            sleep(2**i)


rows = []
for n, sid in [("cas", 417906781837888896), ("pup", 5535693054726123136)]:
    for kind in ["SPECTRUM_RVS", "PARAMETERS_RVS_SINGLE"] + (
        ["ASTROMETRY", "PHOTOMETRY"] if n == "pm" else []
    ):
        fetch(n, sid, kind)
    r = Table.read(n + "_PARAMETERS_RVS_SINGLE.xml", format="votable")
    T, w, y, e = read(n)
    assert np.all(T["source_id"] == sid) and np.all(r["source_id"] == sid)
    assert set(r["transit_id"]) == set(T["transit_id"])
    rows.append(
        [
            n,
            sid,
            len(T),
            int(np.sum(r["rv_validity_flag"])),
            r["radial_velocity"].count(),
            np.nanmedian(e),
        ]
    )
df = pd.DataFrame(
    rows,
    columns="target gaia_id spectra good_velocities returned_velocities median_pixel_error".split(),
)
df.to_csv("audit.csv", index=False, float_format="%.9g")
print(df.to_string(index=False))
