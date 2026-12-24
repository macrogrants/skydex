"""Offline integrity & consistency check for MACS0600-C01 photometry and _cal dither records."""

from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    with (HERE / "photometry.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fc = json.loads((HERE / "forensic_summary.json").read_text(encoding="utf-8"))

    peak_dets = [r for r in rows if r["status"] == "peak_det"]
    nondets = [r for r in rows if r["status"] == "nondet"]
    fade = [r for r in rows if r["status"] == "late_fade_crossfilter"][0]

    assert len(peak_dets) == 7, f"Expected 7 peak bands, got {len(peak_dets)}"
    assert len(nondets) == 5, f"Expected 5 clean pre-explosion non-detections, got {len(nondets)}"
    f200 = [r for r in peak_dets if r["filter"] == "F200W"][0]
    fade_mag = float(fade["mag_ab"]) - float(f200["mag_ab"])
    dt_days = float(fade["mjd"]) - float(f200["mjd"])

    o062 = fc["c01_critical_cal_dither_tests"]["go6882_o062_f210m_dec2026"]
    o024_f115 = fc["c01_critical_cal_dither_tests"]["go6882_o024_f115w_nov2025"]
    assert o062["n_ge5_dq"] == 4 and o062["n_covering_dithers"] == 4, "o062 F210M must pass 4/4 _cal dithers"

    d_snrs = [d["snr_dq"] for d in o024_f115["dithers"]]
    assert d_snrs == sorted(d_snrs, reverse=True), "o024 F115W artifact did not decay monotonically"

    print(f"OK: 7-band Jan 2026 peak (F200W={f200['mag_ab']} +/- {f200['mag_err']} AB, SNR={f200['snr_emp']})")
    print(f"OK: Dec 3, 2026 fade = +{fade_mag:.2f} mag over +{dt_days:.2f} d (4/4 NRCB2 _cal dithers >= 5 sigma)")
    print(f"OK: Excluded o024 F115W persistence artifact verified monotonic decay: {d_snrs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
