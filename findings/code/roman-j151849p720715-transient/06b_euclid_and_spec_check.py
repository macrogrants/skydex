#!/usr/bin/env python3
"""Step 06b: Query Euclid DR1 Wide Survey (VIS, Y, J, H + photo-z via IRSA TAP),
Legacy Survey DR9 North (g, r, z, W1, W2), CatWISE2020, and Roman Program 1028/1084
dispersed (grism/prism) footprint coverage for all F1A & F4A verified candidates,
and re-run baseline-subtracted SN template fits cleanly.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import json
import math
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
import requests
from astropy.io import fits

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "sn_untouched" / "code"))
from agy_lib import GENERIC_UA, ang_sep_arcsec, wait_for_load_gate
import crossval_registry
from importlib import import_module

mod06 = import_module("06_crossval_and_sn_fit")

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
XVAL_DIR = WORK_DIR / "crossval"
FIT_DIR = WORK_DIR / "sn_fits"


def query_euclid_dr1_cone(ra: float, dec: float, radius_arcsec: float = 12.0) -> list[dict]:
    """Query IRSA TAP euclid_dr1_mer_catalogue_wide_survey + photo-z within radius_arcsec."""
    rad_deg = radius_arcsec / 3600.0
    adql = (
        f"SELECT object_id, ra, dec, flux_vis_psf, flux_vis_sersic, "
        f"flux_y_templfit, flux_j_templfit, flux_h_templfit, "
        f"point_like_prob, spurious_flag, det_quality_flag "
        f"FROM euclid_dr1_mer_catalogue_wide_survey "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f})) = 1"
    )
    rows = crossval_registry.tap_adql_csv(crossval_registry.IRSA_TAP, adql, timeout=45)
    if rows:
        oids = ",".join(str(r["object_id"]).strip() for r in rows if str(r.get("object_id", "")).strip())
        phz_map = {}
        if oids:
            try:
                pz_rows = crossval_registry.tap_adql_csv(
                    crossval_registry.IRSA_TAP,
                    f"SELECT object_id, phz_median, phz_70_int_1, phz_70_int_2, phz_mode_1 FROM euclid_dr1_phz_photo_z_wide WHERE object_id IN ({oids})",
                    timeout=30,
                )
                for pr in pz_rows:
                    phz_map[str(pr["object_id"]).strip()] = pr
            except Exception:
                pass
        for r in rows:
            oid = str(r.get("object_id", "")).strip()
            if oid in phz_map:
                r["phz_median"] = phz_map[oid].get("phz_median")
                r["phz_70_int_1"] = phz_map[oid].get("phz_70_int_1")
                r["phz_70_int_2"] = phz_map[oid].get("phz_70_int_2")
            r["sep_arcsec"] = round(ang_sep_arcsec(ra, dec, float(r["ra"]), float(r["dec"])), 3)
            for col in ("flux_vis_psf", "flux_y_templfit", "flux_j_templfit", "flux_h_templfit"):
                v = r.get(col, "")
                if v not in (None, "", "null"):
                    try:
                        fv_ujy = float(v)
                        r[col + "_nJy"] = round(fv_ujy * 1000.0, 1)
                        r[col + "_AB"] = round(23.9 - 2.5 * math.log10(fv_ujy), 2) if fv_ujy > 0 else None
                    except Exception:
                        pass
        rows.sort(key=lambda x: x["sep_arcsec"])
    return rows


def query_ls_dr9_north_cone(ra: float, dec: float, radius_arcsec: float = 12.0) -> list[dict]:
    """Query Legacy Survey DR9 North FITS catalog service around (ra, dec)."""
    ddec = radius_arcsec / 3600.0
    dra = ddec / max(math.cos(math.radians(dec)), 0.1)
    url = (
        f"https://www.legacysurvey.org/viewer/ls-dr9-north/cat.fits?"
        f"ralo={ra - dra:.6f}&rahi={ra + dra:.6f}&declo={dec - ddec:.6f}&dechi={dec + ddec:.6f}"
    )
    r = requests.get(url, headers={"User-Agent": GENERIC_UA}, timeout=30)
    if r.status_code != 200 or len(r.content) < 500:
        return []
    out = []
    with fits.open(io.BytesIO(r.content)) as hdul:
        if len(hdul) < 2 or hdul[1].data is None:
            return []
        tab = hdul[1].data
        for row in tab:
            rr, dd = float(row["ra"]), float(row["dec"])
            sep = ang_sep_arcsec(ra, dec, rr, dd)
            if sep <= radius_arcsec:
                rec = {"ra": round(rr, 6), "dec": round(dd, 6), "sep_arcsec": round(sep, 3), "type": str(row["type"]).strip()}
                for b in ("g", "r", "z", "w1", "w2"):
                    col = f"flux_{b}"
                    if col in tab.names:
                        fv = float(row[col])
                        rec[f"{b}_nJy"] = round(fv * 3631.0, 1)  # nanomaggies -> nJy (1 nmgy = 3631 nJy)
                        rec[f"{b}_AB"] = round(22.5 - 2.5 * math.log10(fv), 2) if fv > 0 else None
                out.append(rec)
    out.sort(key=lambda x: x["sep_arcsec"])
    return out


def check_roman_dispersed_coverage(cands: list[tuple[str, float, float]]) -> pd.DataFrame:
    """Check if any Roman WFI_SPECTRAL (grism/prism) exposure in target_visit_headers.csv covers each candidate."""
    hdr = pd.read_csv(WORK_DIR / "inventory" / "target_visit_headers.csv")
    spec = hdr[hdr["exposure_type"] == "WFI_SPECTRAL"].copy()
    hits = []
    for cid, ra, dec in cands:
        # WFI FOV radius is ~0.55 deg from ra_ref, dec_ref
        seps_deg = np.hypot((spec["ra_ref"].values - ra) * math.cos(math.radians(dec)), spec["dec_ref"].values - dec)
        sub = spec[seps_deg <= 0.75]
        for r in sub.itertuples():
            hits.append({
                "cand_id": cid,
                "prog": int(r.prog),
                "exp": str(r.exp),
                "opt_elem": str(r.filt_l),
                "date_utc": str(r.date_utc),
                "mjd_mid": round(float(r.mjd_mid), 4),
                "exptime_s": round(float(r.exptime), 1),
                "pointing_sep_deg": round(float(math.hypot((r.ra_ref - ra) * math.cos(math.radians(dec)), r.dec_ref - dec)), 4),
            })
    df = pd.DataFrame(hits)
    df.to_csv(XVAL_DIR / "roman_dispersed_coverage.csv", index=False)
    return df


def main():
    wait_for_load_gate(25.5, label="06b_euclid_spec")
    cands = [
        ("SNU_055", 229.704408, 72.120890),
        ("SNU_090", 228.547103, 71.517466),
        ("SNU_153", 228.665598, 71.827019),
        ("SNU_150", 228.926464, 71.927432),
        ("SNU_610", 264.251927, 73.207569),
        ("SNU_659", 263.028279, 73.156938),
    ]

    euc_all = {}
    ls_all = {}
    for cid, ra, dec in cands:
        try:
            erows = query_euclid_dr1_cone(ra, dec, radius_arcsec=12.0)
        except Exception as exc:
            erows = [{"error": str(exc)}]
        try:
            lrows = query_ls_dr9_north_cone(ra, dec, radius_arcsec=12.0)
        except Exception as exc:
            lrows = [{"error": str(exc)}]
        euc_all[cid] = erows
        ls_all[cid] = lrows
        print(f"\n=== {cid} ({ra:.6f}, {dec:+.6f}) ===", flush=True)
        print(f"  Euclid DR1 Wide (<12\"): {len(erows)} row(s)", flush=True)
        for er in erows[:6]:
            print("   ", er, flush=True)
        print(f"  Legacy DR9 North (<12\"): {len(lrows)} row(s)", flush=True)
        for lr in lrows[:5]:
            print("   ", lr, flush=True)

    (XVAL_DIR / "euclid_dr1_cone12.json").write_text(json.dumps(euc_all, indent=2), encoding="utf-8")
    (XVAL_DIR / "ls_dr9_north_cone12.json").write_text(json.dumps(ls_all, indent=2), encoding="utf-8")

    spec_df = check_roman_dispersed_coverage(cands)
    print(f"\nRoman dispersed (grism/prism) pointing proximity (<0.75 deg): {len(spec_df)} rows", flush=True)
    if len(spec_df):
        print(spec_df.groupby(["cand_id", "prog", "opt_elem", "date_utc"]).size().to_string(), flush=True)


if __name__ == "__main__":
    main()
