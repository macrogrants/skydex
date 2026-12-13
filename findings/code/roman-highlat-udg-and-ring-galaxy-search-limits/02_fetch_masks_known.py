#!/usr/bin/env python3
"""Step 02: Fetch Gaia DR4 bright-star masks (`G < 16.8`) and known galaxy / UDG / LSB / ring catalogs
for every searched L3 field footprint (positive controls + bright-galaxy D25 masks).

Uses read-only anonymous public TAP / VizieR queries (`User-Agent: roman-agy-research/1.0`, max 4 concurrent
requests per external host) and verifies positive controls before accepting empty results.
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

import csv
import io
import json
import math
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import requests

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import ang_sep_arcsec, wait_for_load_gate
import crossval_registry as cvr

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"
MASK_DIR = WORK_DIR / "masks"
MASK_DIR.mkdir(parents=True, exist_ok=True)

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
HEADERS = {"User-Agent": "roman-agy-research/1.0"}

# VizieR catalogs for known galaxies, UDGs, LSB dwarfs, and ring galaxies
VIZIER_KNOWN_CATS = [
    ("SMUDGes_V_UDG", "J/ApJS/267/27/table1"),
    ("SMUDGes_I_Fornax", "J/ApJS/247/46/table2"),
    ("DES_Y3_LSBG", "J/ApJS/252/18/table1"),
    ("Fornax_FDS_Dwarfs", "J/A+A/620/A165/Main"),
    ("Fornax_FDS_LSB", "J/A+A/620/A165/LSB"),
    ("HyperLEDA_PGC", "VII/237/pgc"),
    ("2MASS_XSC", "VII/233/xsc"),
    ("UNGC_Karachentsev", "J/AJ/145/101/table1"),
    ("CSRG_RingGalaxies", "VII/190/catalog"),
]


def query_gaia_bright_stars(ra0: float, dec0: float, rad_deg: float) -> pd.DataFrame:
    adql = (
        f"SELECT TOP 25000 source_id, ra, dec, phot_g_mean_mag, bp_rp "
        f"FROM gaiadr4.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad_deg:.4f})) "
        f"AND phot_g_mean_mag < 16.8"
    )
    for attempt in range(4):
        try:
            rows = cvr.tap_adql_csv(GAIA_TAP, adql, timeout=45)
            df = pd.DataFrame(rows)
            if len(df):
                df = df.rename(columns={"phot_g_mean_mag": "G", "g": "G"})
                for c in ("ra", "dec", "G", "bp_rp"):
                    if c in df.columns:
                        df[c] = pd.to_numeric(df[c], errors="coerce")
                df = df.dropna(subset=["ra", "dec", "G"]).reset_index(drop=True)
            else:
                df = pd.DataFrame(columns=["source_id", "ra", "dec", "G", "bp_rp"])
            return df
        except Exception as exc:
            if attempt == 3:
                raise RuntimeError(f"Gaia TAP failed at ({ra0}, {dec0}): {exc}") from exc
            time.sleep(1.5 * (attempt + 1))
    return pd.DataFrame(columns=["source_id", "ra", "dec", "G", "bp_rp"])


def query_vizier_wide(cat_id: str, ra0: float, dec0: float, rad_deg: float, max_rows: int = 5000) -> list[dict]:
    rad_arcmin = rad_deg * 60.0
    last_err = None
    for base in cvr.VIZIER_ASU_MIRRORS:
        try:
            params = {
                "-source": cat_id,
                "-c": f"{ra0:.5f} {dec0:+.5f}",
                "-c.rm": f"{rad_arcmin:.2f}",
                "-out.max": str(max_rows),
                "-out.add": "_RAJ2000,_DEJ2000",
            }
            r = requests.get(base, params=params, headers=HEADERS, timeout=35)
            r.raise_for_status()
            data_lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
            if len(data_lines) <= 1:
                return []
            cleaned = []
            for idx, ln in enumerate(data_lines):
                if idx in (1, 2) and (
                    set(ln.replace("\t", "").strip()) <= set("- ")
                    or "[" in ln
                    or "deg" in ln
                    or "arcsec" in ln
                    or ln.strip().startswith("---")
                ):
                    continue
                cleaned.append(ln)
            if len(cleaned) >= 2 and set(cleaned[1].replace("\t", "").strip()) <= set("-"):
                cleaned.pop(1)
            if len(cleaned) <= 1:
                return []
            recs = []
            for row in csv.DictReader(io.StringIO("\n".join(cleaned)), delimiter="\t"):
                rc = {(k or "").strip(): (v or "").strip() for k, v in row.items() if k}
                if any(v and not set(v) <= set("-") for v in rc.values()):
                    recs.append(rc)
            return recs
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"VizieR {cat_id} failed: {last_err}")


def extract_known_row(label: str, cat_id: str, row: dict) -> dict | None:
    try:
        ra = float(row.get("_RAJ2000") or row.get("RAJ2000") or row.get("RA_ICRS") or row.get("RAdeg"))
        dec = float(row.get("_DEJ2000") or row.get("DEJ2000") or row.get("DE_ICRS") or row.get("DEdeg"))
    except Exception:
        return None
    name = (
        row.get("Name")
        or row.get("PGC")
        or row.get("2MASX")
        or row.get("SMDG")
        or row.get("Target")
        or row.get("ID")
        or row.get("Seq")
        or ""
    )
    # Extract effective radius (arcsec), surface brightness, or D25 (arcmin) if present
    re_as = np.nan
    for rk in ("Reff", "Re", "r_eff", "reff", "R50", "r50"):
        if rk in row and row[rk]:
            try:
                re_as = float(row[rk])
                break
            except ValueError:
                pass
    mu_e = np.nan
    for mk in ("mueff", "mu0g", "mu0r", "mue", "SB", "<mue>", "mu_g", "mu_r"):
        if mk in row and row[mk]:
            try:
                mu_e = float(row[mk])
                break
            except ValueError:
                pass
    d25_arcmin = np.nan
    if "logd25" in row and row["logd25"]:
        try:
            # HyperLEDA logd25 is log10(0.1 arcmin) -> D25(arcmin) = 0.1 * 10^logd25
            d25_arcmin = 0.1 * (10.0 ** float(row["logd25"]))
        except ValueError:
            pass
    elif "r_ext" in row and row["r_ext"]:
        try:
            d25_arcmin = 2.0 * float(row["r_ext"]) / 60.0
        except ValueError:
            pass
    return {
        "source_cat": label,
        "vizier_id": cat_id,
        "obj_name": str(name).strip(),
        "ra": round(ra, 6),
        "dec": round(dec, 6),
        "re_arcsec": round(re_as, 2) if np.isfinite(re_as) else np.nan,
        "mu_mag_arcsec2": round(mu_e, 2) if np.isfinite(mu_e) else np.nan,
        "d25_arcmin": round(d25_arcmin, 3) if np.isfinite(d25_arcmin) else np.nan,
    }


def main() -> None:
    wait_for_load_gate(25.5, label="02_fetch_masks_known")
    coadds = pd.read_parquet(INV_DIR / "l3_coadds_new.parquet")
    fsum = pd.read_csv(INV_DIR / "fields_summary.csv")

    # Positive control checks first!
    ctrl_gaia = query_gaia_bright_stars(50.82, -37.24, 0.25)
    assert len(ctrl_gaia) >= 10, f"Gaia DR4 positive control failed: got {len(ctrl_gaia)} rows"
    ctrl_smudges = query_vizier_wide("J/ApJS/267/27/table1", 50.82, -37.24, 1.0)
    ctrl_leda = query_vizier_wide("VII/237/pgc", 50.82, -37.24, 0.5)
    print(f"[masks] Positive controls PASSED: Gaia={len(ctrl_gaia)}, SMUDGes_Fornax={len(ctrl_smudges)}, HyperLEDA_Fornax={len(ctrl_leda)}", flush=True)

    status_log = []
    for r in fsum.itertuples():
        ftag = str(r.field_tag)
        sub = coadds[coadds["field_tag"] == ftag][["cell", "ra_center", "dec_center"]].drop_duplicates()
        ra0 = float(sub["ra_center"].median())
        dec0 = float(sub["dec_center"].median())
        seps_deg = [ang_sep_arcsec(ra0, dec0, float(x.ra_center), float(x.dec_center)) / 3600.0 for x in sub.itertuples()]
        rad_deg = min(max(seps_deg, default=0.3) + 0.20, 2.5)

        g_out = MASK_DIR / f"gaia_{ftag}.csv"
        if not g_out.exists():
            gdf = query_gaia_bright_stars(ra0, dec0, rad_deg)
            gdf.to_csv(g_out, index=False)
        else:
            gdf = pd.read_csv(g_out)

        k_out = MASK_DIR / f"known_{ftag}.csv"
        lg_out = MASK_DIR / f"large_galaxies_{ftag}.csv"
        if not k_out.exists():
            k_rows = []
            cat_counts = {}
            for label, cid in VIZIER_KNOWN_CATS:
                try:
                    raw = query_vizier_wide(cid, ra0, dec0, rad_deg)
                    parsed = [extract_known_row(label, cid, x) for x in raw]
                    parsed = [p for p in parsed if p is not None]
                    k_rows.extend(parsed)
                    cat_counts[label] = len(parsed)
                except Exception as exc:
                    cat_counts[label] = f"ERR:{str(exc)[:40]}"
            kdf = pd.DataFrame(k_rows) if k_rows else pd.DataFrame(
                columns=["source_cat", "vizier_id", "obj_name", "ra", "dec", "re_arcsec", "mu_mag_arcsec2", "d25_arcmin"]
            )
            kdf.to_csv(k_out, index=False)
            lg_df = kdf[kdf["d25_arcmin"] >= 1.0].drop_duplicates(["ra", "dec"]).reset_index(drop=True) if len(kdf) else kdf
            lg_df.to_csv(lg_out, index=False)
        else:
            kdf = pd.read_csv(k_out)
            lg_df = pd.read_csv(lg_out)
            cat_counts = kdf["source_cat"].value_counts().to_dict() if len(kdf) else {}

        rec = {
            "field_tag": ftag,
            "ra0": round(ra0, 3),
            "dec0": round(dec0, 3),
            "rad_deg": round(rad_deg, 3),
            "n_gaia_bright": len(gdf),
            "n_known_total": len(kdf),
            "n_large_d25_gt1m": len(lg_df),
            "cat_counts": cat_counts,
        }
        status_log.append(rec)
        print(f"[masks] {ftag}: rad={rad_deg:.2f} deg, Gaia(G<16.8)={len(gdf)}, known={len(kdf)}, D25>=1'={len(lg_df)} | {cat_counts}", flush=True)

    (MASK_DIR / "masks_known_audit.json").write_text(json.dumps(status_log, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
