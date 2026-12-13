#!/usr/bin/env python3
"""01a_verify_skycell_grid.py: Calibrate and verify exact skycell WCS geometry across all 15 high-b multi-band regions."""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import json
import math
import pathlib
import re
import subprocess
import pandas as pd
import requests

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
OUT_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}

HIGH_B_REGIONS = {
    "048m38": "F1_1060_Fornax",
    "052m38": "F1_1060_Fornax",
    "075m57": "F2_1009_South",
    "162p72": "F3_1009_UMa",
    "171p72": "F3_1009_UMa",
    "205p50": "F4_1023_CVn",
    "209p50": "F4_1023_CVn",
    "220p53": "F5_1023_Boo",
    "238p53": "F6_1009_Draco1",
    "240p57": "F6_1009_Draco1",
    "243p53": "F7_1009_Draco2",
    "245p57": "F7_1009_Draco2",
    "248p53": "F7_1009_Draco2",
    "253p34": "F8_1009_1093_1052_Her",
    "256p34": "F8_1009_1093_1052_Her",
}

def inv_tan(xi_deg: float, eta_deg: float, ra0: float, dec0: float) -> tuple[float, float]:
    x, y = math.radians(xi_deg), math.radians(eta_deg)
    a0, d0 = math.radians(ra0), math.radians(dec0)
    rho = math.hypot(x, y)
    if rho == 0.0:
        return ra0, dec0
    c = math.atan(rho)
    sin_c, cos_c = math.sin(c), math.cos(c)
    dec = math.asin(cos_c * math.sin(d0) + (y * sin_c * math.cos(d0)) / rho)
    ra = a0 + math.atan2(x * sin_c, rho * math.cos(d0) * cos_c - y * math.sin(d0) * sin_c)
    return math.degrees(ra) % 360.0, math.degrees(dec)

pat_l4 = re.compile(r"^(roman/public/(\d{4})/L4/r\d+_p_(v\d+)_((\d{3}[pm]\d{2})x(\d+)y(\d+))_([a-z0-9]+)_cat\.parquet)\t")
skycells = {}

for prog in ["1009", "1093", "1023", "1060"]:
    out_l4 = subprocess.check_output(
        ["grep", "-E", f"^roman/public/{prog}/L4/r.*_p_v.*_cat\\.parquet", str(PROJECT_ROOT / "data/index/keys.tsv")],
        text=True,
    )
    for ln in out_l4.splitlines():
        m = pat_l4.match(ln)
        if not m:
            continue
        key, pr, vis, sc, reg, xs, ys, fl = m.groups()
        if reg not in HIGH_B_REGIONS:
            continue
        rec = skycells.setdefault(sc, {
            "skycell": sc, "region": reg, "field": HIGH_B_REGIONS[reg],
            "xi": int(xs), "yi": int(ys), "filters": {}, "progs": set(),
            "sample_asn": key.replace("/L4/", "/L3/").replace("_cat.parquet", "_asn.json"),
        })
        rec["progs"].add(pr)
        rec["filters"].setdefault(fl, []).append((pr, vis, key))

sc_3f = {k: v for k, v in skycells.items() if len(v["filters"]) >= 3}
print(f"Total high-b skycells: {len(skycells)}, >=3 filters: {len(sc_3f)}")

# Fetch the actual skycell_wcs_info from 1 _asn.json for EVERY one of the 3,450 skycells!
# Using 8 threads to stpubdata.s3.amazonaws.com (AGENTS_COMMON line 70: up to 10 threads to Roman public bucket is fine)
# 3,450 tiny 2KB JSONs / 8 threads takes ~25s and eliminates ANY assumption about ref=None vs ref=0002!
session_local = __import__("threading").local()

def fetch_wcs_one(item: tuple[str, dict]) -> tuple[str, dict]:
    sc, rec = item
    if not hasattr(session_local, "sess"):
        s = requests.Session()
        s.headers.update(UA)
        session_local.sess = s
    r = session_local.sess.get(BUCKET + rec["sample_asn"], timeout=45)
    r.raise_for_status()
    w = r.json()["skycell_wcs_info"]
    return sc, w

print("Fetching exact skycell_wcs_info from asn.json for all 3,450 multi-band skycells...")
wcs_map = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    for i, (sc, w) in enumerate(ex.map(fetch_wcs_one, sorted(sc_3f.items())), 1):
        wcs_map[sc] = w
        if i % 700 == 0:
            print(f"  fetched {i}/{len(sc_3f)} skycell WCS headers...", flush=True)

sc_records = []
max_self_err_as = 0.0
for sc, rec in sorted(sc_3f.items()):
    w = wcs_map[sc]
    ra0, dec0 = float(w["ra_projection_center"]), float(w["dec_projection_center"])
    x0, y0 = float(w["x0_projection"]), float(w["y0_projection"])
    sc_deg = float(w["pixel_scale"])
    nx, ny = int(w["nx"]), int(w["ny"])
    # Determine exact x-parity directly from the file's own center -> (nx-1)/2 check (same as coverage.py _roman_cell_pixel)
    mid_x, mid_y = (nx - 1) / 2.0, (ny - 1) / 2.0
    ra_t_east, dec_t = inv_tan((mid_x - x0) * sc_deg, (mid_y - y0) * sc_deg, ra0, dec0)
    ra_t_west, _     = inv_tan((x0 - mid_x) * sc_deg, (mid_y - y0) * sc_deg, ra0, dec0)
    e_east = math.hypot(((ra_t_east - w["ra_center"] + 180) % 360 - 180) * math.cos(math.radians(w["dec_center"])), dec_t - w["dec_center"]) * 3600.0
    e_west = math.hypot(((ra_t_west - w["ra_center"] + 180) % 360 - 180) * math.cos(math.radians(w["dec_center"])), dec_t - w["dec_center"]) * 3600.0
    if e_west <= e_east:
        par_x = -1  # xi_deg = (x0 - px) * sc_deg
        max_self_err_as = max(max_self_err_as, e_west)
    else:
        par_x = +1  # xi_deg = (px - x0) * sc_deg
        max_self_err_as = max(max_self_err_as, e_east)

    corners = []
    for px, py in ((0.0, 0.0), (nx - 1.0, 0.0), (nx - 1.0, ny - 1.0), (0.0, ny - 1.0)):
        xi_d = ((x0 - px) if par_x == -1 else (px - x0)) * sc_deg
        eta_d = (py - y0) * sc_deg
        corners.append(inv_tan(xi_d, eta_d, ra0, dec0))
    ras = [c[0] for c in corners]
    decs = [c[1] for c in corners]
    sc_records.append({
        "skycell": sc,
        "region": rec["region"],
        "field": rec["field"],
        "ra0": ra0,
        "dec0": dec0,
        "x0_proj": x0,
        "y0_proj": y0,
        "scale": sc_deg,
        "nx": nx,
        "ny": ny,
        "par_x": par_x,
        "ra_center": round(float(w["ra_center"]), 6),
        "dec_center": round(float(w["dec_center"]), 6),
        "ra_min": round(min(ras), 6),
        "ra_max": round(max(ras), 6),
        "dec_min": round(min(decs), 6),
        "dec_max": round(max(decs), 6),
        "n_filters": len(rec["filters"]),
        "filters": sorted(rec["filters"].keys()),
        "progs": sorted(rec["progs"]),
        "l4_by_filter": {fl: sorted(v) for fl, v in rec["filters"].items()},
    })

print(f"Verified ALL {len(sc_records)} skycell WCS headers directly! Max self-consistency error = {max_self_err_as:.6f} arcsec!")
(OUT_DIR / "skycells_multiband.json").write_text(json.dumps(sc_records))

df_sc = pd.DataFrame(sc_records)
for fld, g in df_sc.groupby("field"):
    # Note: some skycells with old vs new naming might overlap on the same sky! Check unique centers rounded to 0.01 deg
    uniq_pos = len(set(zip(g["ra_center"].round(2), g["dec_center"].round(2))))
    area_deg2 = uniq_pos * (4800 * 0.055 / 3600.0) ** 2
    print(f"  {fld:22s}: n_sc_names={len(g):3d} (uniq_cells={uniq_pos:3d}, ~{area_deg2:4.2f} deg2) | RA=[{g['ra_min'].min():7.3f}, {g['ra_max'].max():7.3f}] Dec=[{g['dec_min'].min():+7.3f}, {g['dec_max'].max():+7.3f}]")
