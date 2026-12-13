#!/usr/bin/env python3
"""Query HEASARC xamin TAP for Chandra CSC, XMM-Newton 5XMM-DR15 (xmmssc),
and eROSITA eRASS1 (erass1main) across all Roman Space Telescope WFI imaging fields.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import csv
import io
import json
import math
import pathlib
import sys
import time
import numpy as np
import requests
from astropy.coordinates import SkyCoord
from astropy.io.votable import parse_single_table
import astropy.units as u

WORK = pathlib.Path("work")
FIELDS_JSON = WORK / "roman_fields.json"
TAP_URL = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"
UA = {"User-Agent": "roman-agy-research/1.0"}


def tap_query(adql: str, timeout: int = 60, retries: int = 3):
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(
                TAP_URL,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "votable", "QUERY": adql},
                headers=UA,
                timeout=timeout,
            )
            r.raise_for_status()
            tbl = parse_single_table(io.BytesIO(r.content)).to_table()
            return tbl
        except Exception as exc:
            last_err = exc
            time.sleep(2.0 * attempt)
    raise RuntimeError(f"TAP query failed after {retries} tries: {last_err}")


def box_clause(ra: float, dec: float, rad_deg: float) -> str:
    dec_lo = max(-90.0, dec - rad_deg)
    dec_hi = min(90.0, dec + rad_deg)
    cosd = max(0.05, math.cos(math.radians(min(87.0, abs(dec)))))
    dra = rad_deg / cosd
    if dra >= 180.0:
        return f"(dec BETWEEN {dec_lo:.4f} AND {dec_hi:.4f})"
    ra_lo = ra - dra
    ra_hi = ra + dra
    if ra_lo < 0.0:
        return f"(dec BETWEEN {dec_lo:.4f} AND {dec_hi:.4f} AND (ra >= {ra_lo+360.0:.4f} OR ra <= {ra_hi:.4f}))"
    if ra_hi > 360.0:
        return f"(dec BETWEEN {dec_lo:.4f} AND {dec_hi:.4f} AND (ra >= {ra_lo:.4f} OR ra <= {ra_hi-360.0:.4f}))"
    return f"(dec BETWEEN {dec_lo:.4f} AND {dec_hi:.4f} AND ra BETWEEN {ra_lo:.4f} AND {ra_hi:.4f})"


def safe_float(v):
    try:
        if np.ma.is_masked(v):
            return None
        f = float(v)
        return None if (math.isnan(f) or math.isinf(f)) else f
    except Exception:
        return None


def main():
    fields = json.loads(FIELDS_JSON.read_text())
    # Keep all fields (we can tag extragalactic |b|>=15 later)
    print(f"Loaded {len(fields)} Roman imaging fields.", flush=True)

    # Deduplicate overlapping search circles slightly? No, batching 8 fields per TAP query is super fast.
    specs = [
        (
            "csc",
            "name, ra, dec, error_ellipse_r0, error_ellipse_r1, significance, b_flux_ap, h_flux_ap, m_flux_ap, s_flux_ap, extent_flag, conf_flag, b_var_inter_prob",
            "significance >= 5.0 AND error_ellipse_r0 <= 4.0",
            fields,
        ),
        (
            "xmmssc",
            "name, ra, dec, error_radius, ep_det_ml, sum_flag, ep_flux, ep_flux_error, ep_hr1, ep_hr2, ep_hr3, ep_hr4, extent",
            "ep_det_ml >= 15.0 AND sum_flag <= 1 AND error_radius <= 3.5",
            fields,
        ),
        (
            "erass1main",
            "name, ra, dec, error_radius, b0_detect_likelihood, b1_flux, b1_flux_error, p1_flux, p2_flux, p3_flux, p4_flux, p5_flux, source_extent, extent_likelihood",
            "b0_detect_likelihood >= 10.0 AND error_radius <= 8.0",
            [f for f in fields if f["gal_l"] >= 175.0 or f["gal_l"] <= 5.0],
        ),
    ]

    all_rows = []
    batch_size = 8

    for tbl_name, cols, extra_where, flist in specs:
        out_raw = WORK / f"raw_{tbl_name}.csv"
        rows_tbl = []
        print(f"\n--- Querying {tbl_name} across {len(flist)} fields ---", flush=True)
        for i in range(0, len(flist), batch_size):
            batch = flist[i : i + batch_size]
            or_clause = " OR ".join(box_clause(f["ra"], f["dec"], f["rad_deg"]) for f in batch)
            adql = f"SELECT {cols} FROM {tbl_name} WHERE ({or_clause}) AND ({extra_where})"
            t0 = time.time()
            try:
                t = tap_query(adql, timeout=90)
                dt = time.time() - t0
                print(f"  batch {i//batch_size + 1}/{(len(flist)+batch_size-1)//batch_size}: {len(t)} rows ({dt:.1f}s)", flush=True)
            except Exception as exc:
                print(f"  batch {i//batch_size + 1} FAILED ({exc}); retrying field-by-field", flush=True)
                for f in batch:
                    adql1 = f"SELECT {cols} FROM {tbl_name} WHERE {box_clause(f['ra'], f['dec'], f['rad_deg'])} AND ({extra_where})"
                    try:
                        t1 = tap_query(adql1, timeout=60)
                        for row in t1:
                            rows_tbl.append({c: ("" if np.ma.is_masked(row[c]) else str(row[c]).strip()) for c in t1.colnames})
                    except Exception as exc1:
                        print(f"    field {f['field_id']} FAILED: {exc1}", flush=True)
                continue

            for row in t:
                rows_tbl.append({c: ("" if np.ma.is_masked(row[c]) else str(row[c]).strip()) for c in t.colnames})

        # Deduplicate by name (especially xmmssc which has multi-obs rows per source)
        dedup = {}
        for r in rows_tbl:
            nm = r["name"]
            if nm not in dedup:
                dedup[nm] = r
            else:
                # keep smaller error_radius or higher det_ml
                if tbl_name == "xmmssc":
                    e_new = safe_float(r.get("error_radius")) or 99.0
                    e_old = safe_float(dedup[nm].get("error_radius")) or 99.0
                    if e_new < e_old:
                        dedup[nm] = r
        rows_unique = list(dedup.values())
        print(f"  {tbl_name}: {len(rows_tbl)} raw rows -> {len(rows_unique)} unique sources", flush=True)

        if rows_unique:
            with open(out_raw, "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows_unique[0].keys()))
                w.writeheader()
                w.writerows(rows_unique)

        # Normalize into unified catalog
        for r in rows_unique:
            ra = safe_float(r.get("ra"))
            dec = safe_float(r.get("dec"))
            if ra is None or dec is None:
                continue
            if tbl_name == "csc":
                # error_ellipse_r0 is 95% semi-major axis; 1-sigma approx r0 / 2.4477
                r95 = safe_float(r.get("error_ellipse_r0"))
                pos_err_1s = round(r95 / 2.4477, 3) if r95 is not None else 1.5
                flux = safe_float(r.get("b_flux_ap"))
                fh = safe_float(r.get("h_flux_ap"))
                fs = safe_float(r.get("s_flux_ap"))
                hr = round((fh - fs) / (fh + fs), 3) if (fh is not None and fs is not None and (fh + fs) > 0) else None
                sig = safe_float(r.get("significance"))
                ext = r.get("extent_flag", "")
            elif tbl_name == "xmmssc":
                pos_err_1s = safe_float(r.get("error_radius"))
                flux = safe_float(r.get("ep_flux"))
                hr = safe_float(r.get("ep_hr2"))
                sig = safe_float(r.get("ep_det_ml"))
                ext = r.get("extent", "")
            else:  # erass1main
                pos_err_1s = safe_float(r.get("error_radius"))
                flux = safe_float(r.get("b1_flux"))
                p1 = safe_float(r.get("p1_flux")) or 0.0
                p2 = safe_float(r.get("p2_flux")) or 0.0
                p3 = safe_float(r.get("p3_flux")) or 0.0
                p4 = safe_float(r.get("p4_flux")) or 0.0
                hr = round((p3 + p4 - p1 - p2) / (p1 + p2 + p3 + p4), 3) if (p1 + p2 + p3 + p4) > 0 else None
                sig = safe_float(r.get("b0_detect_likelihood"))
                ext = r.get("source_extent", "")
            all_rows.append({
                "mission": tbl_name,
                "name": r["name"],
                "ra": ra,
                "dec": dec,
                "pos_err_1sig": pos_err_1s,
                "flux_cgs": flux,
                "hr": hr,
                "sig_or_ml": sig,
                "ext": ext,
            })

    # Assign nearest Roman field & galactic coordinates
    print(f"\nTotal normalized X-ray rows before cross-mission merge: {len(all_rows)}", flush=True)
    sc_all = SkyCoord([r["ra"] for r in all_rows] * u.deg, [r["dec"] for r in all_rows] * u.deg)
    gal = sc_all.galactic
    f_sc = SkyCoord([f["ra"] for f in fields] * u.deg, [f["dec"] for f in fields] * u.deg)
    idx, sep2d, _ = sc_all.match_to_catalog_sky(f_sc)

    in_roman = []
    for i, r in enumerate(all_rows):
        fi = int(idx[i])
        f = fields[fi]
        if sep2d[i].deg <= f["rad_deg"]:
            r["gal_l"] = round(float(gal[i].l.deg), 3)
            r["gal_b"] = round(float(gal[i].b.deg), 3)
            r["field_id"] = f["field_id"]
            r["roman_progs"] = f["progs"]
            r["roman_filts"] = f["filts"]
            r["roman_n_filts"] = f["n_filts"]
            in_roman.append(r)

    print(f"Within exact Roman field circles: {len(in_roman)}", flush=True)
    out_csv = WORK / "xray_roman_all_raw.csv"
    if in_roman:
        with open(out_csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(in_roman[0].keys()))
            w.writeheader()
            w.writerows(in_roman)

    # Summary by mission & Galactic latitude
    from collections import Counter
    c_all = Counter(r["mission"] for r in in_roman)
    c_hi = Counter(r["mission"] for r in in_roman if abs(r["gal_b"]) >= 15.0)
    c_hi_multi = Counter(r["mission"] for r in in_roman if abs(r["gal_b"]) >= 15.0 and r["roman_n_filts"] >= 2)
    print("By mission (all Roman fields):", dict(c_all))
    print("By mission (|b|>=15 deg):", dict(c_hi))
    print("By mission (|b|>=15 deg & >=2 Roman filters):", dict(c_hi_multi))


if __name__ == "__main__":
    main()
