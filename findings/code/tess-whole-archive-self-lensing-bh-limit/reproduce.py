#!/usr/bin/env python3
"""Pure-stdlib verification of 97-sector blind TESS 2-min self-lensing BH search."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    s = json.loads((HERE / "summary.json").read_text())
    funnel = list(csv.DictReader((HERE / "vetting_funnel.csv").open()))
    for r in funnel:
        assert int(r["run_28sec"]) + int(r["run_69sec_10x"]) == int(r["total_97sec"])
    assert int(funnel[1]["total_97sec"]) == s["bright_star_sectors"] == 1224304
    assert int(funnel[-1]["total_97sec"]) == s["n_bh_surviving"] == 0

    t1 = list(csv.DictReader((HERE / "tier1_complete_audit.csv").open()))
    assert len(t1) == 4 and all(r["verdict"].startswith("REFUTED") for r in t1)

    hbs = list(csv.DictReader((HERE / "heartbeat_binaries.csv").open()))
    assert len(hbs) == s["periodic_heartbeats_recovered"] == 8

    lims = list(csv.DictReader((HERE / "upper_limits.csv").open()))
    for r in lims:
        n_eff = s["bright_star_sectors"] * (s["usable_days_per_sector"] / float(r["period_d"])) * float(r["inj_efficiency"])
        assert abs(n_eff - float(r["n_eff_stars"])) / n_eff < 0.005
        ul = 3.00 / n_eff
        assert abs(ul - float(r["ul95_clean_n0"])) / ul < 0.005

    print(f"OK: 97/99 TESS sectors, {s['bright_star_sectors']:,} bright star-sectors ({s['unique_bright_stars']:,} unique stars, {s['star_years']:,} star-yr)")
    print("OK: 4/4 Tier-1 candidates decisively refuted -> clean N_BH = 0 null")
    print(f"OK: f_SLB,edge-on(10 M_sun, P=100 d) < {float(lims[0]['ul95_clean_n0']):.2e} (95% C.L.)")


if __name__ == "__main__":
    main()
