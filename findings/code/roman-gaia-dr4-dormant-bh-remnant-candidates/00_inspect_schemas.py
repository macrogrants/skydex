#!/usr/bin/env python3
"""00_inspect_schemas.py: Inspect Gaia DR4 table schemas and row counts via ESA Gaia TAP."""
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

import csv
import io
import json
import pathlib
import requests

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
HEADERS = {"User-Agent": "roman-agy-research/1.0"}
OUT_DIR = pathlib.Path(__file__).resolve().parent.parent / "work"


def tap_csv(adql: str, timeout: int = 40) -> list[dict[str, str]]:
    r = requests.post(
        GAIA_TAP,
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
        headers=HEADERS,
        timeout=timeout,
    )
    r.raise_for_status()
    lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
    return list(csv.DictReader(io.StringIO("\n".join(lines)))) if lines else []


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # First list all gaiadr4 tables matching nss, bh, compact, orbit, mass, rvs, ap, epoch
    all_tbls = tap_csv(
        "SELECT table_name, description FROM TAP_SCHEMA.tables "
        "WHERE schema_name = 'gaiadr4' ORDER BY table_name"
    )
    print(f"Total gaiadr4 tables in TAP_SCHEMA: {len(all_tbls)}")
    for t in all_tbls:
        tn = t["table_name"]
        if any(k in tn for k in ("bh", "nss", "compact", "orbit", "mass", "rvs", "ap", "epoch", "datalink", "source", "alert", "lens")):
            print(f"  TABLE {tn:42s} : {(t.get('description') or '')[:80]}")

    target_tables = [
        "gaiadr4.bh_two_body_orbit",
        "gaiadr4.nss_two_body_orbit",
        "gaiadr4.nss_masses",
        "gaiadr4.nss_acceleration_astro",
        "gaiadr4.vari_compact_companion",
        "gaiadr4.ap_xp",
        "gaiadr4.all_source_rvs",
    ]
    schemas: dict[str, list[dict[str, str]]] = {}
    for t in target_tables:
        cols = tap_csv(
            f"SELECT column_name, datatype, unit, description FROM TAP_SCHEMA.columns "
            f"WHERE table_name = '{t}' ORDER BY column_index"
        )
        schemas[t] = cols
        print(f"\n=== {t} ({len(cols)} cols) ===")
        for c in cols:
            cn = c.get("column_name", "")
            dt = c.get("datatype", "")
            un = c.get("unit", "")
            ds = (c.get("description") or "").replace("\n", " ")[:75]
            print(f"  {cn:36s} {dt:12s} [{un}] {ds}")

    (OUT_DIR / "gaia_dr4_schemas.json").write_text(json.dumps({"tables": all_tbls, "schemas": schemas}, indent=2))


if __name__ == "__main__":
    main()
