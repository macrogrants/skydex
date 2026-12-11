#!/usr/bin/env python3
"""Reproduce all verified metrics for BULL-1 and BULL-2 from compact derived data tables."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def ang_sep_arcsec(ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float) -> float:
    r1, d1, r2, d2 = map(math.radians, (ra1_deg, dec1_deg, ra2_deg, dec2_deg))
    sin_d = math.sin((d2 - d1) / 2.0)
    sin_r = math.sin((r2 - r1) / 2.0)
    a = sin_d * sin_d + math.cos(d1) * math.cos(d2) * sin_r * sin_r
    return math.degrees(2.0 * math.asin(min(1.0, math.sqrt(a)))) * 3600.0


def find_ring_peak_radius(profile: list[float], step: float = 0.1,
                          r_min: float = 1.35, r_max: float = 2.85) -> float | None:
    vals = np.asarray(profile, dtype=float)
    rs = np.arange(len(vals)) * step + step / 2.0
    peaks = np.flatnonzero((vals[1:-1] > vals[:-2]) & (vals[1:-1] >= vals[2:])) + 1
    peaks = peaks[(rs[peaks] >= r_min - 1e-8) & (rs[peaks] <= r_max + 1e-8)]
    if len(peaks) == 0:
        return None
    j = peaks[int(np.argmax(vals[peaks]))]
    return float(rs[j])


def synthetic_known_answer_test() -> dict:
    """Prove the radial ridge detector recovers a planted 2.14\" radius ring and rejects half-diameter."""
    y, x = np.indices((105, 105))
    r = np.hypot(x - 52.36, y - 51.71) * 0.1
    plant = 2.14
    synth = np.exp(-((r - plant) / 0.16) ** 2) + np.exp(-(r / 0.4) ** 2)
    edges = np.arange(0.0, 4.8 + 0.05, 0.1)
    prof = [float(np.nanmedian(synth[(r >= lo) & (r < hi)])) for lo, hi in zip(edges[:-1], edges[1:])]
    recovered = find_ring_peak_radius(prof)
    assert recovered is not None, "Synthetic ring peak not recovered"
    assert abs(recovered - plant) < 0.1, f"Synthetic recovery error: {recovered} vs {plant}"
    assert abs(2.0 * recovered - plant) > 1.0, "Half-diameter ambiguity check failed"
    return {"planted_radius_arcsec": plant, "recovered_radius_arcsec": round(recovered, 2), "passed": True}


def main() -> None:
    ka = synthetic_known_answer_test()
    print(f"[PASS] Synthetic known-answer ring test: planted={ka['planted_radius_arcsec']}\" -> recovered={ka['recovered_radius_arcsec']}\"")

    summary = json.loads((ROOT / "data" / "profiles_and_spectra_summary.json").read_text(encoding="utf-8"))
    rows = {r["object_label"]: r for r in csv.DictReader((ROOT / "euclid_bullseye_rings_catalog.csv").open(encoding="utf-8"))}

    for name in ("BULL-1", "BULL-2"):
        row = rows[name]
        obj = summary["objects"][name]

        peak_r = find_ring_peak_radius(obj["vis_radial_profile"])
        assert peak_r is not None
        dia = 2.0 * peak_r
        opp_med = float(np.median(obj["opposing_sectors_diameters_arcsec"]))

        assert abs(peak_r - float(row["vis_ridge_radius_arcsec"])) < 1e-6
        assert abs(dia - float(row["vis_ridge_diameter_arcsec"])) < 1e-6
        assert abs(opp_med - float(row["opposing_sector_median_diameter_arcsec"])) < 1e-6

        lam = np.asarray(obj["sir_spectrum"]["wavelength_angstrom"], dtype=float)
        sig = np.asarray(obj["sir_spectrum"]["signal"], dtype=float)
        msk = np.asarray(obj["sir_spectrum"]["mask"], dtype=int)
        var = np.asarray(obj["sir_spectrum"]["var"], dtype=float)
        clean_n = int(((msk == 0) & np.isfinite(sig) & (sig != 0) & np.isfinite(var) & (var > 0)).sum())
        assert len(lam) == int(row["euclid_sir_total_bins"])
        assert clean_n == int(row["euclid_sir_clean_nonzero_bins"])

        knot_msg = ""
        if name == "BULL-2":
            sep = ang_sep_arcsec(
                float(row["ra_deg"]), float(row["dec_deg"]),
                float(row["knot_ra_deg"]), float(row["knot_dec_deg"]),
            )
            assert abs(sep - float(row["knot_sep_euclid_arcsec"])) < 0.002
            knot_msg = f" | NE knot sep={sep:.3f}\""

        print(
            f"[PASS] {name} ({row['wisea_name']}): "
            f"r={peak_r:.2f}\" dia={dia:.2f}\" (opp-sector med={opp_med:.2f}\") | "
            f"VIS={float(row['vis_ab_mag']):.2f} H={float(row['h_ab_mag']):.2f} | "
            f"SIR bins={clean_n}/{len(lam)} ({lam.min()/1e4:.4f}-{lam.max()/1e4:.4f} um){knot_msg}"
        )

    print("ALL VERIFIED METRICS REPRODUCED EXACTLY.")


if __name__ == "__main__":
    main()
