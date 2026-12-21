#!/usr/bin/env python3
"""Batch verifier for wd-photometric-periods-four-wd-binaries.

Runs each of the four component bundle `verify.py --json` scripts (in parallel
by default) and asserts that `table.csv` matches the live outputs on Gaia DR3
ID, TIC ID, mean Gaia G, joint period, period uncertainty, T0, first 2027
minimum, Gaia G amplitude, and bundle TESS amplitude, plus photometry.csv
SHA-256 receipts.

Usage (after staging under findings/code/):
    python3 findings/code/wd-photometric-periods-four-wd-binaries/verify.py

Usage (from staging drafts directory before promotion):
    python3 verify.py --code-root /path/to/skydex/findings/code
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_one(row: dict[str, str], code_root: Path) -> tuple[str, list[str], str]:
    slug = row["slug"]
    bdir = code_root / slug
    vpy = bdir / "verify.py"
    pcsv = bdir / "photometry.csv"
    errs: list[str] = []

    if not vpy.exists() or not pcsv.exists():
        return slug, [f"{slug}: missing verify.py or photometry.csv under {bdir}"], ""

    actual_sha = sha256_file(pcsv)
    if actual_sha != row["photometry_csv_sha256"]:
        errs.append(f"{slug}: photometry.csv sha256 mismatch ({actual_sha} != {row['photometry_csv_sha256']})")

    t0 = time.monotonic()
    proc = subprocess.run(
        [sys.executable, str(vpy), "--json"],
        capture_output=True,
        text=True,
    )
    dt_s = time.monotonic() - t0
    if proc.returncode != 0:
        errs.append(f"{slug}: verify.py exited {proc.returncode}: {proc.stderr.strip()}")
        return slug, errs, ""

    out = json.loads(proc.stdout)
    checks = [
        ("gaia_dr3_source_id", str(out["gaia_source_id"]), row["gaia_dr3_source_id"]),
        ("tic_id", str(out["tic_id"]), row["tic_id"]),
        ("gaia_g_mean_mag", f"{out['bands']['GaiaDR4_G']['mean']:.4f}", row["gaia_g_mean_mag"]),
        ("period_d", f"{out['p_joint_d']:.9f}", row["period_d"]),
        ("sigma_p_d", f"{out['sigma_p_d']:.2e}", row["sigma_p_d"]),
        ("period_hr", f"{out['p_joint_hr']:.6f}", row["period_hr"]),
        ("t0_min_bjd_tdb", f"{out['t0_min_bjd_tdb']:.6f}", row["t0_min_bjd_tdb"]),
        ("first_2027_min_bjd_tdb", f"{out['first_2027_min_bjd_tdb']:.6f}", row["first_2027_min_bjd_tdb"]),
        ("gaia_g_a1_mag", f"{out['bands']['GaiaDR4_G']['a1']:.4f}", row["gaia_g_a1_mag"]),
        ("tess_a1_bundle_flux", f"{out['bands']['TESS_PRF']['a1']:.4f}", row["tess_a1_bundle_flux"]),
    ]
    for key, got, exp in checks:
        if got != exp:
            errs.append(f"{slug}: {key} mismatch (verify={got} != table={exp})")

    msg = (
        f"PASS {slug} ({dt_s:.1f}s): P={out['p_joint_d']:.9f}+/-{out['sigma_p_d']:.2e} d, "
        f"G_a1={out['bands']['GaiaDR4_G']['a1']:.4f} mag, "
        f"TESS_a1_bundle={out['bands']['TESS_PRF']['a1']:.4f} flux, "
        f"sha256={actual_sha[:12]}..."
    )
    return slug, errs, msg


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify four-object WD period batch table.")
    ap.add_argument(
        "--code-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Directory containing the four component bundle folders (default: parent findings/code/).",
    )
    ap.add_argument(
        "--jobs",
        type=int,
        default=min(4, os.cpu_count() or 1),
        help="Number of component verify.py runs to execute in parallel.",
    )
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    table_path = here / "table.csv"
    with table_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if len(rows) != 4:
        print(f"FAIL: expected 4 rows in table.csv, got {len(rows)}", file=sys.stderr)
        return 1

    code_root = args.code_root.resolve()
    failures: list[str] = []
    results: dict[str, tuple[list[str], str]] = {}

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        futs = [ex.submit(check_one, row, code_root) for row in rows]
        for fut in concurrent.futures.as_completed(futs):
            slug, errs, msg = fut.result()
            results[slug] = (errs, msg)

    for row in rows:
        slug = row["slug"]
        errs, msg = results[slug]
        if errs:
            failures.extend(errs)
        else:
            print(msg, flush=True)

    if failures:
        print(f"\nFAIL: {len(failures)} error(s):", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1

    print("\nPASS: All 4 component verify.py runs and table.csv assertions succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
