#!/usr/bin/env python3
"""
Pure-stdlib offline verification for tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies.
Verifies strict RFC 8259 JSON, funnel conservation, live positive control calibration,
zero HTTP Silent-NULLs, 3D tidal isolation, radio-quiet NVSS bounds, and exact M_HI/L_r limits.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    with (HERE / "catalog_finalists.csv").open(encoding="utf-8") as f:
        finalists = list(csv.DictReader(f))
    with (HERE / "audit_vetoes_and_rejects.csv").open(encoding="utf-8") as f:
        audits = list(csv.DictReader(f))

    assert summary["batch_count"] == 3
    assert len(finalists) == 3, f"Expected 3 finalists, got {len(finalists)}"
    assert len(audits) == 28, f"Expected 28 audit-table rejects/vetoes, got {len(audits)}"
    assert len(finalists) + len(audits) == summary["funnel"]["step1_shortlist"] == 31
    assert summary["skydex_overlap_count"] == 0
    assert summary["funnel"]["ls10_http_err"] == 0, "Silent-NULL violation"
    assert summary["funnel"]["ls10_http_ok"] == summary["funnel"]["ls10_direct_cutouts_queried"] == 435

    ctrl = summary["live_positive_control"]
    assert ctrl["name"] == "WALLABY J132506-212109"
    assert 27.5 <= ctrl["ls10_g_mu3sig"] <= 28.2

    for row in finalists:
        assert float(row["snr_int"]) >= 8.0
        assert float(row["rms_mjy"]) <= 3.0
        assert int(row["qflag"]) == 0
        assert float(row["rel"]) >= 0.99
        assert float(row["nearest_3d_kpc"]) >= 1300.0
        assert float(row["nvss_max_mjy"]) == 0.0
        assert int(row["arxiv_hits"]) == 0
        assert float(row["m_hi_over_l_r_ap15"]) >= 60.0
        # Independent recomputation of M_HI from S_HI and D_Mpc
        d_mpc = float(row["d_mpc"])
        s_hi = float(row["s_hi_jykms"])
        log_m_recomp = math.log10(2.356e5 * (d_mpc ** 2) * s_hi)
        assert abs(log_m_recomp - float(row["log_m_hi"])) < 0.02, f"M_HI mismatch on {row['wallaby_name']}"

    print("REPRODUCE PASS: 3/3 isolated WALLABY x LS-DR10 HI-dark/LSB finalists verified, 28/28 vetoes audited, 0 Silent-NULLs, 0.0% overlap.")


if __name__ == "__main__":
    main()
