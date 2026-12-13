#!/usr/bin/env python3
"""Step 01: Build exact L3 sky-cell inventory across target high-latitude multi-band Roman fields.

Inspects `data/index/keys.tsv` and `work/transients/followup/CT1_third_roman_visits.csv` (read-only),
verifies current-scheme (`vparity == -1`) sky-cell WCS geometry via lightweight `_asn.json` metadata
fetches (at most 8 concurrent requests to the Roman S3 bucket; zero pixel arrays read), and records:
  - `agy/gal_lsb_ring/work/inventory/l3_coadds_new.parquet`
  - `agy/gal_lsb_ring/work/inventory/fields_summary.csv`
  - `agy/gal_lsb_ring/work/inventory/program_level_audit.json` (including L2-only WFSC programs 1052 & 1036)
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

import concurrent.futures
import json
import math
import pathlib
import re
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import requests
from astropy.coordinates import SkyCoord
import astropy.units as u

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import GENERIC_UA, ROMAN_BUCKET_URL, KEYS_TSV, VISIT_INDEX_CSV, wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work" / "inventory"
WORK_DIR.mkdir(parents=True, exist_ok=True)

TARGET_PROGRAMS = [1060, 1009, 1093, 1052, 1023, 1036, 1049, 1062, 1084]

# Low-Galactic-latitude (|b| < 25 deg) or single-band-only projection regions excluded from extragalactic multi-band search
# (118m12, 121m09, 121m12 in 1009 are at b~+10 deg; 087p15, 090p15 in 1093 are at b~-5 deg;
#  southern 051m65..094m53 in 1023 have F146 ONLY with zero multi-band coverage).
EXCLUDED_LOWLAT_PROJS = {"118m12", "121m09", "121m12", "087p15", "090p15"}

PAT_L3 = re.compile(r"^roman/public/(\d{4})/L3/r\d{5}_p_v(\d+)_((\d{3}[mp]\d{2})x(\d+)y(\d+))_(f\d{3})_(asn\.json|coadd\.asdf)$")


def fetch_asn_json(session: requests.Session, key: str) -> dict | None:
    url = ROMAN_BUCKET_URL + key.lstrip("/")
    for attempt in range(4):
        try:
            r = session.get(url, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 404:
                return None
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return None


def main() -> None:
    wait_for_load_gate(25.5, label="01_inventory")
    t0 = time.time()

    vdf = pd.read_csv(VISIT_INDEX_CSV, low_memory=False)
    audit: dict[str, dict] = {}

    all_coadd_rows = []
    for prog in TARGET_PROGRAMS:
        vsub = vdf[vdf["prog"] == prog]
        exp_types = sorted(vsub["exposure_type"].dropna().unique().tolist()) if len(vsub) else []
        proc = subprocess.run(
            ["grep", "-E", f"^roman/public/{prog:04d}/L3/.*_(asn\\.json|coadd\\.asdf)\t", str(KEYS_TSV)],
            capture_output=True,
            text=True,
        )
        lines = proc.stdout.splitlines()
        coadd_sizes: dict[str, tuple[str, int]] = {}
        asn_keys: list[tuple] = []
        for ln in lines:
            parts = ln.split("\t")
            k = parts[0]
            ts = parts[1] if len(parts) > 1 else ""
            sz = int(parts[2]) if len(parts) > 2 else 0
            m = PAT_L3.match(k)
            if not m:
                continue
            _, visit, cell, proj, ix_s, iy_s, filt, kind = m.groups()
            if kind == "coadd.asdf":
                coadd_sizes[k] = (ts, sz)
            else:
                asn_keys.append((prog, visit, cell, proj, int(ix_s), int(iy_s), filt, k))

        audit[str(prog)] = {
            "prog": prog,
            "n_visit_rows": int(len(vsub)),
            "exposure_types": exp_types,
            "n_l3_asn_total": len(asn_keys),
            "n_l3_coadd_total": len(coadd_sizes),
        }
        print(f"[inventory] prog {prog}: exposure_types={exp_types}, L3 coadds={len(coadd_sizes)}", flush=True)

        for prog_i, visit, cell, proj, ix, iy, filt, akey in asn_keys:
            if proj in EXCLUDED_LOWLAT_PROJS:
                continue
            ckey = akey.replace("_asn.json", "_coadd.asdf")
            ts, sz = coadd_sizes.get(ckey, ("", 0))
            if sz <= 0:
                continue
            all_coadd_rows.append({
                "prog": prog_i,
                "visit": visit,
                "cell": cell,
                "proj": proj,
                "ix": ix,
                "iy": iy,
                "filt": filt,
                "asn_key": akey,
                "coadd_key": ckey,
                "modified": ts,
                "size_bytes": sz,
            })

    df = pd.DataFrame(all_coadd_rows)
    print(f"[inventory] high-lat candidate L3 coadd rows: {len(df)}", flush=True)

    # Filter out single-filter-only projection regions (e.g. 1023 southern F146-only survey tiles)
    proj_filts = df.groupby(["prog", "proj"])["filt"].nunique().reset_index().rename(columns={"filt": "n_proj_filts"})
    df = df.merge(proj_filts, on=["prog", "proj"], how="left")
    single_band = df[df["n_proj_filts"] < 2][["prog", "proj"]].drop_duplicates()
    for r in single_band.itertuples():
        print(f"[inventory] excluding single-band-only (prog={r.prog}, proj={r.proj})", flush=True)
    df = df[df["n_proj_filts"] >= 2].reset_index(drop=True)
    print(f"[inventory] multi-band high-lat L3 coadd rows: {len(df)} across {df[['prog','cell']].drop_duplicates().shape[0]} (prog,cell) pairs", flush=True)

    # Fetch 1 representative _asn.json per unique (prog, cell) AND 1 per unique (prog, visit, proj)
    # to confirm vparity == -1 and exact TAN WCS parameters.
    rep_cells = df.sort_values("size_bytes", ascending=False).drop_duplicates(["prog", "cell"])
    rep_visits = df.sort_values("size_bytes", ascending=False).drop_duplicates(["prog", "visit", "proj"])
    to_fetch = pd.concat([rep_cells[["asn_key"]], rep_visits[["asn_key"]]]).drop_duplicates()["asn_key"].tolist()
    print(f"[inventory] fetching {len(to_fetch)} lightweight _asn.json headers (8 I/O threads)...", flush=True)

    sess = requests.Session()
    sess.headers["User-Agent"] = GENERIC_UA
    asn_cache: dict[str, dict] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_asn_json, sess, k): k for k in to_fetch}
        for i, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            k = futs[fut]
            res = fut.result()
            if res is not None:
                asn_cache[k] = res
            if i % 1000 == 0:
                print(f"  fetched {i}/{len(to_fetch)} _asn.json...", flush=True)

    # Map WCS and vparity by (prog, cell) and verify visit-level vparity consistency
    cell_wcs: dict[tuple[int, str], dict] = {}
    for r in rep_cells.itertuples():
        j = asn_cache.get(r.asn_key)
        if not j or "skycell_wcs_info" not in j:
            continue
        w = j["skycell_wcs_info"]
        x0_exp = (50 - r.ix) * 4800 + 2499.5
        y0_exp = (50 - r.iy) * 4800 + 2499.5
        is_new = (
            w.get("vparity") == -1
            and abs(float(w["x0_projection"]) - x0_exp) < 1.0
            and abs(float(w["y0_projection"]) - y0_exp) < 1.0
        )
        if is_new:
            cell_wcs[(int(r.prog), str(r.cell))] = {
                "ra_center": float(w["ra_center"]),
                "dec_center": float(w["dec_center"]),
                "ra_proj": float(w["ra_projection_center"]),
                "dec_proj": float(w["dec_projection_center"]),
                "x0": float(w["x0_projection"]),
                "y0": float(w["y0_projection"]),
                "pixel_scale": float(w["pixel_scale"]),
                "orientat": float(w["orientat"]),
                "vparity": int(w.get("vparity", 0)),
            }

    visit_vparity: dict[tuple[int, str, str], bool] = {}
    visit_nmem_est: dict[tuple[int, str, str], int] = {}
    for r in rep_visits.itertuples():
        j = asn_cache.get(r.asn_key)
        if not j or "skycell_wcs_info" not in j:
            continue
        w = j["skycell_wcs_info"]
        visit_vparity[(int(r.prog), str(r.visit), str(r.proj))] = (w.get("vparity") == -1)
        visit_nmem_est[(int(r.prog), str(r.visit), str(r.proj))] = len(j.get("products", [{}])[0].get("members", []))

    keep_rows = []
    for r in df.itertuples():
        cw = cell_wcs.get((int(r.prog), str(r.cell)))
        if cw is None:
            continue
        if not visit_vparity.get((int(r.prog), str(r.visit), str(r.proj)), False):
            continue
        d = {
            "prog": int(r.prog),
            "visit": str(r.visit),
            "cell": str(r.cell),
            "proj": str(r.proj),
            "ix": int(r.ix),
            "iy": int(r.iy),
            "filt": str(r.filt),
            "asn_key": str(r.asn_key),
            "coadd_key": str(r.coadd_key),
            "size_bytes": int(r.size_bytes),
            "nmem_rep": int(visit_nmem_est.get((int(r.prog), str(r.visit), str(r.proj)), 1)),
        }
        d.update(cw)
        keep_rows.append(d)

    ndf = pd.DataFrame(keep_rows)

    # Assign clean physical field tags grouping contiguous projection tiles
    def assign_field_tag(prog: int, proj: str) -> str:
        if prog == 1060:
            return "F1060_Fornax"
        if prog == 1009:
            if proj == "075m57":
                return "F1009_075m57"
            if proj in ("162p72", "171p72"):
                return "F1009_165p72"
            if proj in ("238p53", "240p57"):
                return "F1009_239p55"
            if proj in ("243p53", "245p57", "248p53"):
                return "F1009_245p55"
            if proj in ("253p34", "256p34"):
                return "F1009_255p34"
        if prog == 1093:
            return "F1093_255p34"
        if prog == 1023:
            if proj in ("205p50", "209p50"):
                return "F1023_207p50"
            if proj == "220p53":
                return "F1023_220p54"
        if prog == 1049:
            return "F1049_COSMOS"
        if prog == 1062:
            return "F1062_EDFS"
        if prog == 1084:
            return "F1084_NEP"
        return f"F{prog}_{proj}"

    ndf["field_tag"] = [assign_field_tag(p, pr) for p, pr in zip(ndf["prog"], ndf["proj"])]
    ndf.to_parquet(WORK_DIR / "l3_coadds_new.parquet", index=False)

    # Summarise fields
    sum_rows = []
    for ftag, g in ndf.groupby("field_tag"):
        ra_med = float(g["ra_center"].median())
        dec_med = float(g["dec_center"].median())
        sc = SkyCoord(ra_med * u.deg, dec_med * u.deg)
        filts = sorted(g["filt"].unique().tolist())
        u_cells = g["cell"].nunique()
        # Non-empty F158 (or F146) cells with size >= 3 MB
        det_f = "f158" if "f158" in filts else ("f146" if "f146" in filts else filts[-1])
        g_det = g[(g["filt"] == det_f) & (g["size_bytes"] >= 3_000_000)]
        sum_rows.append({
            "field_tag": ftag,
            "prog": int(g["prog"].iloc[0]),
            "projs": ";".join(sorted(g["proj"].unique())),
            "ra_deg": round(ra_med, 3),
            "dec_deg": round(dec_med, 3),
            "gal_l_deg": round(float(sc.galactic.l.deg), 2),
            "gal_b_deg": round(float(sc.galactic.b.deg), 2),
            "n_filters": len(filts),
            "filters": ",".join(filts),
            "det_filt": det_f,
            "n_unique_cells": int(u_cells),
            "n_det_cells_3mb": int(g_det["cell"].nunique()),
            "n_det_coadds_3mb": int(len(g_det)),
            "n_total_coadds": int(len(g)),
            "approx_grid_area_deg2": round(int(g_det["cell"].nunique()) * (4800 * 0.055 / 3600.0) ** 2, 3),
        })
    sdf = pd.DataFrame(sum_rows).sort_values(["prog", "field_tag"]).reset_index(drop=True)
    sdf.to_csv(WORK_DIR / "fields_summary.csv", index=False)
    (WORK_DIR / "program_level_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")

    print("\n=== CURRENT-SCHEME (vparity=-1) HIGH-LATITUDE MULTI-BAND L3 FIELDS ===", flush=True)
    print(sdf.to_string(index=False), flush=True)
    print(f"[inventory] Completed in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
