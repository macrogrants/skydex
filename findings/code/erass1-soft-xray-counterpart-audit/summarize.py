"""Rebuild the sample membership and headline counts from the archived catalog extracts."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent


def load(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parent = load("parent.csv")
    catalog = load("catalog.csv")
    for row in parent:
        soft = float(row["rate_0.2_0.5_ct_s"])
        assert float(row["soft_net_counts"]) >= 25
        assert soft > 4 * float(row["rate_0.5_1_ct_s"])
        assert soft > 6 * float(row["rate_1_2_ct_s"])
        assert row["SIMBAD_15arcsec_status"] in {"empty", "matched"}
    selected = {r["eRASS1"] for r in parent if r["SIMBAD_15arcsec_status"] == "empty"}
    assert len(parent) == len({r["eRASS1"] for r in parent})
    assert selected == {r["eRASS1"] for r in catalog} and len(selected) == len(catalog)
    print("Parent detections:", len(parent))
    print("Empty SIMBAD cones:", len(selected))
    print("Positive catalog extent:", sum(float(r["Xray_extent_arcsec"]) > 0 for r in catalog))
    print("Legacy DR10 neighbor within 12 arcsec:", sum(int(r["LS_DR10_primary_rows_12arcsec"]) > 0 for r in catalog))
    print("No Gaia DR3 neighbor within 20 arcsec:", sum(int(r["Gaia_DR3_rows_20arcsec"]) == 0 for r in catalog))


if __name__ == "__main__":
    main()
