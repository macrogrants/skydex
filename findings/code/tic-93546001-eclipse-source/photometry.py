"""Prepare time series from public Gaia DR4 and NEOWISE archive measurements."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from astropy import units as u
from astropy.constants import c
from astropy.coordinates import SkyCoord, get_body_barycentric
from astropy.table import Table
from astropy.time import Time

A, B = 5321626211032534784, 5321626211032534912
SOURCES = [("A", A, 129.965463, -51.918583), ("B", B, 129.966536, -51.921453)]


def wise_data(ra, dec):
    result = requests.get(
        "https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query",
        params={
            "catalog": "neowiser_p1bs_psd",
            "spatial": "Cone",
            "objstr": f"{ra} {dec}",
            "radius": 2.5,
            "radunits": "arcsec",
            "outfmt": 1,
        },
        timeout=120,
    )
    result.raise_for_status()
    return Table.read(
        result.content.decode().splitlines(), format="ascii.ipac"
    ).to_pandas()


def prepare(gaia, wise, out):
    out.mkdir(exist_ok=True, parents=True)
    gaia = gaia.copy()
    assert set(gaia.source_id) == {A, B}
    gaia["star"] = np.where(gaia.source_id == A, "A", "B")
    gaia["btjd"] = (
        Time(2455197.5, gaia.g_obs_time.to_numpy(), format="jd", scale="tcb").tdb.jd
        - 2457000
    )

    def flagged(x):
        flags = (
            np.fromstring(x[1:-1], dtype=int, sep=" ")
            if isinstance(x, str)
            else np.asarray(x)
        )
        return int(((flags[1:10] & 128) != 0).sum())

    gaia["rejected_ccds"] = gaia.phot_ccd_proc_flags.apply(flagged)
    gaia["high_sample"] = (gaia.transit_proc_flags & 8192) != 0
    cols = [
        "star",
        "source_id",
        "transit_id",
        "btjd",
        "g_mag",
        "bp_mag",
        "rp_mag",
        "g_n_obs",
        "rejected_ccds",
        "high_sample",
    ]
    gaia[cols].sort_values(["star", "btjd"]).to_csv(out / "gaia.csv", index=False)
    frames = []
    for label, _, ra, dec in SOURCES:
        d = wise[label].copy()
        d["star"] = label
        t = Time(d.mjd.to_numpy(), format="mjd", scale="utc")
        target = SkyCoord(ra * u.deg, dec * u.deg).cartesian.xyz
        d["btjd"] = (
            t.tdb.jd
            - 2457000
            + (
                (target[:, None] * get_body_barycentric("earth", t.tdb).xyz).sum(axis=0)
                / c
            ).to_value(u.day)
        )
        d = d.sort_values("btjd")
        d["season"] = (d.mjd.diff() > 50).cumsum()
        for k in (1, 2):
            good = (
                (d.qual_frame > 0)
                & (d[f"w{k}snr"] > 5)
                & (d.cc_flags.str[k - 1] == "0")
                & d[f"w{k}mpro"].notna()
            )
            d[f"W{k}"] = d[f"w{k}mpro"].where(good)
        frames.append(d[["star", "btjd", "season", "W1", "W2"]])
    pd.concat(frames).to_csv(out / "infrared.csv", index=False)


def run(cache, out):
    from dr4 import PHOT, tile

    cache.mkdir(exist_ok=True, parents=True)
    g = tile(PHOT, [A, B], cache)
    w = {lab: wise_data(ra, dec) for lab, _, ra, dec in SOURCES}
    prepare(g, w, out)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
