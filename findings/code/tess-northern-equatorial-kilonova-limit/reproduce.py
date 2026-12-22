#!/usr/bin/env python3
"""Pure-stdlib verification of 22-sector Northern & Equatorial TESS FFI kilonova search."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    s = json.loads((HERE / "summary.json").read_text())
    assert len(s["sectors_22"]) == 22
    assert s["total_real_pixel_injections"] == s["injections_10x"] + s["injections_pilot"] == 4000

    inj = list(csv.DictReader((HERE / "injection_efficiency.csv").open()))
    assert sum(int(r["n_inj_10x"]) for r in inj) == 3040
    assert abs(float(inj[0]["all_veto_eff_10x"]) - 0.714) < 0.002

    funnel = list(csv.DictReader((HERE / "vetting_funnel.csv").open()))
    assert int(funnel[0]["remaining"]) == 207791
    assert int(funnel[-1]["remaining"]) == 0

    clean5 = list(csv.DictReader((HERE / "clean_survivors_audit.csv").open()))
    assert len(clean5) == 5 and all(r["verdict"].startswith("REJECTED") for r in clean5)

    rates = list(csv.DictReader((HERE / "rate_limits.csv").open()))
    assert int(rates[0]["galaxy_sectors"]) + int(rates[1]["galaxy_sectors"]) == int(rates[2]["galaxy_sectors"]) == 234845
    comb = rates[2]
    r_dir = 2.302585 / float(comb["vt_eff_direct_gpc3_yr"])
    r_mweg = 2.302585 / float(comb["vt_eff_mweg_gpc3_yr"])
    assert abs(r_dir - 1.95e4) / 1.95e4 < 0.01
    assert abs(r_mweg - 8.08e3) / 8.08e3 < 0.01

    print(f"OK: 22 untouched sectors ({s['ok_ccds']} OK CCDs), {s['total_galaxy_sectors']:,} galaxy-sectors, {s['raw_galaxy_years']:.1f} raw gal-yr")
    print(f"OK: 4,000 real-pixel AT2017gfo injections (71.4% all-veto eff at 40 Mpc); 0 surviving kilonovae")
    print(f"OK: Combined 90% C.L. R_KN < {r_dir:.2e} (direct) / < {r_mweg:.2e} Gpc^-3 yr^-1 (galaxy-weighted)")


if __name__ == "__main__":
    main()
