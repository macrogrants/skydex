#!/usr/bin/env python3
"""Step 02: Pre-search census of known TNS (Fink mirror) & Skydex transients
overlapping our 4 search fields, plus footprint polygon extraction for
cached WCS files of 1031, 1035, 1036, 1037.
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
import glob
import json
import pathlib
import sys

import asdf
import numpy as np
import pandas as pd
import pyarrow as pa

pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import ang_sep_arcsec, wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
FOOT_DIR = WORK_DIR / "footprints"
FOOT_DIR.mkdir(parents=True, exist_ok=True)


def inside_quad_deg(ra: float, dec: float, s_region: str, margin_arcsec: float = 3.0) -> bool:
    if not isinstance(s_region, str) or "POLYGON" not in s_region:
        return False
    toks = s_region.replace("POLYGON", "").replace("ICRS", "").split()
    if len(toks) < 8:
        return False
    v = np.array(toks[:8], dtype=float).reshape(4, 2)
    ra0, dec0 = float(v[:, 0].mean()), float(v[:, 1].mean())
    c0 = np.cos(np.radians(dec0))

    def proj(r_deg, d_deg):
        dr = ((r_deg - ra0 + 180.0) % 360.0) - 180.0
        return dr * c0 * 3600.0, (d_deg - dec0) * 3600.0

    px, py = proj(ra, dec)
    vx, vy = proj(v[:, 0], v[:, 1])
    poly = np.c_[vx, vy]
    ctr = poly.mean(axis=0)
    for i in range(4):
        a = poly[i]
        b = poly[(i + 1) % 4]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]])
        norm = np.hypot(n[0], n[1])
        if norm == 0:
            return False
        n /= norm
        if np.dot(ctr - a, n) < 0:
            n = -n
        if (px - a[0]) * n[0] + (py - a[1]) * n[1] < margin_arcsec:
            return False
    return True


def build_wfsc_footprints() -> pd.DataFrame:
    """Extract detector s_region polygons from locally cached data/index/wcs/r0103{1,5,6,7}*_wcs.asdf."""
    out_csv = FOOT_DIR / "wfsc_1031_1035_1036_1037_footprints.csv"
    if out_csv.exists():
        return pd.read_csv(out_csv)

    rows = []
    for p in ("1031", "1035", "1036", "1037"):
        exp_meta = pd.read_csv(PROJECT_ROOT / "data" / "index" / f"exposures_{p}.csv")
        ma_map = dict(zip(exp_meta["exp"], exp_meta["ma"]))
        mjd_map = dict(zip(exp_meta["exp"], exp_meta["mjd_mid"]))
        start_map = dict(zip(exp_meta["exp"], exp_meta["start"]))
        expt_map = dict(zip(exp_meta["exp"], exp_meta["exptime"]))
        dith_map = dict(zip(exp_meta["exp"], exp_meta["dither"]))

        files = sorted(glob.glob(str(PROJECT_ROOT / "data" / "index" / "wcs" / f"r0{p}*_wcs.asdf")))
        print(f"Reading {len(files)} cached WCS headers for prog {p}...", flush=True)
        for fp in files:
            fn = os.path.basename(fp)
            parts = fn.replace("_wcs.asdf", "").split("_")
            exp = f"{parts[0]}_{parts[1]}"
            det = int(parts[2].replace("wfi", ""))
            filt = parts[3].lower()
            ma = ma_map.get(exp, "")
            # Only read in-focus IM_135_8 exposures (skip defocused wavefront sensing exposures)
            if ma != "IM_135_8":
                continue
            with asdf.open(fp, lazy_load=True, memmap=False) as af:
                s_reg = str(af["roman"]["meta"]["wcsinfo"]["s_region"])
            rows.append({
                "prog": p,
                "exp": exp,
                "det": det,
                "filt": filt,
                "ma": ma,
                "mjd_mid": mjd_map.get(exp, np.nan),
                "start": start_map.get(exp, ""),
                "exptime": expt_map.get(exp, np.nan),
                "dither": dith_map.get(exp, ""),
                "s_region": s_reg,
            })
    df = pd.DataFrame(rows)
    df.to_csv(out_csv, index=False)
    print(f"Saved {len(df)} in-focus WFSC detector footprints -> {out_csv}")
    return df


def collect_known_transients() -> pd.DataFrame:
    """Combine known Roman transients from work/transients2/known/known_transients.csv
    plus the two newly merged 2026-12-12 Skydex PFAC supernovae (Roman J173931.87+725738.7
    and Roman J174023.13+730300.6).
    """
    kt = pd.read_csv(PROJECT_ROOT / "work" / "transients2" / "known" / "known_transients.csv")
    extra = pd.DataFrame([
        {
            "id": "Roman_J173931+725738",
            "ra": 264.882793,
            "dec": 72.960745,
            "prog": 1084,
            "kind": "appear",
            "source": "roman-j173931p725738-transient",
            "first_det": "2026-10-29",
            "note": "P1084_T60 Type Ia candidate z~0.95; F158 31->328 nJy",
        },
        {
            "id": "Roman_J174023+730300",
            "ra": 265.096375,
            "dec": 73.050169,
            "prog": 1084,
            "kind": "appear",
            "source": "roman-j174023p730300-transient",
            "first_det": "2026-10-29",
            "note": "P1084_T57 high-z SN candidate; F158 15->177 nJy",
        },
    ])
    all_kt = pd.concat([kt, extra], ignore_index=True)
    # Keep high-latitude targets (Dec > 50)
    hi_kt = all_kt[all_kt["dec"] > 50.0].reset_index(drop=True)
    hi_kt.to_csv(WORK_DIR / "inventory" / "known_highlat_transients.csv", index=False)
    return hi_kt


def check_overlaps(wfsc_fp: pd.DataFrame, hi_kt: pd.DataFrame) -> None:
    # Also load cached 1033, 1034, 1084 footprints
    fp_list = [wfsc_fp[["prog", "exp", "det", "filt", "start", "s_region"]].copy()]
    for p, base in [("1033", "transients2"), ("1034", "transients2"), ("1084", "transients")]:
        t = pd.read_csv(PROJECT_ROOT / "work" / base / "cat" / p / "footprints.csv")
        t["prog"] = p
        t["start"] = t["t0"]
        fp_list.append(t[["prog", "exp", "det", "filt", "start", "s_region"]])
    all_fp = pd.concat(fp_list, ignore_index=True)
    all_fp["date"] = all_fp["start"].astype(str).str[:10]

    hits = []
    for kt in hi_kt.itertuples():
        # Rough bounding box prefilter within 1.5 deg
        dra = np.abs(((all_fp["s_region"].str.extract(r"([0-9]+\.[0-9]+)")[0].astype(float) - kt.ra + 180) % 360) - 180)
        cand_fp = all_fp[dra < 3.0]
        for r in cand_fp.itertuples():
            if inside_quad_deg(kt.ra, kt.dec, r.s_region, margin_arcsec=3.0):
                hits.append({
                    "id": kt.id,
                    "ra": kt.ra,
                    "dec": kt.dec,
                    "orig_prog": kt.prog,
                    "kind": kt.kind,
                    "cov_prog": r.prog,
                    "date": r.date,
                    "exp": r.exp,
                    "det": r.det,
                    "filt": r.filt,
                })
    hdf = pd.DataFrame(hits)
    hdf.to_csv(WORK_DIR / "inventory" / "known_transient_footprint_hits.csv", index=False)
    if len(hdf):
        print("\n=== Known Transients Covered by 1031/1035/1036/1037/1033/1034/1084 In-Focus Footprints ===")
        piv = hdf.groupby(["id", "orig_prog", "kind", "cov_prog", "filt"]).agg(
            n_exps=("exp", "nunique"),
            dates=("date", lambda s: ",".join(sorted(set(s)))),
        )
        print(piv.to_string())
    else:
        print("No known transient hits found.")


def main():
    wait_for_load_gate(25.5, label="02_pos_ctrl")
    wfsc_fp = build_wfsc_footprints()
    hi_kt = collect_known_transients()
    check_overlaps(wfsc_fp, hi_kt)


if __name__ == "__main__":
    main()
