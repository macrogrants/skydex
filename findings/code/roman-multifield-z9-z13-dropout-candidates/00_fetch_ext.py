#!/usr/bin/env python3
"""Fetch filter transmission curves, galaxy/quasar/brown-dwarf templates, dust laws,
and UV luminosity function tables from live public repositories into work/ext/.
Self-contained and resumable; skips files already cached in work/ext/.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import datetime as dt
import pathlib
import re
import time
import pandas as pd
import requests

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent / "work"
EXT = WORK / "ext"
UA = {"User-Agent": "roman-agy-research/1.0"}

FILTERS = [
    "Roman/WFI.F062", "Roman/WFI.F087", "Roman/WFI.F106", "Roman/WFI.F129",
    "Roman/WFI.F146", "Roman/WFI.F158", "Roman/WFI.F184", "Roman/WFI.F213",
    "Euclid/VIS.vis", "Euclid/NISP.Y", "Euclid/NISP.J", "Euclid/NISP.H",
    "CTIO/DECam.g", "CTIO/DECam.r", "CTIO/DECam.i", "CTIO/DECam.z", "CTIO/DECam.Y",
    "PAN-STARRS/PS1.g", "PAN-STARRS/PS1.r", "PAN-STARRS/PS1.i", "PAN-STARRS/PS1.z", "PAN-STARRS/PS1.y",
    "WISE/WISE.W1", "WISE/WISE.W2", "Spitzer/IRAC.I1", "Spitzer/IRAC.I2",
]


def fetch_one(sess: requests.Session, url: str, dest: pathlib.Path, min_bytes: int = 100) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size >= min_bytes:
        return {
            "file": str(dest.relative_to(EXT)),
            "url": url,
            "bytes": dest.stat().st_size,
            "status": "cached",
            "utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
    last_err = ""
    for attempt in range(4):
        try:
            r = sess.get(url, timeout=120)
            if r.status_code == 200 and len(r.content) >= min_bytes:
                dest.write_bytes(r.content)
                return {
                    "file": str(dest.relative_to(EXT)),
                    "url": url,
                    "bytes": len(r.content),
                    "status": "OK",
                    "utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                }
            last_err = f"HTTP_{r.status_code}_{len(r.content)}B"
        except Exception as exc:
            last_err = repr(exc)[:80]
        time.sleep(1.5 * (attempt + 1))
    return {
        "file": str(dest.relative_to(EXT)),
        "url": url,
        "bytes": 0,
        "status": f"FAILED:{last_err}",
        "utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> None:
    sess = requests.Session()
    sess.headers.update(UA)
    manifest = []

    for f in FILTERS:
        stem = f.replace("/", "_")
        url = f"https://svo2.cab.inta-csic.es/theory/fps/getdata.php?format=ascii&id={f}"
        manifest.append(fetch_one(sess, url, EXT / "filters" / f"{stem}.dat", 100))

    eazy_base = "https://raw.githubusercontent.com/gbrammer/eazy-photoz/master/templates/"
    for i in range(1, 13):
        fn = f"tweak_fsps_QSF_12_v3_{i:03d}.dat"
        manifest.append(fetch_one(sess, eazy_base + "fsps_full/" + fn, EXT / "templates" / "eazy" / fn, 5000))
    for fn in ("LAFcoeff.txt", "DLAcoeff.txt", "erb2010_highEW.dat"):
        manifest.append(fetch_one(sess, eazy_base + fn, EXT / "templates" / "eazy" / fn, 400))

    manifest.append(
        fetch_one(
            sess,
            "https://raw.githubusercontent.com/jselsing/QuasarComposite/master/Selsing2015.dat",
            EXT / "templates" / "qso" / "Selsing2015.dat",
            5000,
        )
    )

    for arxiv_id in ("2102.07775", "2108.01090", "1911.12832"):
        manifest.append(
            fetch_one(
                sess,
                f"https://ar5iv.labs.arxiv.org/html/{arxiv_id}",
                EXT / "lf" / f"ar5iv_{arxiv_id}.html",
                10000,
            )
        )

    df = pd.DataFrame(manifest)
    df.to_csv(EXT / "manifest_gal_extreme_z.csv", index=False)
    print(df["status"].str.split(":").str[0].value_counts().to_string())


if __name__ == "__main__":
    main()
