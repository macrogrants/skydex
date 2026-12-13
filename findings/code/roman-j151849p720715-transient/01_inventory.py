#!/usr/bin/env python3
"""Step 01: Complete inventory of L2, L3, and L4 products, visit timelines,
and known TNS/Skydex positive-control transients in our 4 untouched Roman
extragalactic long-baseline program groups:
  1. F1_1028      : Program 1028 (RA~229.27, Dec+71.82, 84.6 d baseline)
  2. F2_1013_1016 : Programs 1013 + 1016 (RA~204.80, Dec+70.45, 30.8 d baseline)
  3. F3_1033_1034 : Programs 1033 + 1034 (RA~268.98, Dec+65.26, 36.7 d baseline)
  4. F4_PFAC_EARLY: Programs 1031 + 1035 + 1036 + 1037 (+ 1084 cross-program baseline)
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

import collections
import csv
import json
import pathlib
import re
import subprocess
import sys

import numpy as np
import pandas as pd
import pyarrow as pa

pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import KEYS_TSV, VISIT_INDEX_CSV, ang_sep_arcsec, wait_for_load_gate
import skydex_agy

OUT_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work" / "inventory"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_PROGS = ["1028", "1013", "1016", "1033", "1034", "1031", "1035", "1036", "1037", "1084"]
FIELD_GROUPS = {
    "F1_1028": ["1028"],
    "F2_1013_1016": ["1013", "1016"],
    "F3_1033_1034": ["1033", "1034"],
    "F4_PFAC_EARLY": ["1031", "1035", "1036", "1037", "1084"],
}


def scan_keys_tsv() -> pd.DataFrame:
    """Single linear pass over data/index/keys.tsv for our target programs."""
    prefixes = tuple(f"roman/public/{p}/" for p in TARGET_PROGS)
    counts = collections.defaultdict(lambda: collections.Counter())
    l3_files = []
    l4_exps = collections.defaultdict(set)
    l2_wcs_exps = collections.defaultdict(set)

    re_l4 = re.compile(r"^roman/public/(\d{4})/L4/(r\d{19}_\d{4})_wfi(\d\d)_([a-z0-9]+)_cat\.parquet$")
    re_l2_wcs = re.compile(r"^roman/public/(\d{4})/L2/(r\d{19}_\d{4})_wfi(\d\d)_([a-z0-9]+)_wcs\.asdf$")
    re_l2_cal = re.compile(r"^roman/public/(\d{4})/L2/(r\d{19}_\d{4})_wfi(\d\d)_([a-z0-9]+)_cal\.asdf$")
    re_l3 = re.compile(r"^roman/public/(\d{4})/L3/(.+)$")

    with open(KEYS_TSV, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.startswith(prefixes):
                continue
            parts = line.rstrip("\n").split("\t")
            key = parts[0]
            sz = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
            prog = key.split("/")[2]
            lvl = key.split("/")[3]
            counts[prog][f"{lvl}_files"] += 1
            counts[prog][f"{lvl}_bytes"] += sz

            m4 = re_l4.match(key)
            if m4:
                _, exp, det, filt = m4.groups()
                counts[prog]["L4_cat_parquet"] += 1
                counts[prog][f"L4_filt_{filt}"] += 1
                l4_exps[(prog, filt)].add(exp)
                continue

            m2w = re_l2_wcs.match(key)
            if m2w:
                _, exp, det, filt = m2w.groups()
                counts[prog]["L2_wcs_asdf"] += 1
                l2_wcs_exps[(prog, filt)].add(exp)
                continue

            m2c = re_l2_cal.match(key)
            if m2c:
                _, exp, det, filt = m2c.groups()
                counts[prog]["L2_cal_asdf"] += 1
                counts[prog][f"L2_cal_filt_{filt}"] += 1
                continue

            m3 = re_l3.match(key)
            if m3:
                _, fname = m3.groups()
                if fname.endswith("_cat.parquet"):
                    counts[prog]["L3_cat_parquet"] += 1
                elif fname.endswith("_i2d.asdf"):
                    counts[prog]["L3_i2d_asdf"] += 1
                elif fname.endswith("_asn.json"):
                    counts[prog]["L3_asn_json"] += 1
                l3_files.append({"prog": prog, "key": key, "fname": fname, "size_bytes": sz})

    pd.DataFrame(l3_files).to_csv(OUT_DIR / "l3_products.csv", index=False)

    rows = []
    for p in TARGET_PROGS:
        c = counts[p]
        filt_summary = {
            k.replace("L4_filt_", ""): v
            for k, v in sorted(c.items())
            if k.startswith("L4_filt_")
        }
        exp_by_filt = {
            filt: len(exps)
            for (pr, filt), exps in sorted(l4_exps.items())
            if pr == p
        }
        wcs_by_filt = {
            filt: len(exps)
            for (pr, filt), exps in sorted(l2_wcs_exps.items())
            if pr == p
        }
        # Check existing read-only cached catalogs
        ro_t1 = PROJECT_ROOT / "work" / "transients" / "cat" / p
        ro_t2 = PROJECT_ROOT / "work" / "transients2" / "cat" / p
        ro_cache = ""
        n_ro_parq = 0
        if (ro_t1 / "footprints.csv").exists():
            ro_cache = str(ro_t1)
            n_ro_parq = len(list(ro_t1.glob("*.parquet")))
        elif (ro_t2 / "footprints.csv").exists():
            ro_cache = str(ro_t2)
            n_ro_parq = len(list(ro_t2.glob("*.parquet")))

        rows.append({
            "prog": p,
            "L2_wcs_asdf": c["L2_wcs_asdf"],
            "L2_cal_asdf": c["L2_cal_asdf"],
            "L3_i2d_asdf": c["L3_i2d_asdf"],
            "L3_cat_parquet": c["L3_cat_parquet"],
            "L3_asn_json": c["L3_asn_json"],
            "L4_cat_parquet": c["L4_cat_parquet"],
            "L4_exps_by_filt": json.dumps(exp_by_filt),
            "L2_wcs_exps_by_filt": json.dumps(wcs_by_filt),
            "L4_detcats_by_filt": json.dumps(filt_summary),
            "readonly_cache": ro_cache,
            "readonly_n_parquet": n_ro_parq,
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "program_bucket_inventory.csv", index=False)
    return df


def analyze_visits() -> pd.DataFrame:
    v = pd.read_csv(VISIT_INDEX_CSV, low_memory=False)
    v["prog_str"] = v["prog"].astype(str)
    sub = v[v["prog_str"].isin(TARGET_PROGS)].copy()
    sub["filt_l"] = sub["filt"].astype(str).str.lower()
    sub["date_utc"] = sub["start"].astype(str).str[:10]
    sub.to_csv(OUT_DIR / "target_visit_headers.csv", index=False)

    field_rows = []
    for fname, progs in FIELD_GROUPS.items():
        g = sub[sub["prog_str"].isin(progs)].copy()
        img = g[g["exposure_type"] == "WFI_IMAGE"].copy()
        # Unique exposures
        u_all = g.drop_duplicates(subset=["exp"]).sort_values("mjd_mid")
        u_img = img.drop_duplicates(subset=["exp"]).sort_values("mjd_mid")
        # Define epochs (gap >= 0.5 days in imaging exposures)
        mjds = u_img["mjd_mid"].values
        n_ep = 0
        ep_summary = []
        if len(mjds) > 0:
            ep_ids = np.zeros(len(mjds), dtype=int)
            for i in range(1, len(mjds)):
                if mjds[i] - mjds[i - 1] >= 0.5:
                    ep_ids[i:] += 1
            u_img["epoch_id"] = ep_ids
            n_ep = int(ep_ids.max()) + 1
            for eid, eg in u_img.groupby("epoch_id"):
                ep_summary.append({
                    "epoch": int(eid),
                    "date": str(eg["date_utc"].iloc[0]),
                    "mjd_min": round(float(eg["mjd_mid"].min()), 3),
                    "mjd_max": round(float(eg["mjd_mid"].max()), 3),
                    "progs": sorted(eg["prog_str"].unique().tolist()),
                    "filters": {str(k): int(val) for k, val in eg["filt_l"].value_counts().items()},
                    "n_exp_index_rows": int(len(eg)),
                    "n_visits": int(eg["visit"].nunique()),
                })
        (OUT_DIR / f"epochs_{fname}.json").write_text(json.dumps(ep_summary, indent=2), encoding="utf-8")

        field_rows.append({
            "field": fname,
            "progs": "+".join(progs),
            "n_visits_total": int(u_all["visit"].nunique()),
            "n_visits_imaging": int(u_img["visit"].nunique()),
            "n_index_exps_total": int(len(u_all)),
            "n_index_exps_imaging": int(len(u_img)),
            "mjd_min_img": round(float(u_img["mjd_mid"].min()), 3) if len(u_img) else np.nan,
            "mjd_max_img": round(float(u_img["mjd_mid"].max()), 3) if len(u_img) else np.nan,
            "baseline_days_img": round(float(u_img["mjd_mid"].max() - u_img["mjd_mid"].min()), 2) if len(u_img) else 0.0,
            "n_epochs_img": n_ep,
            "ra_med": round(float(u_img["ra_ref"].median()), 4) if len(u_img) else np.nan,
            "dec_med": round(float(u_img["dec_ref"].median()), 4) if len(u_img) else np.nan,
            "imaging_filters": ",".join(sorted(u_img["filt_l"].unique().tolist())),
            "all_filters": ",".join(sorted(u_all["filt_l"].unique().tolist())),
        })
    fdf = pd.DataFrame(field_rows)
    fdf.to_csv(OUT_DIR / "field_visit_summary.csv", index=False)
    return fdf


def check_known_transients_in_fields(fdf: pd.DataFrame) -> None:
    """Verify Fink TNS mirror positive control (AT 2026amvp) and cone-search 1.2 deg around each field center."""
    ctrl = subprocess.run(
        [str(PROJECT_ROOT / ".venv/bin/python"), str(PROJECT_ROOT / "code/skydex/tns_mirror.py"), "cone", "263.03981", "73.05540", "10"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    print("=== TNS Mirror Canary Control (263.03981, +73.05540, 10\") ===")
    print(ctrl.stdout.strip())
    assert "2026amvp" in ctrl.stdout, "TNS mirror canary failed!"

    tns_hits = []
    for r in fdf.itertuples():
        # 4500 arcsec = 1.25 deg cone search around field median center
        proc = subprocess.run(
            [
                str(PROJECT_ROOT / ".venv/bin/python"),
                str(PROJECT_ROOT / "code/skydex/tns_mirror.py"),
                "cone",
                f"{r.ra_med:.5f}",
                f"{r.dec_med:.5f}",
                "4500",
            ],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        print(f"\n=== TNS Mirror within 1.25 deg of {r.field} ({r.ra_med}, {r.dec_med}) ===")
        print(proc.stdout.strip())
        tns_hits.append({"field": r.field, "ra": r.ra_med, "dec": r.dec_med, "tns_output": proc.stdout.strip()})
    (OUT_DIR / "tns_field_cones.json").write_text(json.dumps(tns_hits, indent=2), encoding="utf-8")


def main():
    wait_for_load_gate(25.5, label="01_inventory")
    print("Scanning data/index/keys.tsv...")
    inv_df = scan_keys_tsv()
    print("\n=== Roman Public Bucket Product Inventory ===")
    print(inv_df.to_string(index=False))

    print("\nAnalyzing visit headers and epoch timelines...")
    fdf = analyze_visits()
    print("\n=== Field-Group Visit & Baseline Summary ===")
    print(fdf.to_string(index=False))

    for fname in FIELD_GROUPS:
        p = OUT_DIR / f"epochs_{fname}.json"
        print(f"\n--- Epochs for {fname} ---")
        for ep in json.loads(p.read_text()):
            print(f"  ep{ep['epoch']:02d} | {ep['date']} | MJD {ep['mjd_min']:.2f}-{ep['mjd_max']:.2f} | progs={ep['progs']} | visits={ep['n_visits']} | filts={ep['filters']}")

    check_known_transients_in_fields(fdf)


if __name__ == "__main__":
    main()
