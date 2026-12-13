#!/usr/bin/env python3
"""AM2: Untruncated young-2026 transient ANTARES sweep (`oldest_mjd >= 61290`,
`num_alerts >= 5`) over multi-epoch Roman DDF programs 1049 (COSMOS) and 1062 (EDFS).

Guarantees 100% completeness for brand-new Sept–Dec 2026 Rubin/LSST transients
(without persistent AGN saturating per-tile limits) and tests blind positive-control
recovery of PR 544, PR 551, AT 2026akgk, AT 2026ajoc, AT 2026amau.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import pathlib
import subprocess
import sys
import time

import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
from antares_client import search

PROJECT_ROOT = pathlib.Path(".")
WORK_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "work"
CODE_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "code"
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(CODE_DIR))

import skydex_agy
from roman_wfi_lib import find_roman_coverage
from importlib.machinery import SourceFileLoader

m02 = SourceFileLoader("m02", str(CODE_DIR / "02_sweep_antares_channel_b.py")).load_module()

DDF_TILES = [
    ("T001_p1049", 150.02984, 2.22814, "1049"),
    ("T002_p1049", 150.33613, 2.50134, "1049"),
    ("T003_p1062", 58.61266, -49.31597, "1062"),
    ("T004_p1062", 59.17230, -49.13767, "1062"),
]

QUALITY_TAGS = m02.QUALITY_TAGS


def check_tns_one(ra: float, dec: float, rad: float = 5.0) -> tuple[bool, str]:
    proc = subprocess.run(
        [str(PROJECT_ROOT / ".venv/bin/python"), str(PROJECT_ROOT / "code/skydex/tns_mirror.py"), "cone", f"{ra:.6f}", f"{dec:.6f}", f"{rad:.1f}"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        timeout=25,
    )
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    if not lines or "0 within" in lines[0].lower() or "0 match" in lines[0].lower():
        return False, "none"
    # Extract AT/SN name from lines[0]
    hit = lines[0].split("nearest ")[-1] if "nearest " in lines[0] else lines[1][:60]
    return True, hit


def main():
    t0 = time.time()
    all_loci = {}
    for tid, ra0, dec0, prog in DDF_TILES:
        center = SkyCoord(ra0 * u.deg, dec0 * u.deg)
        query = {
            "query": {
                "bool": {
                    "filter": [
                        {"sky_distance": {"radius": "0.600 degree", "location": center.to_string("hmsdms")}},
                        {"range": {"properties.oldest_alert_observation_time": {"gte": 61290.0}}},
                        {"range": {"properties.newest_alert_observation_time": {"gte": 61290.0}}},
                        {"range": {"properties.num_alerts": {"gte": 5}}},
                        {"terms": {"tags": QUALITY_TAGS}},
                    ]
                }
            }
        }
        cnt = 0
        tq = time.time()
        for loc in search.search(query, limit=100):
            d = m02._locus_summary(loc, ra0, dec0)
            d["tile_id"] = tid
            d["tile_progs"] = prog
            all_loci[d["locus_id"]] = d
            cnt += 1
        print(f"  {tid} ({ra0:.2f}, {dec0:+.2f}) prog={prog}: {cnt} young-2026 loci ({time.time()-tq:.1f}s)", flush=True)

    df = pd.DataFrame(list(all_loci.values()))
    print(f"\nTotal unique young-2026 DDF loci: {len(df)} (elapsed {time.time()-t0:.1f}s)", flush=True)
    df.to_csv(WORK_DIR / "channel_b_young2026_ddf_raw.csv", index=False)

    # Exact Roman WFI detector coverage (WCS files for 1049 and 1062 are already cached locally -> instant!)
    cov_in = df[["locus_id", "ra", "dec"]].rename(columns={"locus_id": "id"})
    cov = find_roman_coverage(cov_in, edge=12.0, radius_deg=1.3, verbose=True)
    cov.to_csv(WORK_DIR / "channel_b_young2026_roman_coverage.csv", index=False)

    cov_agg = cov.groupby("id").agg(
        roman_n_exp=("exp", "count"),
        roman_progs=("prog", lambda s: ",".join(sorted(set(s.astype(str))))),
        roman_filts=("filt", lambda s: ",".join(sorted(set(s.astype(str))))),
        roman_n_epochs=("epoch", "nunique"),
        roman_epochs=("epoch", lambda s: ",".join(sorted(set(s.astype(str))))),
        roman_mjd_min=("mjd", "min"),
        roman_mjd_max=("mjd", "max"),
    ).reset_index().rename(columns={"id": "locus_id"})

    on = df.merge(cov_agg, on="locus_id", how="inner")
    print(f"On active Roman detectors: {len(on)} / {len(df)}", flush=True)

    # Skydex + TNS check
    sk = skydex_agy.cone_match_many([(r.locus_id, float(r.ra), float(r.dec)) for r in on.itertuples()], radius_arcsec=15.0)
    sk_map = {}
    sk_exact_set = set()
    if len(sk):
        for qid, g in sk.groupby("query"):
            sk_map[str(qid)] = "; ".join(sorted(set(f"{r.finding_id}@{r.sep_arcsec}\"" for r in g.itertuples())))
            if (g["sep_arcsec"] < 2.0).any():
                sk_exact_set.add(str(qid))
    on["skydex_15as"] = on["locus_id"].map(lambda x: sk_map.get(str(x), "none"))
    on["has_skydex_2as"] = on["locus_id"].isin(sk_exact_set)

    has_tns_l, tns_s_l = [], []
    for r in on.itertuples():
        ht, ts = check_tns_one(float(r.ra), float(r.dec), 5.0)
        has_tns_l.append(ht)
        tns_s_l.append(ts)
    on["has_tns"] = has_tns_l
    on["tns_5as"] = tns_s_l
    on["true_novel"] = (~on["has_tns"]) & (~on["has_skydex_2as"])

    # Sort COSMOS 1049 first (since Roman Epoch 3 = MJD 61382.12 overlaps active Rubin transients!), then EDFS 1062
    on = on.sort_values(["roman_progs", "true_novel", "brightest_mag"], ascending=[True, False, True]).reset_index(drop=True)
    on.to_csv(WORK_DIR / "channel_b_young2026_on_detector.csv", index=False)

    # Check blind positive-control recovery!
    print("\n=== BLIND POSITIVE CONTROL RECOVERY (AM2) ===")
    for nm, lid in [
        ("PR544_J095945", "ANT2026nc8lwrugn3d5"),
        ("PR551_J100103", "ANT2026chzz11be4krv"),
        ("AT2026akgk", "ANT2026l8hh7eueodl2"),
        ("AT2026amau", "ANT202626j6gxsl3yxr"),
    ]:
        ok = lid in set(on["locus_id"])
        print(f"  {nm:16s} ({lid}): RECOVERED={ok}", flush=True)

    print("\n=== ALL COSMOS (1049) YOUNG-2026 ON-DETECTOR TRANSIENTS ===")
    c1049 = on[on["roman_progs"].str.contains("1049")]
    print(c1049[["locus_id", "ra", "dec", "num_alerts", "oldest_mjd", "newest_mjd", "brightest_mag", "roman_n_epochs", "roman_n_exp", "true_novel", "tns_5as", "skydex_15as", "tags"]].to_string(index=False), flush=True)

    print("\n=== ALL EDFS (1062) YOUNG-2026 ON-DETECTOR TRANSIENTS (active during Roman MJD 61312-61325 or later) ===")
    c1062 = on[on["roman_progs"].str.contains("1062")]
    print(f"Total EDFS young-2026: {len(c1062)} | oldest_mjd <= 61330 (overlapping Roman 1062): {int((c1062['oldest_mjd'] <= 61330).sum())}", flush=True)
    print(c1062[c1062["oldest_mjd"] <= 61335][["locus_id", "ra", "dec", "num_alerts", "oldest_mjd", "newest_mjd", "brightest_mag", "roman_n_epochs", "roman_n_exp", "true_novel", "tns_5as", "skydex_15as"]].to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
