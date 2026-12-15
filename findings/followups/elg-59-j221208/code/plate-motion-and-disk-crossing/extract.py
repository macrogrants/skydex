"""Refresh Gaia, Pan-STARRS and ZTF inputs. No parent epoch rows used."""

import requests, csv, zipfile, io
import numpy as np
from pathlib import Path

root = Path(__file__).resolve().parent
n = 59
sid = "1777818394110147840"


def read(name, u, p=None):
    r = requests.post(u, data=p, timeout=500) if p else requests.get(u, timeout=500)
    r.raise_for_status()
    return r.content


def rows(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))


def save(name, cols, x):
    np.savetxt(root / (name + ".csv"), x, delimiter=",", header=cols, fmt="%.12g")


def main():
    g = next(
        r
        for r in rows(
            read(
                "four.csv",
                "https://gea.esac.esa.int/tap-server/tap/sync",
                dict(
                    REQUEST="doQuery",
                    LANG="ADQL",
                    FORMAT="csv",
                    QUERY="select * from gaiadr4.gaia_source where source_id=" + sid,
                ),
            )
        )
        if r["source_id"] == sid
    )
    keys = "ra dec parallax parallax_error tentative_parallax_bias pmra pmdec pmra_error pmdec_error parallax_pmra_corr parallax_pmdec_corr pmra_pmdec_corr".split()
    save("star", ",".join(keys), [[float(g[k]) for k in keys]])
    ra, dec = round(float(g["ra"]), 6), round(float(g["dec"]), 6)
    z = zipfile.ZipFile(
        io.BytesIO(
            read(
                str(n) + ".zip",
                "https://gea.esac.esa.int/data-server/data",
                dict(
                    ID=sid,
                    RETRIEVAL_TYPE="EPOCH_ASTROMETRY",
                    RELEASE="Gaia DR4",
                    DATA_STRUCTURE="DATAMODEL_GAIA",
                    FORMAT="csv",
                    USE_ZIP_ALWAYS="true",
                ),
            )
        )
    )
    data = []
    for j, r in enumerate(rows(z.read(z.namelist()[0]))):

        def arr(k):
            return np.fromstring(r[k].strip("()"), sep=",")

        ok = [v.strip() == "true" for v in r["used_by_agis_al"].strip("()").split(",")]
        for k in np.flatnonzero(ok):
            data.append(
                [
                    j,
                    arr("obs_time_tcb")[k] / 8.64e13,
                    arr("scan_pos_angle")[k],
                    float(r["parallax_factor_al"]),
                    arr("colour_factor_al")[k],
                    arr("centroid_pos_al")[k],
                    arr("centroid_pos_error_al")[k],
                ]
            )
    save("al", "transit,day,angle,pf,cf,al,se", data)
    p = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/"
    ps = rows(
        read(
            str(n) + "ps.csv",
            p + f"mean.csv?ra={ra}&dec={dec}&radius=0.001&nDetections.gte=2",
        )
    )
    assert len(ps) == 1
    save(
        "ps",
        "mag,err griz order",
        [[float(ps[0][b + "MeanPSFMag" + k]) for k in ["", "Err"]] for b in "griz"],
    )
    for name, url, cols in [
        (
            "det",
            p + f"detection.csv?ra={ra}&dec={dec}&radius=0.00065",
            "obsTime ra dec filterID",
        ),
        (
            "zt",
            f"https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE%20{ra}%20{dec}%200.0007&BAD_CATFLAGS_MASK=32768&FORMAT=CSV",
            "mjd ra dec field",
        ),
    ]:
        obs = rows(read(str(n) + name + ".csv", url))
        save(
            name,
            "MJD,dRA_mas,dDec_mas,group",
            [
                [
                    float(r[cols.split()[0]]),
                    (float(r["ra"]) - ra) * 3.6e6 * np.cos(np.radians(dec)),
                    (float(r["dec"]) - dec) * 3.6e6,
                    float(r[cols.split()[-1]]),
                ]
                for r in obs
            ],
        )


if __name__ == "__main__":
    main()
