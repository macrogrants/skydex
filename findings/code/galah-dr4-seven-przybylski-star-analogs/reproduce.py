#!/usr/bin/env python3
"""Pure-stdlib offline verification for the 7 refereed GALAH DR3/DR4 Przybylski's Star analogs."""
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    with (HERE / "catalog.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    with (HERE / "twin_null_36pairs.csv").open(newline="") as f:
        null_rows = list(csv.DictReader(f))

    assert len(rows) == 7, f"Expected 7 candidates, found {len(rows)}"
    assert len(null_rows) == 36, f"Expected 36 null twin pairs, found {len(null_rows)}"

    null_eu_dew = max(abs(float(r["EuII_6645_dew"])) for r in null_rows if r["EuII_6645_dew"])
    null_eu_snr = max(abs(float(r["EuII_6645_snr"])) for r in null_rows if r["EuII_6645_snr"])
    null_nd_dew = max(abs(float(r["NdIII_5851_dew"])) for r in null_rows if r["NdIII_5851_dew"])
    null_nd_snr = max(abs(float(r["NdIII_5851_snr"])) for r in null_rows if r["NdIII_5851_snr"])
    null_pr_dew = max(abs(float(r["PrIII_5844_dew"])) for r in null_rows if r["PrIII_5844_dew"])
    null_pr_snr = max(abs(float(r["PrIII_5844_snr"])) for r in null_rows if r["PrIII_5844_snr"])

    novel_count = 0
    peer_count = 0
    for r in rows:
        name = r["name"]
        assert float(r["ruwe_dr4"]) < 1.4, f"{name}: RUWE >= 1.4"
        assert int(r["ipd_frac_multi_peak"]) == 0, f"{name}: ipd_frac_multi_peak != 0"
        assert r["simbad_otype"] == "*", f"{name}: unexpected SIMBAD otype"
        assert r["in_renson_manfroid_III_260"] == "False", f"{name}: in Renson & Manfroid III/260"
        assert r["in_vizier_ap_roap_catalogs"] == "False", f"{name}: in VizieR Ap/roAp catalog"
        assert float(r["EuII_6645_dew"]) > null_eu_dew and float(r["EuII_6645_snr"]) > null_eu_snr
        assert float(r["NdIII_5851_dew"]) > null_nd_dew and float(r["NdIII_5851_snr"]) > null_nd_snr
        assert float(r["PrIII_5844_dew"]) > null_pr_dew and float(r["PrIII_5844_snr"]) > null_pr_snr
        if r["skydex_status"] == "novel_skydex":
            novel_count += 1
        elif r["skydex_status"] == "held_out_pr1712_peer_first_refereed":
            peer_count += 1

    assert novel_count == 3 and peer_count == 4, f"Unexpected split: {novel_count} novel, {peer_count} peers"
    print(f"PASS: 7/7 candidates ({novel_count} novel Skydex + {peer_count} held-out PR #1712 peers) exceed 36-pair null ceiling:")
    print(f"  Null ceilings: Eu II 6645 = {null_eu_dew:.1f} mA ({null_eu_snr:.2f}s), "
          f"Nd III 5851 = {null_nd_dew:.1f} mA ({null_nd_snr:.2f}s), "
          f"Pr III 5844 = {null_pr_dew:.1f} mA ({null_pr_snr:.2f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
