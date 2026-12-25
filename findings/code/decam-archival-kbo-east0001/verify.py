"""Stdlib-only verification of ADES PSV, CSV, and orbit_and_checks.json parity for decam-archival-kbo-east0001."""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent


def parse_utc(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def main() -> None:
    audit = json.loads((HERE / "orbit_and_checks.json").read_text())
    with (HERE / "exposures_and_astrometry.csv").open(newline="") as f:
        csv_rows = list(csv.DictReader(f))
    clean_csv = [r for r in csv_rows if r["used_in_fit"] == "True"]
    dropped_csv = [r for r in csv_rows if r["used_in_fit"] != "True"]

    ades_lines = [
        line for line in (HERE / "east0001_w84.psv").read_text().splitlines()
        if line and not line.startswith(("#", "!", "trkSub|"))
    ]

    assert len(clean_csv) == 19, f"Expected 19 clean CSV rows, got {len(clean_csv)}"
    assert len(dropped_csv) == 2, f"Expected 2 dropped cloudy CSV rows, got {len(dropped_csv)}"
    assert len(ades_lines) == 19, f"Expected 19 ADES data rows, got {len(ades_lines)}"
    assert audit["n_obs_clean"] == 19
    assert audit["n_obs_dropped"] == 2

    # Check exact parity between ADES rows and clean CSV rows
    csv_by_key = {r["key"]: r for r in clean_csv}
    times = []
    omc_sq = []
    for line in ades_lines:
        cols = line.split("|")
        assert len(cols) == 14, f"Expected 14 ADES columns, got {len(cols)}: {line}"
        trk, mode, stn, obstime, ra_s, dec_s, rms_ra_s, rms_dec_s, astcat, mag_s, rms_mag_s, band, _notes, remarks = cols
        assert trk == "EAST0001"
        assert mode == "CCD"
        assert stn == "W84"
        assert astcat in ("Gaia2", "Gaia3")
        assert band in ("Sg", "Sr", "Si", "Sz")
        key = remarks.split()[0]
        assert key in csv_by_key, f"Key {key} missing from CSV"
        r = csv_by_key[key]
        assert abs(float(ra_s) - float(r["ra_cal"])) < 1e-6
        assert abs(float(dec_s) - float(r["dec_cal"])) < 1e-6
        assert abs(float(rms_ra_s) - float(r["rms_ra"])) < 1e-3
        assert abs(float(rms_dec_s) - float(r["rms_dec"])) < 1e-3
        assert abs(float(mag_s) - float(r["cal_mag"])) < 0.02
        times.append(parse_utc(obstime))
        omc_sq.append(float(r["omc_ra_arcsec"]) ** 2)
        omc_sq.append(float(r["omc_dec_arcsec"]) ** 2)

    # Check RMS_1D parity
    rms_1d = math.sqrt(sum(omc_sq) / len(omc_sq))
    assert abs(rms_1d - audit["fit_19obs"]["rms_1d"]) < 1e-3, f"RMS mismatch: {rms_1d} vs {audit['fit_19obs']['rms_1d']}"

    # Check MPC tracklet night/apparition rules (>0.75 d distinct night, >237 d apparition gap)
    times.sort()
    arc_days = (times[-1] - times[0]).total_seconds() / 86400.0
    assert abs(arc_days - audit["arc_days"]) < 0.1
    nights = []
    for t in times:
        if not nights or (t - nights[-1]) > timedelta(days=0.75):
            nights.append(t)
    assert len(nights) == 13, f"Expected 13 nights, got {len(nights)}"

    apps = [[nights[0]]]
    for n in nights[1:]:
        if (n - apps[-1][-1]) > timedelta(days=237):
            apps.append([n])
        else:
            apps[-1].append(n)
    app_counts = [len(a) for a in apps]
    assert app_counts == [2, 5, 1, 2, 3], f"Unexpected apparition counts: {app_counts}"
    assert max(app_counts) >= 3 or sorted(app_counts, reverse=True)[1] >= 2

    # Ensure no contact email or local paths leaked into ADES file
    ades_text = (HERE / "east0001_w84.psv").read_text()
    assert "@" not in ades_text and "/Users/" not in ades_text and "/home/" not in ades_text

    print(
        f"OK: {len(ades_lines)} ADES rows, {len(nights)} nights, {len(apps)} apparitions {app_counts}, "
        f"arc={arc_days:.2f} d, RMS_1D={rms_1d:.4f}\", "
        f"bary a={audit['fit_19obs']['bary']['a']:.5f} AU, i={audit['fit_19obs']['bary']['i']:.4f} deg"
    )


if __name__ == "__main__":
    main()
