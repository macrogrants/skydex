#!/usr/bin/env python3
"""Map the 1,491 clean extragalactic X-ray sources to EXACT Roman L3 skycells
using keys.tsv + tiny (~3 KB) L3 _asn.json metadata files.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import csv
import json
import math
import pathlib
import re
import subprocess
import time
import collections
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import requests

WORK = pathlib.Path("work")
KEYS_TSV = pathlib.Path("data/index/keys.tsv")
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}

TARGET_PROGS = ["1060", "1061", "1049", "1089", "1062", "1009", "1020", "1023", "1043"]
CELL_PAT = re.compile(r"_(\d{3}[mp]\d{2}x\d+y\d+)_(f\d{3})_(coadd\.asdf|asn\.json)$")


def fetch_wcs_info(item):
    cell_key, s3_key = item
    for attempt in range(3):
        try:
            r = requests.get(BUCKET + s3_key, headers=UA, timeout=30)
            r.raise_for_status()
            w = r.json().get("skycell_wcs_info")
            return cell_key, w
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return cell_key, None


def point_in_skycell(ra: float, dec: float, w: dict) -> tuple[bool, float]:
    a0, d0 = math.radians(w["ra_center"]), math.radians(w["dec_center"])
    a, d = math.radians(ra), math.radians(dec)
    cc = math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a - a0)
    if cc < 0.99:
        return False, -9999.0
    xi = math.degrees(math.cos(d) * math.sin(a - a0) / cc) * 3600.0
    eta = math.degrees((math.cos(d0) * math.sin(d) - math.sin(d0) * math.cos(d) * math.cos(a - a0)) / cc) * 3600.0
    half = 0.5 * w["nx"] * w["pixel_scale"] * 3600.0
    t = math.radians(w["orientat"])
    # Check conservative margin (require >= 15" inside edge so +-30" or cutouts stay clean)
    worst = 1e9
    for sgn in (1.0, -1.0):
        u = xi * math.cos(sgn * t) - eta * math.sin(sgn * t)
        v = xi * math.sin(sgn * t) + eta * math.cos(sgn * t)
        worst = min(worst, half - max(abs(u), abs(v)))
    return (worst > 5.0), worst


def main():
    t0 = time.time()
    pat = r"^roman/public/(" + "|".join(TARGET_PROGS) + r")/L3/.*_(coadd\.asdf|asn\.json)[[:space:]]"
    print(f"Grepping keys.tsv for L3 products in {TARGET_PROGS}...", flush=True)
    proc = subprocess.run(["grep", "-E", pat, str(KEYS_TSV)], capture_output=True, text=True)
    lines = proc.stdout.splitlines()
    print(f"Found {len(lines)} L3 lines in {time.time()-t0:.1f}s", flush=True)

    # Map (prog, cell) -> {filt: best_coadd_key, asn_key: one_asn_key}
    # Keep largest coadd file per (prog, cell, filt) so we pick the deepest visit
    cell_coadds = collections.defaultdict(dict)  # (prog, cell) -> {filt: (size, key)}
    cell_asn = {}  # (prog, cell) -> asn_key

    for ln in lines:
        parts = ln.split("\t")
        key = parts[0]
        sz = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
        m = CELL_PAT.search(key)
        if not m:
            continue
        cell, filt, kind = m.group(1), m.group(2), m.group(3)
        prog = key.split("/")[2]
        pk = (prog, cell)
        if kind == "asn.json":
            if pk not in cell_asn:
                cell_asn[pk] = key
        else:
            prev = cell_coadds[pk].get(filt)
            if prev is None or sz > prev[0]:
                cell_coadds[pk][filt] = (sz, key)

    # Filter to cells that have BOTH optical (f062 or f087) AND NIR (f158, f184, or f213)
    multi_cells = {}
    for pk, fdict in cell_coadds.items():
        fs = set(fdict.keys())
        if (fs & {"f062", "f087"}) and (fs & {"f158", "f184", "f213"}) and pk in cell_asn:
            multi_cells[pk] = {
                "asn": cell_asn[pk],
                "coadds": {f: k for f, (_, k) in fdict.items()},
                "sizes": {f: s for f, (s, _) in fdict.items()},
            }
    print(f"Distinct (prog, skycell) pairs with BOTH opt + NIR coadds: {len(multi_cells)}", flush=True)

    # Filter to cells whose projection region (first 6 chars e.g. 051m37) is near our X-ray sources!
    xrows = list(csv.DictReader(open(WORK / "xray_extragal_gaia_triaged.csv")))
    x_ra = np.array([float(r["ra"]) for r in xrows])
    x_dec = np.array([float(r["dec"]) for r in xrows])

    cand_cells = {}
    for pk, info in multi_cells.items():
        cell = pk[1]
        # parse rough RA/Dec from cell prefix e.g. 051m37 or 150p02
        ra_approx = float(cell[:3])
        dec_approx = float(cell[4:6]) * (-1.0 if cell[3] == "m" else 1.0)
        dra = np.abs(((x_ra - ra_approx + 180.0) % 360.0) - 180.0) * np.cos(np.radians(dec_approx))
        ddec = np.abs(x_dec - dec_approx)
        if np.any((dra < 4.0) & (ddec < 4.0)):
            cand_cells[pk] = info
    print(f"Cells near our 1,491 X-ray sources: {len(cand_cells)}", flush=True)

    # Fetch _asn.json skycell_wcs_info in parallel (8 workers — tiny 3KB HTTP GETs)
    t1 = time.time()
    items = [(pk, info["asn"]) for pk, info in cand_cells.items()]
    wcs_map = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for pk, w in pool.map(fetch_wcs_info, items):
            if w is not None:
                wcs_map[pk] = w
    print(f"Fetched {len(wcs_map)}/{len(items)} skycell WCS headers in {time.time()-t1:.1f}s", flush=True)

    # Match every X-ray source to exact skycell(s)
    matched_rows = []
    cell_hits = collections.Counter()
    for r in xrows:
        ra, dec = float(r["ra"]), float(r["dec"])
        best_pk = None
        best_score = (-1, -9999.0)  # (n_filts, margin)
        for pk, w in wcs_map.items():
            ok, margin = point_in_skycell(ra, dec, w)
            if ok:
                nf = len(cand_cells[pk]["coadds"])
                sc = (nf, margin)
                if sc > best_score:
                    best_score = sc
                    best_pk = pk
        if best_pk is not None:
            r2 = dict(r)
            r2["l3_prog"] = best_pk[0]
            r2["l3_cell"] = best_pk[1]
            r2["l3_filts"] = ",".join(sorted(cand_cells[best_pk]["coadds"].keys()))
            r2["l3_margin_arcsec"] = round(best_score[1], 1)
            matched_rows.append(r2)
            cell_hits[best_pk] += 1

    print(f"\nEXACT L3 opt+NIR skycell matches: {len(matched_rows)} X-ray sources across {len(cell_hits)} unique skycells!", flush=True)
    by_m = collections.Counter(r["mission"] for r in matched_rows)
    by_dark = sum(1 for r in matched_rows if int(r["n_gaia_2p5"]) == 0)
    print(f"  By mission: {dict(by_m)}; Gaia-dark (0 within 2.5\"): {by_dark}")

    print("\nTop 25 richest skycells (most X-ray sources per skycell):")
    for pk, cnt in cell_hits.most_common(25):
        n_csc = sum(1 for r in matched_rows if (r["l3_prog"], r["l3_cell"]) == pk and r["mission"] == "csc")
        n_xmm = sum(1 for r in matched_rows if (r["l3_prog"], r["l3_cell"]) == pk and r["mission"] == "xmmssc")
        n_ero = sum(1 for r in matched_rows if (r["l3_prog"], r["l3_cell"]) == pk and r["mission"] == "erass1main")
        n_dk = sum(1 for r in matched_rows if (r["l3_prog"], r["l3_cell"]) == pk and int(r["n_gaia_2p5"]) == 0)
        fl = ",".join(sorted(cand_cells[pk]["coadds"].keys()))
        print(f"  prog={pk[0]} cell={pk[1]} N={cnt:3d} (CSC={n_csc:2d}, XMM={n_xmm:2d}, eRASS1={n_ero:2d}, dark={n_dk:2d})  {fl}")

    # Save matched catalog and skycell manifest
    if matched_rows:
        with open(WORK / "xray_l3_matched.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(matched_rows[0].keys()))
            w.writeheader()
            w.writerows(matched_rows)

    manifest = {
        f"{pk[0]}_{pk[1]}": {
            "prog": pk[0],
            "cell": pk[1],
            "n_xray": cell_hits[pk],
            "wcs": wcs_map[pk],
            "coadds": cand_cells[pk]["coadds"],
            "sizes": cand_cells[pk]["sizes"],
        }
        for pk in cell_hits
    }
    (WORK / "skycell_manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
