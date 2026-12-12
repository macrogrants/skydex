#!/usr/bin/env python
"""Known transiting planets / candidates inside the Roman time-series footprints (programs 1018, 1055,
1092; 1096 and 1054 for completeness).  Read-only TAP queries to the NASA Exoplanet Archive: confirmed
planets (pscomppars), Kepler objects of interest (cumulative), TESS objects of interest (toi), K2
candidates (k2pandc).  Each query path is first confirmed on a known object (cone around HAT-P-7 for
pscomppars and cumulative; TOI-700 for toi).  Every query is logged; failures are recorded as FAILED.

  03_known_planets.py   -> work/exoplanet/ext/nea_<table>_<field>.csv, work/exoplanet/ext/query_log.txt
"""
import os, sys, io, time, datetime
import requests, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import WORK

NEA = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
HDR = {"User-Agent": "python-requests"}
EXT = os.path.join(WORK, "ext")
# cone centres and radii (deg) enclosing each footprint with margin (WFI field is 0.8 x 0.4 deg)
FIELDS = {"lmc_1018": (80.5, -69.5, 0.6), "m13a_1055": (250.427, 36.3155, 0.6), "m13b_1055": (250.786, 36.5146, 0.6),
          "stare_1092": (137.854, -70.4166, 0.6), "mosaic_1096": (268.12, 64.66, 0.8), "bulge_1054": (266.6, -28.9, 1.2)}
TABLES = {"pscomppars": "pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,pl_trandur,pl_tranmid,discoverymethod,sy_vmag,sy_hmag,tran_flag",
          "cumulative": "kepoi_name,kepler_name,ra,dec,koi_disposition,koi_period,koi_time0bk,koi_depth,koi_duration,koi_kepmag",
          "toi": "toi,tid,ra,dec,tfopwg_disp,pl_orbper,pl_tranmid,pl_trandep,pl_trandurh,st_tmag",
          "k2pandc": "pl_name,hostname,ra,dec,disposition,pl_orbper,pl_trandep,sy_vmag"}


def log(msg):
    os.makedirs(EXT, exist_ok=True)
    line = f"[{datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}] {msg}"
    print(line, flush=True)
    with open(os.path.join(EXT, "query_log.txt"), "a") as f: f.write(line + "\n")


def tap(adql, timeout=180, retries=2):
    last = "FAILED"
    for a in range(retries + 1):
        try:
            r = requests.get(NEA, params=dict(query=adql, format="csv"), headers=HDR, timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<") and "ERROR" not in r.text[:200]:
                return (pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()), "OK"
            last = f"FAILED: HTTP {r.status_code} {r.text[:150]!r}"
        except Exception as e:      # noqa
            last = f"FAILED: {e!r}"
        time.sleep(4 * (a + 1))
    return None, last


def cone(table, cols, ra, dec, rad):
    """Cone search done as a box query plus a local separation cut (the archive's front end answers
    HTTP 403 to queries containing the ADQL contains(point(),circle()) construct; recorded in the log)."""
    import numpy as np
    dra = rad / np.cos(np.radians(dec))
    df, st = tap(f"select {cols} from {table} where ra between {ra - dra:.5f} and {ra + dra:.5f} and dec between {dec - rad:.5f} and {dec + rad:.5f}")
    if df is not None and len(df):
        d2r = np.pi / 180
        cs = (np.sin(dec * d2r) * np.sin(df.dec * d2r) + np.cos(dec * d2r) * np.cos(df.dec * d2r) * np.cos((df.ra - ra) * d2r))
        df["sep_deg"] = np.degrees(np.arccos(np.clip(cs, -1, 1)))
        df = df[df.sep_deg <= rad].reset_index(drop=True)
    return df, st


if __name__ == "__main__":
    log("NOTE: ADQL contains(point,circle) queries to the NEA TAP returned HTTP 403 at 2026-12-11T20:30Z; box queries are used instead")
    # query-path controls
    for table, (name, ra, dec) in {"pscomppars": ("HAT-P-7 b", 292.24730, 47.96954), "cumulative": ("K00002.01 (HAT-P-7)", 292.24730, 47.96954),
                                   "toi": ("TOI-700", 97.09683, -65.57866), "k2pandc": ("K2-18 b", 172.56037, 7.58831)}.items():
        df, st = cone(table, TABLES[table], ra, dec, 0.02)
        log(f"NEA control {table} cone 0.02 deg at {name}: {st} n={0 if df is None else len(df)} "
            + ("" if df is None or not len(df) else str(df.iloc[0, 0])))
    for fld, (ra, dec, rad) in FIELDS.items():
        for table, cols in TABLES.items():
            df, st = cone(table, cols, ra, dec, rad)
            log(f"NEA {table} cone {rad} deg at {fld} ({ra},{dec}): {st} n={0 if df is None else len(df)}")
            if df is not None:
                df.to_csv(os.path.join(EXT, f"nea_{table}_{fld}.csv"), index=False)
