"""Download the Gaia DR4 epoch photometry of KUV 21168+7338 (Gaia DR4 2274129833990167680) and write gaia_dr4_epoch_fetched.csv.

Usage:  uv run --with duckdb --with pandas --with numpy --with requests python fetch_gaia_dr4.py [out.csv]
        uv run --with duckdb --with pandas --with numpy python fetch_gaia_dr4.py out.csv --raw PARQUET_FILE_OR_FOLDER
Dependencies: duckdb (reads the remote parquet files with its httpfs extension, installed on first use), pandas, numpy,
requests (only for the download). The download needs network access to cdn.gea.esac.esa.int. With --raw the rows are taken from
parquet files already downloaded from the same place (for example by an earlier run) and nothing is fetched.

The public Gaia file server holds DR4 epoch photometry as parquet files, one folder per HEALPix region. The server's manifest
(_MD5SUM.txt) lists every file. The level-12 HEALPix index (source_id >> 35) picks the region, and each candidate file is
queried for the source_id until it is found.

Columns of the output (copied unchanged from the archive file unless stated):
  source_id, transit_id, g_mag, g_flux, g_flux_over_error, bp_mag, bp_flux_over_error, rp_mag, rp_flux_over_error, g_n_obs
  (BP and RP values are blanked where the quality rule in visit_metrics.py rejects the band);
  time_tcb_d = g_obs_time, barycentric JD in TCB minus 2455197.5, i.e. days since 2010-01-01 TCB (DR4 data model);
  decimal_year = 2010 + time_tcb_d / 365.25;
  fov = field of view, 1 preceding / 2 following, decoded from the transit_id (1 + ((transit_id >> 15) & 3), DR4 data model);
  qmask, g_ok = the G quality mask described in visit_metrics.py (g_ok 1 = usable).
The table in this folder was written from the project's local copy of the same archive files by build_tables.py (wdsweep.dr4io);
running this script on the public server gives the same rows and the same g_ok (checked 2026-12-10 against the local copy).
"""
import re
import sys

import numpy as np
import pandas as pd

from visit_metrics import quality_flags

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry"
MANIFEST = BASE + "/_MD5SUM.txt"
SOURCE_ID = 2274129833990167680
OUT_COLS = ["source_id", "transit_id", "time_tcb_d", "decimal_year", "g_mag", "g_flux", "g_flux_over_error", "bp_mag", "bp_flux_over_error",
            "rp_mag", "rp_flux_over_error", "g_n_obs", "qmask", "fov", "g_ok"]


def hpx12(source_id):
    """Region folder name (face letter + 12 base-4 digits) of a source_id, as in the file names."""
    h = int(source_id) >> 35
    face, rem = h >> 24, h & ((1 << 24) - 1)
    digits = []
    for _ in range(12):
        digits.append(str(rem & 3))
        rem >>= 2
    return f"{face:X}" + "".join(reversed(digits))


def fetch_epoch_photometry():
    import duckdb
    import requests
    text = requests.get(MANIFEST, timeout=300).text
    files = [ln.split()[1].lstrip("./") for ln in text.splitlines() if ln.strip().endswith(".parquet")]
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; SET http_timeout=120000;")
    h = hpx12(SOURCE_ID)
    for f in [f for f in files if h.startswith(re.search(r"region=([0-9A-B]+)/", f).group(1))]:
        df = con.execute(f"SELECT * FROM read_parquet('{BASE}/{f}') WHERE source_id={SOURCE_ID}").df()
        if len(df):
            print(len(df), "transits in", f, flush=True)
            return df
    raise RuntimeError(f"source {SOURCE_ID} not found")


def read_raw(path):
    import duckdb
    return duckdb.connect().execute(f"SELECT * FROM read_parquet('{path}') WHERE source_id={SOURCE_ID}").df()


def build_table(raw):
    raw = raw.drop_duplicates("transit_id").sort_values("g_obs_time").reset_index(drop=True)
    out = raw.copy()
    out["time_tcb_d"] = out["g_obs_time"].astype(float)
    out["decimal_year"] = 2010.0 + out["time_tcb_d"] / 365.25
    f = 1 + ((np.asarray(out["transit_id"].tolist(), dtype=np.int64) >> 15) & 3)
    out["fov"] = np.where((f == 1) | (f == 2), f, 0)
    q = quality_flags(raw)
    out["qmask"], out["g_ok"] = q.qmask, q.g_ok
    for band in ("bp", "rp"):
        for c in ("mag", "flux_over_error"):
            out[f"{band}_{c}"] = out[f"{band}_{c}"].where(~q[f"{band}_rej"])
    out["source_id"] = np.asarray(out["source_id"].tolist(), dtype=np.int64)
    out["transit_id"] = np.asarray(out["transit_id"].tolist(), dtype=np.int64)
    return out[OUT_COLS]


def main(argv):
    out_path = argv[0] if argv and not argv[0].startswith("--") else "gaia_dr4_epoch_fetched.csv"
    if "--raw" in argv:
        raw = read_raw(argv[argv.index("--raw") + 1])
    else:
        raw = fetch_epoch_photometry()
    table = build_table(raw)
    table.to_csv(out_path, index=False)
    print("wrote", out_path, len(table), "rows,", int(table.g_ok.sum()), "usable in G")


if __name__ == "__main__":
    main(sys.argv[1:])
