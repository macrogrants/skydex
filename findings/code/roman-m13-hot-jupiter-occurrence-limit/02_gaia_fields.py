#!/usr/bin/env python
"""Gaia DR3 sources (astrometry with errors, photometry, astrophysical parameters) in the Roman
time-series footprints.  Read-only TAP queries to the Gaia archive; each query is logged with its
UTC time and status (a failed query is recorded as FAILED, never as 'no sources').

  02_gaia_fields.py            -> work/exoplanet/ext/gaia_<field>.csv, work/exoplanet/ext/query_log.txt
"""
import os, sys, io, time, datetime
import requests, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import WORK

GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
HDR = {"User-Agent": "python-requests"}
EXT = os.path.join(WORK, "ext")
# field: (ra, dec, half-width in RA*cos(dec) deg, half-height in dec deg)   boxes enclosing the WFI footprints
FIELDS = {"lmc": (80.5, -69.5, 0.60, 0.60), "m13a": (250.427, 36.3155, 0.60, 0.60), "m13b": (250.786, 36.5146, 0.60, 0.60),
          "s1092": (137.854, -70.4166, 0.60, 0.60)}
COLS = ("s.source_id, s.ra, s.dec, s.parallax, s.parallax_error, s.pmra, s.pmra_error, s.pmdec, s.pmdec_error, s.ruwe, "
        "s.phot_g_mean_mag, s.phot_bp_mean_mag, s.phot_rp_mean_mag, s.bp_rp, s.phot_variable_flag, s.non_single_star, "
        "s.teff_gspphot, s.logg_gspphot, s.distance_gspphot, s.ag_gspphot, "
        "a.radius_gspphot, a.radius_gspphot_lower, a.radius_gspphot_upper, a.radius_flame, a.radius_flame_lower, a.radius_flame_upper, "
        "a.mass_flame, a.lum_flame")


def log(msg):
    os.makedirs(EXT, exist_ok=True)
    line = f"[{datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}] {msg}"
    print(line, flush=True)
    with open(os.path.join(EXT, "query_log.txt"), "a") as f: f.write(line + "\n")


def tap(adql, timeout=600, retries=2):
    last = "FAILED"
    for a in range(retries + 1):
        try:
            r = requests.post(GAIA, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC="3000000", QUERY=adql), headers=HDR, timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)), "OK"
            last = f"FAILED: HTTP {r.status_code} {r.text[:150]!r}"
        except Exception as e:      # noqa
            last = f"FAILED: {e!r}"
        time.sleep(5 * (a + 1))
    return None, last


if __name__ == "__main__":
    import numpy as np
    for name, (ra, dec, hw, hh) in FIELDS.items():
        out = os.path.join(EXT, f"gaia_{name}.csv")
        if os.path.exists(out): continue
        dra = hw / np.cos(np.radians(dec))
        box = f"s.ra BETWEEN {ra - dra:.5f} AND {ra + dra:.5f} AND s.dec BETWEEN {dec - hh:.5f} AND {dec + hh:.5f}"
        q = (f"SELECT TOP 3000000 {COLS} FROM gaiadr3.gaia_source AS s LEFT JOIN gaiadr3.astrophysical_parameters AS a "
             f"ON s.source_id = a.source_id WHERE {box}")
        df, st = tap(q)
        log(f"Gaia DR3 gaia_source + astrophysical_parameters box {name} ({ra},{dec} +-{hw}x{hh} deg): {st}"
            + (f" n={len(df)}" if df is not None else ""))
        if df is not None: df.to_csv(out, index=False)
    # query-path control: a bright star with known parallax (Barnard's star)
    df, st = tap("SELECT source_id, parallax, pmra, pmdec FROM gaiadr3.gaia_source WHERE source_id = 4472832130942575872")
    log(f"Gaia control (Barnard's star, expect parallax ~546.98 mas): {st} " + (df.to_csv(index=False).replace(chr(10), ' ') if df is not None else ""))
