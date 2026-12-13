#!/usr/bin/env python3
"""Step 1: Inspect ESA Gaia DR4 TAP schemas for multiple/orbit/dynamics/acceleration tables
and inspect ./external_inputs/roman_pointings_all.parquet.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import json
import pathlib
import requests
import pandas as pd

TAP_URL = "https://gea.esac.esa.int/tap-server/tap/sync"
HEADERS = {"User-Agent": "roman-agy-crossval/1.0"}
OUT_DIR = pathlib.Path("./work")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def tap_query(adql: str, timeout: int = 90) -> pd.DataFrame:
    r = requests.post(
        TAP_URL,
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
        headers=HEADERS,
        timeout=timeout,
    )
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))


def main():
    # 1. Inspect Roman pointings parquet
    rp_path = pathlib.Path("./external_inputs/roman_pointings_all.parquet")
    rp = pd.read_parquet(rp_path)
    print("=== ROMAN POINTINGS PARQUET ===")
    print(f"Shape: {rp.shape}")
    print(f"Columns: {list(rp.columns)}")
    print(rp.head(3).to_string())
    if "prog" in rp.columns:
        print(f"Unique programs: {rp['prog'].nunique()}")
    elif "program" in rp.columns:
        print(f"Unique programs: {rp['program'].nunique()}")

    # 2. List matching gaiadr4 tables
    print("\n=== GAIA DR4 RELEVANT TABLES ===")
    tbls = tap_query(
        "SELECT table_name, description FROM tap_schema.tables "
        "WHERE schema_name = 'gaiadr4' AND ("
        "table_name LIKE '%multiple%' OR table_name LIKE '%orbit%' OR "
        "table_name LIKE '%nearest%' OR table_name LIKE '%nss%' OR "
        "table_name LIKE '%resolved%')"
    )
    print(tbls.to_string())
    tbls.to_csv(OUT_DIR / "gaia_dr4_tables.csv", index=False)

    # 3. Inspect columns of target tables
    target_tables = [
        "gaiadr4.nss_multiple_orbits",
        "gaiadr4.nss_multiple_orbits_supp",
        "gaiadr4.resolved_pair_orbit",
        "gaiadr4.nearest_stars_dynamics",
        "gaiadr4.nss_acceleration_astro",
        "gaiadr4.nss_resolved_pair",
    ]
    # Check which exist in tbls
    existing = set(tbls["table_name"].astype(str).tolist())
    schemas = {}
    for t in target_tables:
        if t not in existing:
            print(f"\n[SKIP] Table {t} not found in tap_schema.tables")
            continue
        cols = tap_query(
            f"SELECT column_name, datatype, unit, description "
            f"FROM tap_schema.columns WHERE table_name = '{t}'"
        )
        cnt = tap_query(f"SELECT COUNT(*) AS n FROM {t}")
        n_rows = int(cnt["n"].iloc[0])
        print(f"\n=== {t} (N={n_rows}) ===")
        print(cols[["column_name", "datatype", "unit"]].to_string(index=False))
        schemas[t] = {"n_rows": n_rows, "columns": cols.to_dict(orient="records")}

    with open(OUT_DIR / "gaia_dr4_schemas.json", "w", encoding="utf-8") as fh:
        json.dump(schemas, fh, indent=2)
    print("\nSaved schemas to work/gaia_dr4_schemas.json")


if __name__ == "__main__":
    main()
