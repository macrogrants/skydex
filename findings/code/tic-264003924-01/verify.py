#!/usr/bin/env python3
"""Verify the derived tables and plotted light-curve points for TIC 264003924.01.

Uses only the Python standard library and requires no external downloads.
Run from the Skydex repository root:
    python3 findings/code/tic-264003924-01/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

CODE_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parents[2]
FINDING_MD = REPO_ROOT / "findings" / "tic-264003924-01.md"


def load_binned_csv(path: pathlib.Path) -> list[tuple[float, float, float, float, int]]:
    rows = []
    with path.open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            rows.append((
                float(r["hours_from_midtransit"]),
                float(r["flux_ppm"]),
                float(r["err_ppm"]),
                float(r["model_ppm"]),
                int(r["n_points"]),
            ))
    return rows


def load_model_csv(path: pathlib.Path) -> list[tuple[float, float]]:
    rows = []
    with path.open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            rows.append((float(r["hours_from_midtransit"]), float(r["model_ppm"])))
    return rows


def load_sector_csv(path: pathlib.Path) -> list[tuple[int, float, float, int]]:
    rows = []
    with path.open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            rows.append((
                int(r["sector"]),
                float(r["spoc_masked_depth_ppm"]),
                float(r["spoc_masked_err_ppm"]),
                int(r["spoc_n_in_transit"]),
            ))
    return rows


def extract_frontmatter_points(md_path: pathlib.Path) -> tuple[list[list[float]], list[list[float]]]:
    txt = md_path.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    series_blocks = re.split(r"\n\s*-\s+label:", fm)[1:]
    parsed: list[list[list[float]]] = []
    for blk in series_blocks:
        pts: list[list[float]] = []
        for m in re.finditer(r"\n\s*-\s*\[([^\]]+)\]", blk):
            vals = [float(x.strip()) for x in m.group(1).split(",")]
            pts.append(vals)
        if pts:
            parsed.append(pts)
    if len(parsed) != 2:
        raise AssertionError(f"Expected 2 plot series in frontmatter, found {len(parsed)}")
    return parsed[0], parsed[1]


def main() -> int:
    binned = load_binned_csv(CODE_DIR / "binned_lightcurve.csv")
    model = load_model_csv(CODE_DIR / "model_curve.csv")
    sectors = load_sector_csv(CODE_DIR / "sector_depths.csv")
    summary = json.loads((CODE_DIR / "fit_and_fpp_summary.json").read_text(encoding="utf-8"))

    assert len(binned) == 40, f"Expected 40 binned points, got {len(binned)}"
    total_pts = sum(r[4] for r in binned)
    assert total_pts == summary["adopted_fit_masked_flatten"]["n_points_in_bins"], (
        f"Bin point sum {total_pts} != summary n_points_in_bins {summary['adopted_fit_masked_flatten']['n_points_in_bins']}"
    )

    chi2 = sum(((y - m) / e) ** 2 for _, y, e, m, _ in binned)
    assert abs(chi2 - summary["binned_chi2"]) < 0.05, (
        f"Recomputed binned chi2 {chi2:.2f} != summary {summary['binned_chi2']}"
    )

    assert len(sectors) == 18, f"Expected 18 sectors, got {len(sectors)}"
    n_pos = sum(1 for _, d, _, _ in sectors if d > 0)
    assert n_pos == 18, f"Expected 18 positive-depth sectors, got {n_pos}"
    w_sum = sum(1.0 / (e * e) for _, _, e, _ in sectors)
    w_mean = sum(d / (e * e) for _, d, e, _ in sectors) / w_sum
    w_err = 1.0 / math.sqrt(w_sum)
    sec_chi2 = sum(((d - w_mean) / e) ** 2 for _, d, e, _ in sectors)

    md_data, md_model = extract_frontmatter_points(FINDING_MD)
    assert len(md_data) == len(binned), f"MD data points {len(md_data)} != CSV {len(binned)}"
    assert len(md_model) == len(model), f"MD model points {len(md_model)} != CSV {len(model)}"
    for i, (mp, cp) in enumerate(zip(md_data, binned)):
        assert len(mp) == 3, f"Data point {i} does not have [x, y, yerr]"
        for a, b in zip(mp, cp[:3]):
            assert abs(a - b) < 1e-6, f"Data point {i} mismatch: MD {mp} vs CSV {cp[:3]}"
    for i, (mp, cp) in enumerate(zip(md_model, model)):
        assert len(mp) == 2, f"Model point {i} does not have [x, y]"
        for a, b in zip(mp, cp):
            assert abs(a - b) < 1e-6, f"Model point {i} mismatch: MD {mp} vs CSV {cp}"

    print(f"OK: {len(binned)} binned points ({total_pts:,} unbinned TESS-SPOC points) match findings/tic-264003924-01.md")
    print(f"OK: {len(model)} exposure-weighted transit model points match findings/tic-264003924-01.md")
    print(f"OK: binned light-curve chi2 = {chi2:.2f} for {len(binned)} bins")
    print(f"OK: {n_pos}/18 sectors positive; weighted mean box depth = {w_mean:.1f} +/- {w_err:.1f} ppm (chi2 = {sec_chi2:.1f} / 17 dof)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
