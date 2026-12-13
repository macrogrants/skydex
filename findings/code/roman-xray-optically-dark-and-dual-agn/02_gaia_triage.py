#!/usr/bin/env python3
"""Filter unique extragalactic X-ray sources to clean high-latitude multi-band
Roman fields (excluding Orion, LMC/SMC, M13 globular cluster), then cross-match
with ESA Gaia DR3/DR4 TAP to identify:
  - Channel 2 candidates (ZERO Gaia source within 2.5", pos_err <= 2.5")
  - Channel 1 candidates (pos_err <= 2.5" in multi-band F062+NIR fields)
  - Blind positive controls (known bright X-ray AGN in COSMOS/EDFS/Fornax/etc.)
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
import time
import collections
import numpy as np
import requests
from astropy.coordinates import SkyCoord
from astropy.io.votable import parse_single_table
import astropy.units as u

WORK = pathlib.Path("work")
UA = {"User-Agent": "roman-agy-research/1.0"}
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

# Exclude known dense stellar/Magellanic/nebular targets that happen to have |b|>=15:
# - Orion Nebula (F52: RA~83.8, Dec~-5.3)
# - LMC (RA 68-86, Dec -72 to -65) & SMC (RA 10-18, Dec -74 to -69)
# - M13 globular cluster (RA 250.42, Dec +36.46, r<0.3 deg)
def is_clean_extragalactic(ra: float, dec: float, gal_b: float) -> bool:
    if abs(gal_b) < 20.0:
        return False
    # Orion
    if 80.0 <= ra <= 87.0 and -8.0 <= dec <= -2.0:
        return False
    # LMC
    if 65.0 <= ra <= 90.0 and -73.0 <= dec <= -64.0:
        return False
    # SMC
    if 5.0 <= ra <= 22.0 and -75.0 <= dec <= -69.0:
        return False
    # M13 core
    if abs(ra - 250.423) < 0.35 and abs(dec - 36.460) < 0.35:
        return False
    # NGC 300 (F110, RA=13.72, Dec=-37.68) & NGC 1316 (F66, RA=50.67, Dec=-37.21) & NGC 1433 (RA=55.51, Dec=-47.22)
    # Note: nearby galaxies are GREAT for ULX/offset AGN, and their outskirts are clean extragalactic!
    return True


def has_optical_and_nir(filts_str: str) -> bool:
    fs = set(filts_str.lower().split(","))
    has_opt = ("f062" in fs) or ("f087" in fs)
    has_nir = bool(fs & {"f158", "f184", "f213"})
    return has_opt and has_nir


def query_gaia_boxes(sources: list[dict], radius_arcsec: float = 3.0) -> dict[str, list[dict]]:
    """Query ESA Gaia DR3 (or DR4) in field-level boxes and cross-match locally."""
    # Group sources by field_id
    by_field = collections.defaultdict(list)
    for s in sources:
        by_field[s["field_id"]].append(s)

    matches = {s["name"]: [] for s in sources}
    for fid, slist in sorted(by_field.items(), key=lambda kv: -len(kv[1])):
        ras = [float(s["ra"]) for s in slist]
        decs = [float(s["dec"]) for s in slist]
        ra_min, ra_max = min(ras) - 0.02, max(ras) + 0.02
        dec_min, dec_max = min(decs) - 0.02, max(decs) + 0.02
        if ra_max - ra_min > 5.0:
            # skip wraparound edge case by individual query if needed
            continue
        adql = (
            "SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
            "ruwe, pmra, pmdec, parallax, parallax_error "
            "FROM gaiadr3.gaia_source "
            f"WHERE ra BETWEEN {ra_min:.5f} AND {ra_max:.5f} "
            f"AND dec BETWEEN {dec_min:.5f} AND {dec_max:.5f}"
        )
        t0 = time.time()
        try:
            r = requests.post(
                GAIA_TAP,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                headers=UA,
                timeout=60,
            )
            r.raise_for_status()
            g_rows = list(csv.DictReader(io.StringIO(r.text)))
            print(f"  Gaia {fid} ({len(slist)} X-ray): {len(g_rows)} Gaia stars ({time.time()-t0:.1f}s)", flush=True)
        except Exception as exc:
            print(f"  Gaia {fid} FAILED: {exc}", flush=True)
            continue

        if not g_rows:
            continue
        g_ra = np.array([float(g["ra"]) for g in g_rows])
        g_dec = np.array([float(g["dec"]) for g in g_rows])
        for s in slist:
            sra, sdec = float(s["ra"]), float(s["dec"])
            dra = (g_ra - sra) * math.cos(math.radians(sdec))
            ddec = g_dec - sdec
            sep = np.hypot(dra, ddec) * 3600.0
            hits = np.where(sep <= radius_arcsec)[0]
            for h in hits:
                g = dict(g_rows[int(h)])
                g["sep_arcsec"] = round(float(sep[int(h)]), 3)
                matches[s["name"]].append(g)
            matches[s["name"]].sort(key=lambda x: x["sep_arcsec"])
    return matches


def main():
    rows = list(csv.DictReader(open(WORK / "xray_roman_extragal_unique.csv")))
    clean = []
    for r in rows:
        ra, dec, gb = float(r["ra"]), float(r["dec"]), float(r["gal_b"])
        err = float(r["pos_err_1sig"]) if r["pos_err_1sig"] else 99.0
        if not is_clean_extragalactic(ra, dec, gb):
            continue
        if not has_optical_and_nir(r["roman_filts"]):
            continue
        if err > 3.0:
            continue
        clean.append(r)

    print(f"Clean extragalactic multi-band (opt+NIR) X-ray sources (pos_err <= 3.0\"): {len(clean)}", flush=True)
    by_f = collections.Counter((r["field_id"], r["near_prog"], r["roman_filts"]) for r in clean)
    for (fid, pr, fl), cnt in by_f.most_common(20):
        n_csc = sum(1 for r in clean if r["field_id"] == fid and r["mission"] == "csc")
        n_xmm = sum(1 for r in clean if r["field_id"] == fid and r["mission"] == "xmmssc")
        n_ero = sum(1 for r in clean if r["field_id"] == fid and r["mission"] == "erass1main")
        print(f"  {fid:>4} prog={pr:>4} N={cnt:4d} (CSC={n_csc:3d}, XMM={n_xmm:3d}, eRASS1={n_ero:2d})  {fl}")

    # Cross-match with Gaia DR3
    print("\nCross-matching with ESA Gaia TAP...", flush=True)
    g_matches = query_gaia_boxes(clean, radius_arcsec=3.0)

    out_rows = []
    n_dark_all = 0
    n_dark_csc = 0
    n_dark_hard = 0
    for r in clean:
        gm = g_matches.get(r["name"], [])
        gm25 = [g for g in gm if g["sep_arcsec"] <= 2.5]
        r2 = dict(r)
        r2["n_gaia_2p5"] = len(gm25)
        r2["gaia_sep_arcsec"] = gm25[0]["sep_arcsec"] if gm25 else ""
        r2["gaia_gmag"] = gm25[0]["phot_g_mean_mag"] if gm25 else ""
        r2["gaia_ruwe"] = gm25[0]["ruwe"] if gm25 else ""
        r2["gaia_pm"] = ""
        if gm25 and gm25[0]["pmra"] and gm25[0]["pmdec"]:
            try:
                r2["gaia_pm"] = round(math.hypot(float(gm25[0]["pmra"]), float(gm25[0]["pmdec"])), 2)
            except Exception:
                pass
        out_rows.append(r2)
        if len(gm25) == 0:
            n_dark_all += 1
            if r["mission"] == "csc":
                n_dark_csc += 1
            if r["hr"] and float(r["hr"]) >= 0.0:
                n_dark_hard += 1

    print(f"\nGaia triage complete: total={len(out_rows)}, Gaia-dark (0 within 2.5\")={n_dark_all} (CSC={n_dark_csc}, HR>=0={n_dark_hard})")
    out_csv = WORK / "xray_extragal_gaia_triaged.csv"
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)


if __name__ == "__main__":
    main()
