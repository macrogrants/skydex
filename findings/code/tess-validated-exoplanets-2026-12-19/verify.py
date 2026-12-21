#!/usr/bin/env python3
"""Self-contained transit verification script for Skydex finding `tess-validated-exoplanets-2026-12-19`.

Offline mode (`--offline`): verifies the bundled phase-folded transit light
curves for all 7 statistically validated exoplanets in `folds.json` and
cross-checks `catalog.csv` integrity (7 rows, valid Zenodo DOIs).

Live mode (default, or `--tic <TIC>` / `--all`): downloads public NASA MAST
TESS SPOC 2-minute light curves for targets in `catalog.csv`, performs
per-transit local-linear out-of-transit detrending, and reports stacked
PDCSAP/SAP transit depths and SNRs.

Usage:
    python3 findings/code/tess-validated-exoplanets-2026-12-19/verify.py --offline
    python3 findings/code/tess-validated-exoplanets-2026-12-19/verify.py --tic 208297760
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np


def verify_offline(base_dir: Path) -> dict:
    cat_path = base_dir / "catalog.csv"
    folds_path = base_dir / "folds.json"
    rows = list(csv.DictReader(cat_path.open(encoding="utf-8")))
    payload = json.loads(folds_path.read_text(encoding="utf-8"))

    out = {
        "slug": payload["slug"],
        "catalog_rows": len(rows),
        "folds_planets": len(payload["planets"]),
        "results": {},
    }
    assert len(rows) == 7, f"Expected 7 catalog rows, got {len(rows)}"
    assert len(payload["planets"]) == 7, f"Expected 7 planets in folds.json, got {len(payload['planets'])}"
    for r in rows:
        assert r["zenodo_doi"].startswith("10.5281/zenodo."), f"Invalid DOI: {r['zenodo_doi']}"

    for slug, pinfo in payload["planets"].items():
        t14_hr = float(pinfo["t14_hr"])
        p_res = {"object_name": pinfo["object_name"], "tic": pinfo["tic"], "series": {}}
        for s in pinfo["series"]:
            pts = np.asarray(s["points"], dtype=float)
            core = np.abs(pts[:, 0]) <= 0.40 * t14_hr
            oot = np.abs(pts[:, 0]) >= 0.70 * t14_hr
            w_in = 1.0 / (pts[core, 2] ** 2)
            depth_ppm = -float(np.sum(w_in * pts[core, 1]) / np.sum(w_in))
            err_ppm = float(math.sqrt(1.0 / np.sum(w_in)))
            oot_mean = float(np.mean(pts[oot, 1])) if np.any(oot) else 0.0
            snr = depth_ppm / err_ppm
            assert depth_ppm > 0 and snr >= 4.0, f"Failed offline check for {s['label']}: {depth_ppm} +/- {err_ppm}"
            p_res["series"][s["label"]] = {
                "n_bins": int(len(pts)),
                "core_depth_ppm": round(depth_ppm, 1),
                "core_err_ppm": round(err_ppm, 1),
                "core_snr": round(snr, 2),
                "oot_mean_ppm": round(oot_mean, 1),
            }
        out["results"][slug] = p_res
    return out


def verify_live_target(tic: str, period_d: float, t0_bjd: float, dur_h: float) -> dict:
    from astropy.io import fits
    from astroquery.mast import Observations

    obs = Observations.query_criteria(
        obs_collection="TESS", target_name=str(tic), dataproduct_type="timeseries"
    )
    prods = Observations.get_product_list(obs)
    lc_mask = [str(fn).endswith("-s_lc.fits") for fn in prods["productFilename"]]
    selected = prods[np.array(lc_mask, dtype=bool)]
    if len(selected) == 0:
        return {"tic": tic, "error": "No public SPOC 120-s light curves found"}

    manifest = Observations.download_products(selected[:20], download_dir="mast_tmp_cache")
    dur_d = max(1.0, min(11.0, dur_h)) / 24.0
    half_win_d = max(2.8 * dur_d, 0.25)
    pdc_d, pdc_e, sap_d, sap_e = [], [], [], []

    for lp in sorted(manifest["Local Path"]):
        with fits.open(lp) as hdul:
            d = hdul[1].data
            t = np.asarray(d["TIME"], float) + 2457000.0
            pdc = np.asarray(d["PDCSAP_FLUX"], float)
            sap = np.asarray(d["SAP_FLUX"], float)
            q = np.asarray(d["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(pdc) & np.isfinite(sap) & (q == 0)
        t, pdc, sap = t[m], pdc[m], sap[m]
        if len(t) < 100:
            continue
        pdc = (pdc / np.nanmedian(pdc) - 1.0) * 1e6
        sap = (sap / np.nanmedian(sap) - 1.0) * 1e6
        k0 = int(math.floor((t.min() - t0_bjd) / period_d))
        k1 = int(math.ceil((t.max() - t0_bjd) / period_d))
        for k in range(k0, k1 + 1):
            tc = t0_bjd + k * period_d
            mo = (np.abs(t - tc) >= 0.70 * dur_d) & (np.abs(t - tc) <= half_win_d)
            mi = np.abs(t - tc) <= 0.40 * dur_d
            if mi.sum() < 8 or mo.sum() < 25:
                continue
            for arr, ds, es in ((pdc, pdc_d, pdc_e), (sap, sap_d, sap_e)):
                co = np.polyfit(t[mo] - tc, arr[mo], 1)
                ro = arr[mo] - np.polyval(co, t[mo] - tc)
                ri = arr[mi] - np.polyval(co, t[mi] - tc)
                sig = float(np.median(np.abs(ro)) * 1.4826)
                if sig > 0:
                    ds.append(-float(np.median(ri)))
                    es.append(sig / math.sqrt(len(ri)))

    def wmean(ds, es):
        w = 1.0 / np.square(es)
        mu = float(np.sum(w * ds) / np.sum(w))
        er = float(1.0 / math.sqrt(np.sum(w)))
        return round(mu, 1), round(er, 1), round(mu / er, 2)

    p_stat = wmean(pdc_d, pdc_e) if pdc_d else (0.0, 0.0, 0.0)
    s_stat = wmean(sap_d, sap_e) if sap_d else (0.0, 0.0, 0.0)
    return {
        "tic": tic,
        "n_transits": len(pdc_d),
        "pdc_ppm": p_stat[0],
        "pdc_err_ppm": p_stat[1],
        "pdc_snr": p_stat[2],
        "sap_ppm": s_stat[0],
        "sap_err_ppm": s_stat[1],
        "sap_snr": s_stat[2],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify 7 statistically validated TESS exoplanets.")
    ap.add_argument("--offline", action="store_true", help="Verify bundled folds.json and catalog.csv offline.")
    ap.add_argument("--tic", default=None, help="Live MAST verification for one TIC from catalog.csv.")
    ap.add_argument("--all", action="store_true", help="Live MAST verification for all 7 rows in catalog.csv.")
    args = ap.parse_args()

    base_dir = Path(__file__).resolve().parent
    if args.offline:
        print(json.dumps(verify_offline(base_dir), indent=2))
        return

    rows = list(csv.DictReader((base_dir / "catalog.csv").open(encoding="utf-8")))
    if args.tic:
        rows = [r for r in rows if r["tic"] == str(args.tic)]
    elif not args.all:
        rows = rows[:1]
    for r in rows:
        res = verify_live_target(r["tic"], float(r["period_d"]), float(r["t0_bjd"]), float(r["t14_hr"]))
        print(json.dumps({"object_name": r["object_name"], **res}))


if __name__ == "__main__":
    main()
